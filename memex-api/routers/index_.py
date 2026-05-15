"""Index, summary, activity, and categories router."""

import re
from datetime import datetime, timezone

from fastapi import APIRouter, Request

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1", tags=["index"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.get("/index")
async def get_index(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    index_content = wiki.read_index()

    categories = []
    lines = index_content.split("\n")
    current_cat = None
    for line in lines:
        m = re.match(r"##?\s*(.+?)\s*[/($]?(\d+)?", line)
        if m:
            current_cat = {"name": m.group(1).strip(), "path": m.group(1).strip().lower().replace(" ", "-"), "page_count": 0, "pages": []}
            categories.append(current_cat)

    if not categories:
        entries = wiki.walk_wiki()
        cats: dict[str, list] = {}
        for e in entries:
            cat = e.get("category", "uncategorized")
            if cat not in cats:
                cats[cat] = []
            cats[cat].append({"id": e["path"].replace(".md", ""), "title": e.get("title", ""), "status": e.get("status", "")})
        for cat_name, pages in cats.items():
            categories.append({"name": cat_name, "path": cat_name, "page_count": len(pages), "pages": pages[:10]})

    return {
        "data": {
            "categories": categories,
            "total_pages": sum(c.get("page_count", 0) for c in categories),
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.get("/summary")
async def get_summary(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    summary = wiki.read_summary()
    hot = wiki.read_hot_cache()
    return {
        "data": {
            "summary": summary[:500],
            "hot_context": hot[:200] if hot else "",
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.get("/activity")
async def get_activity(days: int = 7, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    log_content = wiki.get_recent_activity(days=min(days, 30))
    entries = []
    for line in log_content.strip().split("\n"):
        if not line.strip():
            continue
        parts = line.split("]", 1)
        if len(parts) > 1:
            entries.append({
                "timestamp": parts[0].strip("[]"),
                "action": "update",
                "category": "content",
                "page_id": "",
                "description": parts[1].strip().lstrip("| ") if "|" in parts[1] else parts[1].strip(),
            })
    return {"data": entries, "meta": {"total": len(entries)}}


@router.get("/categories")
async def list_categories(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    cat_content = wiki.list_categories()
    categories = []
    for line in cat_content.strip().split("\n"):
        if line.startswith("- "):
            parts = line[2:].split(" (").removeuffix(")").split("/")
            name = parts[0].strip()
            count_str = re.search(r"(\d+)", line)
            count = int(count_str.group(1)) if count_str else 0
            categories.append({"name": name, "path": name, "page_count": count})
    return {"data": categories}


@router.get("/categories/{name}/pages")
async def get_category_pages(
    name: str,
    request: Request,
    page: int = 1,
    per_page: int = 20,
    type: str | None = None,
    status: str | None = None,
    tag: str | None = None,
):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    wiki_root = __import__("pathlib").Path(config["wiki_path"])
    cat_path = wiki_root / name

    if not cat_path.exists():
        return {"data": [], "meta": {"total": 0, "page": page, "per_page": per_page, "total_pages": 0}}

    entries = []
    for md_file in sorted(cat_path.rglob("*.md")):
        if "templates" in str(md_file):
            continue
        try:
            import frontmatter
            post = frontmatter.load(str(md_file))
            entry = {
                "id": str(md_file.relative_to(wiki_root)).replace(".md", ""),
                "title": post.get("title", md_file.stem),
                "type": post.get("type", ""),
                "category": post.get("category", name),
                "status": post.get("status", ""),
                "tags": post.get("tags", []),
                "updated": str(post.get("updated", "")),
            }
            if type and entry.get("type") != type:
                continue
            if status and entry.get("status") != status:
                continue
            if tag and tag not in (entry.get("tags") or []):
                continue
            entries.append(entry)
        except Exception:
            continue

    total = len(entries)
    per_page = min(per_page, 100)
    start = (page - 1) * per_page
    return {
        "data": entries[start:start + per_page],
        "meta": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page if per_page else 0,
        }
    }