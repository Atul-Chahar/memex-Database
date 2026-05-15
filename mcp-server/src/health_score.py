"""Wiki health score calculator (0-100)."""

from datetime import datetime, timezone
from pathlib import Path


class WikiHealth:
    """
    Calculate overall wiki health score (0-100).

    Score components:
    - Frontmatter completeness (20 pts)
    - Link integrity (20 pts)
    - Freshness / staleness (20 pts)
    - Cross-reference density (20 pts)
    - Activity level (20 pts)
    """

    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)

    def calculate(self) -> dict:
        import re

        from .wiki import Wiki

        wiki = Wiki(str(self.wiki_path))
        entries = wiki.walk_wiki()
        total = len(entries)

        if total == 0:
            return {
                "score": 0,
                "grade": "F",
                "total_pages": 0,
                "components": {},
                "issues": [],
            }

        scores = {}

        fm_complete = sum(1 for e in entries if all([
            e.get("title"), e.get("type"), e.get("category")
        ]))
        scores["frontmatter_completeness"] = (fm_complete / total) * 20

        broken_count = 0
        total_links = 0
        for entry in entries:
            try:
                content = wiki.read_section(entry["path"].replace(".md", ""))
                links = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
                total_links += len(links)
                for link in links:
                    skip = {"index", "log", "hot", "summary", "tags-index"}
                    if link.lower() in skip:
                        continue
                    candidates = [
                        self.wiki_path / f"{link}.md",
                        self.wiki_path / f"{link.replace('-', '/')}.md",
                    ]
                    if not any(c.exists() for c in candidates):
                        broken_count += 1
            except Exception:
                continue
        link_score = max(0, 20 - (broken_count * 2)) if total_links > 0 else 20
        scores["link_integrity"] = link_score

        stale_count = 0
        now = datetime.now(timezone.utc)
        for entry in entries:
            updated = entry.get("updated", "")
            if updated:
                try:
                    update_date = datetime.strptime(str(updated)[:10], "%Y-%m-%d")
                    delta = now - update_date.replace(tzinfo=timezone.utc)
                    if delta.days > 30 and entry.get("status") not in ("archived", "final"):
                        stale_count += 1
                except ValueError:
                    pass
        freshness_score = max(0, 20 - (stale_count * 2))
        scores["freshness"] = freshness_score

        all_pages = {e["path"].replace(".md", "") for e in entries}
        linked_pages = set()
        for entry in entries:
            try:
                content = wiki.read_section(entry["path"].replace(".md", ""))
                links = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
                for link in links:
                    linked_pages.add(link)
            except Exception:
                continue
        orphan_count = sum(
            1 for p in all_pages
            if p not in linked_pages and not any(
                p.startswith(s) for s in ["meta", "templates"]
            )
        )
        density_score = max(0, 20 - (orphan_count * 2))
        scores["cross_reference_density"] = density_score

        active_count = 0
        week_ago = now.timestamp() - 7 * 86400
        for entry in entries:
            path = self.wiki_path / entry["path"]
            if path.exists() and path.stat().st_mtime > week_ago:
                active_count += 1
        activity_score = (active_count / total) * 20
        scores["activity_level"] = activity_score

        total_score = sum(scores.values())

        if total_score >= 90:
            grade = "A"
        elif total_score >= 80:
            grade = "B"
        elif total_score >= 70:
            grade = "C"
        elif total_score >= 60:
            grade = "D"
        else:
            grade = "F"

        return {
            "score": round(total_score, 1),
            "grade": grade,
            "total_pages": total,
            "broken_links": broken_count,
            "stale_pages": stale_count,
            "orphan_pages": orphan_count,
            "components": {k: round(v, 1) for k, v in scores.items()},
            "issues": [
                f"{broken_count} broken wikilinks" if broken_count else None,
                f"{stale_count} stale pages (>30 days)" if stale_count else None,
                f"{orphan_count} orphan pages (no inbound links)" if orphan_count else None,
            ],
        }
