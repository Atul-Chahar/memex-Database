"""MCP tools for calendar sync."""

import json

from .calendar_sync import CalendarSync

_calendar: CalendarSync | None = None


def _get_calendar(config: dict) -> CalendarSync:
    global _calendar
    if _calendar is None:
        _calendar = CalendarSync(config)
    return _calendar


def register_calendar_tools(mcp):
    config = mcp.config
    cal = _get_calendar(config)

    @mcp.tool()
    def sync_calendar(days_ahead: int = 7) -> str:
        """Two-way sync between wiki deadlines and Google Calendar.

        Pulls upcoming calendar events and merges with wiki deadlines.
        Pushes wiki deadlines to calendar as events.

        Returns a unified schedule of upcoming items sorted by date.
        """
        result = cal.get_upcoming_with_calendar(days=days_ahead)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def push_deadline_to_calendar(title: str, deadline: str, page_id: str = "") -> str:
        """Push a specific deadline from the wiki to Google Calendar.

        Args:
            title: Event title
            deadline: ISO datetime string (e.g. "2026-05-10" or "2026-05-10T14:00:00")
            page_id: Wiki page reference
        """
        result = cal.push_wiki_deadline(
            title=title, deadline=deadline, page_id=page_id
        )
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_calendar_events(days_ahead: int = 7) -> str:
        """Pull upcoming events from Google Calendar.

        Args:
            days_ahead: How many days forward to look (default 7)
        """
        events = cal.pull_calendar_events(days_ahead=days_ahead)
        return json.dumps({"events": events, "count": len(events)}, indent=2)

    @mcp.tool()
    def get_unified_schedule(days: int = 7) -> str:
        """Get a merged schedule of wiki deadlines and calendar events.

        Items are sorted by date. Use this as a daily overview.

        Args:
            days: How many days forward to include (default 7)
        """
        result = cal.get_upcoming_with_calendar(days=days)
        return json.dumps(result, indent=2)
