"""MCP tools for audit trail."""

import json
from pathlib import Path

from ..audit_export import AuditExporter
from ..change_tracker import ChangeTracker


def register_audit_tools(mcp):
    wiki_path = mcp.config["wiki_path"]
    audit_path = str(Path(wiki_path) / ".obsidian" / "audit-log.json")

    @mcp.tool()
    def get_page_history(page_id: str) -> str:
        """Get the complete change history for a specific wiki page.

        Args:
            page_id: Page identifier (e.g. 'personal/journal/2026-04-30' or 'meeting-2026-04-30')
        """
        tracker = ChangeTracker(audit_path)
        history = tracker.get_history(page_id)
        return json.dumps(history, indent=2)

    @mcp.tool()
    def get_recent_changes(limit: int = 50) -> str:
        """Get the most recent wiki changes across all pages.

        Args:
            limit: Maximum number of changes to return (default 50)
        """
        tracker = ChangeTracker(audit_path)
        recent = tracker.get_recent(limit=limit)
        return json.dumps(recent, indent=2)

    @mcp.tool()
    def get_audit_stats() -> str:
        """Get audit trail statistics: total changes, changes today, top authors, top pages."""
        tracker = ChangeTracker(audit_path)
        stats = tracker.get_stats()
        return json.dumps(stats, indent=2)

    @mcp.tool()
    def export_audit_log(format: str = "json") -> str:
        """Export the full audit trail in the specified format.

        Args:
            format: Export format — 'json', 'csv', or 'markdown' (default 'json')
        """
        tracker = ChangeTracker(audit_path)
        exporter = AuditExporter(tracker)

        if format == "csv":
            return exporter.to_csv()
        elif format == "markdown":
            return exporter.to_markdown()
        else:
            return exporter.to_json()

    @mcp.tool()
    def record_page_change(
    page_id: str,
    action: str,
    old_content: str = "",
    new_content: str = "",
    author: str = "system",
) -> str:
        """Record a page modification in the audit trail.

        Args:
            page_id: Page identifier
            action: One of 'created', 'updated', 'deleted'
            old_content: Previous content (optional, for 'updated' or 'deleted')
            new_content: New content (optional, for 'created' or 'updated')
            author: Who made the change (default 'system')
        """
        tracker = ChangeTracker(audit_path)
        tracker.track(
            page_id=page_id,
            action=action,
            old_content=old_content if old_content else None,
            new_content=new_content if new_content else None,
            author=author,
        )
        return json.dumps({"status": "recorded", "page_id": page_id, "action": action})
