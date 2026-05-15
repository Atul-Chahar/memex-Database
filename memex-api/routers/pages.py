"""Pages CRUD router — wraps wiki.py read/write tools."""

import os
from datetime import datetime, timezone
from pathlib import Path

import frontmatter
from fastapi import APIRouter, HTTPException, Request, Response

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1/pages", tags=["pages"])


def _load_wiki():
    from src.wiki import Wiki
    cfg = _load_config()
    return Wiki(cfg["wiki_path"])


def _load_config() -> dict:
    from ..config import load_config
    return load_config()


def _page_from_file(path: Path, wiki_root: Path) -> dict:
    try:
        post = frontmatter.load(str(path))
    except Exception:
        return None
    rel = str(path.relative_to(wiki_root))
    return {
        "id": rel.replace(".md", ""),
        "title": post.get("title", path.stem),
        "path": rel.replace(".md", ""),
        "type": post.get("type", ""),
        "category": post.get("category", ""),
        "status": post.get("status", ""),
        "rev": post.get("rev", 1),
        "created": str(post.get("created", "")),
        "updated": str(post.get("updated", "")),
        "tags": post.get("tags", []),
        "cross_refs": post.get("cross_refs", {}),
        "source": post.get("source"),
        "source_type": post.get("source-type"),
        "body": post.content,
        "frontmatter": dict(post),
    }


def _validate_page_data(data: dict) -> list[dict]:
    errors = []
    if "path" not in data or not data["path"]:
        errors.append({"field": "path", "message": "path is required", "code": "required"})
    elif ".." in data["path"] or data["path"].startswith("/"):
        errors.append({"field": "path", "message": "Invalid path", "code": "invalid_path"})
    if "title" not in data or not data["title"]:
        errors.append({"field": "title", "message": "title is required", "code": "required"})
    elif len(data["title"]) > 200:
        errors.append({"field": "title", "message": "title must be <= 200 chars", "code": "max_length"})
    if "body" in data and len(data["body"]) < 10:
        errors.append({"field": "body", "message": "body must be >= 10 chars", "code": "min_length"})
    return errors


def _build_page_response(page_dict: dict, wiki_root: Path) -> dict:
    path = wiki_root / f"{page_dict['path']}.md"
    if not path.exists():
        return page_dict
    result = _page_from_file(path, wiki_root)
    return result if result else page_dict


@router.get("")
async def list_pages(
    request: Request,
    page: int = 1,
    per_page: int = 20,
    category: str | None = None,
    type: str | None = None,
    status: str | None = None,
    tag: str | None = None,
    sort: str = "-updated",
    q: str | None = None,
):
    await verify_api_key(request)
    config = _load_config()
    wiki = _load_wiki()
    wiki_root = Path(config["wiki_path"])

    skip_names = {".obsidian", "templates"}
    entries = []
    for md_file in sorted(wiki_root.rglob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
        if any(s in str(md_file) for s in skip_names):
            continue
        result = _page_from_file(md_file, wiki_root)
        if not result:
            continue
        if category and result.get("category") != category:
            continue
        if type and result.get("type") != type:
            continue
        if status and result.get("status") != status:
            continue
        if tag and tag not in (result.get("tags") or []):
            continue
        if q:
            body = result.get("body", "")
            if q.lower() not in result.get("title", "").lower() and q.lower() not in body.lower():
                continue
        entries.append(result)

    sort_key = sort.lstrip("-")
    reverse = sort.startswith("-")
    valid_sort_keys = {"title", "updated", "created"}
    if sort_key not in valid_sort_keys:
        sort_key = "updated"
    entries.sort(key=lambda e: e.get(sort_key, ""), reverse=reverse)

    total = len(entries)
    per_page = min(per_page, 100)
    start = (page - 1) * per_page
    end = start + per_page
    sliced = entries[start:end]

    return {
        "data": sliced,
        "meta": {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page if per_page else 0,
        },
        "links": {
            "self": f"/api/v1/pages?page={page}&per_page={per_page}",
            "next": f"/api/v1/pages?page={page+1}&per_page={per_page}" if end < total else None,
            "prev": f"/api/v1/pages?page={page-1}&per_page={per_page}" if page > 1 else None,
            "last": f"/api/v1/pages?page={(total + per_page - 1) // per_page}&per_page={per_page}" if per_page else None,
        }
    }


@router.get("/{page_id}")
async def get_page(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])
    path = wiki_root / f"{page_id}.md"
    if not path.exists():
        raise HTTPException(status_code=404, detail={
            "error": {
                "code": "not_found",
                "message": f"Page '{page_id}' not found",
                "details": []
            }
        })
    result = _page_from_file(path, wiki_root)
    return {"data": result, "meta": {}}


