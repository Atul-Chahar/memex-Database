"""MCP tools for daemon control and monitoring."""

import json

from ..background_tasks import BackgroundTasks
from ..concept_distillation import ConceptDistiller
from ..contradiction import ContradictionDetector
from ..notifications import NotificationSystem

_notifications = NotificationSystem()


def register_daemon_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def run_health_check() -> str:
        """Run a comprehensive health check on the wiki.

        Reports total pages, orphan pages (no inbound links), stale pages
        (not updated in 30+ days), missing frontmatter, read errors, and
        contradiction markers.
        """
        tasks = BackgroundTasks(wiki_path)
        result = tasks.health_check()
        _notifications.add(
            "Health Check Complete",
            f"Total: {result['total_pages']}, Orphans: {result['orphan_pages']}, "
            f"Stale: {result['stale_pages']}, Missing FM: {result['missing_frontmatter']}",
            "warning" if result["orphan_pages"] > 0 or result["stale_pages"] > 0 else "info",
        )
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_notifications(unread_only: bool = False) -> str:
        """Get daemon notifications.

        Args:
            unread_only: If True, only return unread notifications
        """
        notes = _notifications.get_all(unread_only=unread_only)
        return json.dumps(notes, indent=2)

    @mcp.tool()
    def find_stale_pages(days: int = 30) -> str:
        """Find wiki pages not updated recently.

        Args:
            days: Pages not modified in this many days will be reported (default 30)
        """
        tasks = BackgroundTasks(wiki_path)
        stale = tasks.find_stale_pages(days=days)
        if stale:
            _notifications.add(
                "Stale Pages Found",
                f"{len(stale)} pages not updated in {days}+ days",
                "warning",
            )
        return json.dumps(stale, indent=2)

    @mcp.tool()
    def update_hot_cache() -> str:
        """Rebuild the hot cache (hot.md) with recently modified pages."""
        tasks = BackgroundTasks(wiki_path)
        result = tasks.update_hot_cache()
        _notifications.add("Hot Cache Updated", result, "info")
        return result

    @mcp.tool()
    def rebuild_wiki_index() -> str:
        """Rebuild meta/index.md from all wiki pages grouped by category, type, and status."""
        tasks = BackgroundTasks(wiki_path)
        result = tasks.reindex()
        _notifications.add("Reindex Complete", f"Indexed {result['total_pages']} pages", "info")
        return json.dumps(result, indent=2)

    @mcp.tool()
    def detect_contradictions() -> str:
        """Scan all wiki pages for contradictory claims.

        Detects two types of conflicts:
        - Sentiment conflicts: same entity described positively in one page,
          negatively in another (e.g. "X is great" vs "X is terrible")
        - Date conflicts: same entity has different deadlines/dates across pages

        Returns a report with all detected contradictions.
        """
        detector = ContradictionDetector(wiki_path)
        result = detector.scan()
        if result["contradictions_found"] > 0:
            _notifications.add(
                "Contradictions Detected",
                f"Found {result['contradictions_found']} contradictory claims",
                "warning",
            )
        return json.dumps(result, indent=2)

    @mcp.tool()
    def distill_concepts(min_cluster_size: int = 3) -> str:
        """Discover new page ideas from entity clusters.

        Analyzes co-occurrence of named entities across all wiki pages,
        finds tight clusters (concepts that frequently appear together),
        and suggests new wiki pages for clusters that lack dedicated pages.

        Args:
            min_cluster_size: Minimum cluster size to consider (default 3).
                Larger values = fewer but more confident suggestions.
        """
        distiller = ConceptDistiller(wiki_path)
        result = distiller.scan()
        suggestions = result.get("page_suggestions", [])
        filtered = [s for s in suggestions if len(s["cluster_members"]) >= min_cluster_size]
        result["page_suggestions"] = filtered

        if suggestions:
            _notifications.add(
                "Concept Distillation Complete",
                f"Found {len(suggestions)} page suggestions "
                f"from {result['clusters_found']} clusters",
                "info",
            )
        return json.dumps(result, indent=2)
