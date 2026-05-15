"""Background tasks for wiki maintenance."""

import logging
from datetime import datetime, timezone

import frontmatter

from .wiki import Wiki

logger = logging.getLogger("memex")


class BackgroundTasks:
    def __init__(self, wiki_path: str):
        self.wiki = Wiki(wiki_path)

    def health_check(self) -> dict:
        total_pages = 0
        orphan_pages = 0
        stale_pages = 0
        missing_frontmatter = 0
        error_pages = 0
        contradictions = 0

        all_page_ids = set()

        for entry in self.wiki.walk_wiki():
            total_pages += 1
            page_id = entry["path"].replace(".md", "").replace("/", "-")
            all_page_ids.add(page_id)

            if not entry["type"] and entry.get("category", ""):
                missing_frontmatter += 1

            updated = entry["updated"]
            if updated:
                try:
                    update_date = datetime.strptime(str(updated)[:10], "%Y-%m-%d")
                    now = datetime.now(timezone.utc)
                    delta = now - update_date.replace(tzinfo=timezone.utc)
                    if delta.days > 30 and entry["status"] not in ("archived", "final"):
                        stale_pages += 1
                except ValueError:
                    pass

        import re
        linked_ids = set()
        for md_file in self.wiki.root.rglob("*.md"):
            if "templates" in str(md_file):
                continue
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                links = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
                for link in links:
                    linked_ids.add(link)

                if "CONTRADICTION" in content:
                    contradictions += 1
            except Exception:
                error_pages += 1

        system_prefixes = ("meta-", "templates-")
        for page_id in all_page_ids:
            raw_path = page_id.replace("-", "/") + ".md"
            if page_id not in linked_ids and raw_path not in linked_ids:
                if raw_path.startswith(system_prefixes) or raw_path in (
            "index.md", "log.md", "hot.md", "summary.md",
        ):
                    continue
                orphan_pages += 1

        return {
            "total_pages": total_pages,
            "orphan_pages": orphan_pages,
            "stale_pages": stale_pages,
            "missing_frontmatter": missing_frontmatter,
            "error_pages": error_pages,
            "contradictions": contradictions,
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }

    def reindex(self) -> dict:
        entries = self.wiki.walk_wiki()
        by_category: dict[str, list[str]] = {}
        by_type: dict[str, list[str]] = {}
        by_tag: dict[str, list[str]] = {}
        by_status: dict[str, list[str]] = {}

        for entry in entries:
            category = entry["category"] or "uncategorized"
            page_type = entry["type"] or "unknown"
            status = entry["status"] or "unknown"

            by_category.setdefault(category, []).append(entry["path"])
            by_type.setdefault(page_type, []).append(entry["path"])
            by_status.setdefault(status, []).append(entry["path"])

            for tag in entry["tags"]:
                by_tag.setdefault(tag, []).append(entry["path"])

        index_path = self.wiki.root / "meta" / "index.md"
        index_path.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            "# Wiki Index\n",
            f"*Last rebuilt: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}*\n",
            f"**Total pages:** {len(entries)}\n",
            "## By Category\n",
        ]
        for cat in sorted(by_category):
            lines.append(f"- **{cat}** ({len(by_category[cat])} pages)")

        lines.append("\n## By Type\n")
        for t in sorted(by_type):
            lines.append(f"- **{t}** ({len(by_type[t])} pages)")

        lines.append("\n## By Status\n")
        for s in sorted(by_status):
            lines.append(f"- **{s}** ({len(by_status[s])} pages)")

        lines.append("\n## All Pages\n")
        for entry in entries:
            page_link = entry['path'].replace('.md', '')
            lines.append(
                f"- [[{page_link}]] — {entry['title']} [{entry['type']}]"
            )

        content = "\n".join(lines) + "\n"
        index_path.write_text(content, encoding="utf-8")

        return {
            "total_pages": len(entries),
            "categories": len(by_category),
            "types": len(by_type),
            "indexed_at": datetime.now(timezone.utc).isoformat(),
        }

    def update_hot_cache(self) -> str:

        hot_path = self.wiki.root / "hot.md"
        now = datetime.now(timezone.utc)
        week_ago = now.timestamp() - (7 * 86400)

        recently_modified = []
        for md_file in self.wiki.root.rglob("*.md"):
            if "templates" in str(md_file) or md_file.name.startswith("."):
                continue
            try:
                mtime = md_file.stat().st_mtime
                if mtime > week_ago:
                    rel = str(md_file.relative_to(self.wiki.root))
                    try:
                        post = frontmatter.load(str(md_file))
                        title = post.get("title", md_file.stem)
                        summary = post.get("summary", "") or post.content[:120].strip()
                    except Exception:
                        title = md_file.stem
                        summary = ""
                    recently_modified.append((mtime, rel, title, summary))
            except OSError:
                continue

        recently_modified.sort(key=lambda x: x[0], reverse=True)

        lines = [
            "---",
            f"updated: {now.strftime('%Y-%m-%d %H:%M UTC')}",
            "type: hot-cache",
            "---\n",
            "# Hot Cache\n",
            f"*Recent activity in the last 7 days "
            f"— updated {now.strftime('%Y-%m-%d %H:%M UTC')}*\n",
        ]

        if not recently_modified:
            lines.append("No recent activity.")
        else:
            lines.append("## Recently Modified\n")
            for _mtime, rel, title, summary in recently_modified[:30]:
                page_id = rel.replace(".md", "")
                lines.append(f"- **[[{page_id}]]** — {title}")
                if summary:
                    lines.append(f"  {summary[:200]}")

            lines.append(f"\n*{len(recently_modified)} pages modified in last 7 days*")

        content = "\n".join(lines) + "\n"
        hot_path.write_text(content, encoding="utf-8")
        return f"Hot cache updated: {len(recently_modified)} recently modified pages"

    def find_stale_pages(self, days: int = 30) -> list[dict]:
        stale = []
        today = datetime.now(timezone.utc)

        for entry in self.wiki.walk_wiki():
            updated = entry["updated"]
            if not updated:
                continue
            try:
                update_date = datetime.strptime(str(updated)[:10], "%Y-%m-%d")
                delta = today - update_date.replace(tzinfo=timezone.utc)
                if delta.days > days and entry["status"] not in ("archived", "final"):
                    stale.append({
                        "path": entry["path"],
                        "title": entry["title"],
                        "type": entry["type"],
                        "status": entry["status"],
                        "last_updated": str(updated),
                        "days_stale": delta.days,
                    })
            except ValueError:
                continue

        stale.sort(key=lambda x: x["days_stale"], reverse=True)
        return stale