@router.post("")
async def create_page(data: dict, request: Request, response: Response):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])

    errors = _validate_page_data(data)
    if errors:
        raise HTTPException(status_code=422, detail={
            "error": {"code": "validation_error", "message": "Validation failed", "details": errors}
        })

    path_str = data["path"]
    target_path = wiki_root / f"{path_str}.md"
    if target_path.exists():
        raise HTTPException(status_code=409, detail={
            "error": {
                "code": "conflict",
                "message": f"Page already exists at '{path_str}'",
                "details": []
            }
        })

    now = datetime.now(timezone.utc).isoformat()
    frontmatter_data = {
        "id": path_str,
        "title": data["title"],
        "type": data.get("type", ""),
        "category": data.get("category", ""),
        "status": data.get("status", "draft"),
        "tags": data.get("tags", []),
        "cross_refs": data.get("cross_refs", {}),
        "created": now,
        "updated": now,
        "rev": 1,
    }
    content = data.get("body", "")
    full = "---\n" + "\n".join(f"{k}: {v}" for k, v in frontmatter_data.items()) + "\n---\n" + content

    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(full, encoding="utf-8")

    _append_log(wiki_root, path_str, "new")

    response.status_code = 201
    response.headers["Location"] = f"/api/v1/pages/{path_str}"
    return {"data": _page_from_file(target_path, wiki_root), "meta": {}}


@router.put("/{page_id}")
async def replace_page(page_id: str, data: dict, request: Request):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])
    target_path = wiki_root / f"{page_id}.md"

    errors = _validate_page_data(data)
    if errors:
        raise HTTPException(status_code=422, detail={
            "error": {"code": "validation_error", "message": "Validation failed", "details": errors}
        })

    existing = _page_from_file(target_path, wiki_root) if target_path.exists() else None
    now = datetime.now(timezone.utc).isoformat()
    frontmatter_data = {
        "id": page_id,
        "title": data.get("title", page_id),
        "type": data.get("type", existing.get("type") if existing else ""),
        "category": data.get("category", existing.get("category") if existing else ""),
        "status": data.get("status", existing.get("status") if existing else "draft"),
        "tags": data.get("tags", existing.get("tags") if existing else []),
        "cross_refs": data.get("cross_refs", existing.get("cross_refs") if existing else {}),
        "created": existing.get("created", now) if existing else now,
        "updated": now,
        "rev": (existing.get("rev", 0) + 1) if existing else 1,
    }
    content = data.get("body", "")
    full = "---\n" + "\n".join(f"{k}: {v}" for k, v in frontmatter_data.items()) + "\n---\n" + content
    target_path.write_text(full, encoding="utf-8")
    _append_log(wiki_root, page_id, "update")
    return {"data": _page_from_file(target_path, wiki_root), "meta": {}}


@router.patch("/{page_id}")
async def update_page(page_id: str, data: dict, request: Request):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])
    target_path = wiki_root / f"{page_id}.md"

    if not target_path.exists():
        raise HTTPException(status_code=404, detail={
            "error": {"code": "not_found", "message": f"Page '{page_id}' not found", "details": []}
        })

    existing = _page_from_file(target_path, wiki_root)
    now = datetime.now(timezone.utc).isoformat()

    updates = {k: v for k, v in data.items() if v is not None}
    frontmatter_data = dict(existing.get("frontmatter", {}))
    frontmatter_data.update({
        "title": updates.get("title", frontmatter_data.get("title", page_id)),
        "type": updates.get("type", frontmatter_data.get("type", "")),
        "category": updates.get("category", frontmatter_data.get("category", "")),
        "status": updates.get("status", frontmatter_data.get("status", "draft")),
        "tags": updates.get("tags", frontmatter_data.get("tags", [])),
        "cross_refs": updates.get("cross_refs", frontmatter_data.get("cross_refs", {})),
        "updated": now,
        "rev": frontmatter_data.get("rev", 1) + 1,
    })

    body = updates.get("body", existing.get("body", ""))
    full = "---\n" + "\n".join(f"{k}: {v}" for k, v in frontmatter_data.items()) + "\n---\n" + body
    target_path.write_text(full, encoding="utf-8")
    _append_log(wiki_root, page_id, "update")
    return {"data": _page_from_file(target_path, wiki_root), "meta": {}}


@router.delete("/{page_id}")
async def delete_page(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])
    target_path = wiki_root / f"{page_id}.md"

    if not target_path.exists():
        raise HTTPException(status_code=404, detail={
            "error": {"code": "not_found", "message": f"Page '{page_id}' not found", "details": []}
        })

    trash = wiki_root / ".trash"
    trash.mkdir(exist_ok=True)
    import shutil
    shutil.move(str(target_path), str(trash / target_path.name))
    _append_log(wiki_root, page_id, "delete")
    return Response(status_code=204)


@router.get("/{page_id}/history")
async def get_page_history(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    wiki_root = Path(config["wiki_path"])
    log_path = wiki_root / "meta" / "log.md"

    if not log_path.exists():
        return {"data": [], "meta": {"total": 0}}

    content = log_path.read_text(encoding="utf-8")
    entries = []
    for line in content.strip().split("\n"):
        if page_id in line:
            parts = line.split("]", 1)
            if len(parts) > 1:
                entries.append({
                    "timestamp": parts[0].strip("[]"),
                    "action": "update",
                    "description": parts[1].strip().lstrip("| ").split("|")[-1].strip() if "|" in parts[1] else parts[1].strip()
                })
    return {"data": entries, "meta": {"total": len(entries)}}


def _append_log(wiki_root: Path, page_id: str, action: str) -> None:
    log_path = wiki_root / "meta" / "log.md"
    if not log_path.exists():
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text("", encoding="utf-8")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{now}] {action} | content | [[{page_id}]]: Page {action}ed\n")