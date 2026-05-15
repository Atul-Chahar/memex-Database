"""Two-way calendar sync: wiki ↔ Google Calendar / CalDAV."""

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

logger = logging.getLogger("memex")


@dataclass
class CalendarEvent:
    id: str
    title: str
    description: str
    start: str
    end: str
    source: Literal["wiki", "calendar"] = "wiki"
    wiki_page_id: Optional[str] = None
    status: Literal["confirmed", "tentative", "cancelled"] = "confirmed"


class CalendarSync:
    """
    Two-way sync between wiki deadlines and Google Calendar.

    Config:
        calendar:
            provider: google  # google | caldav | none
            calendar_id: primary
            api_key: ${GOOGLE_CALENDAR_API_KEY}
            credential_file: ~/.credentials/google_calendar.json

    Sync rules:
    - Wiki entries with `due:` or `deadline:` frontmatter → calendar events
    - Calendar events within next 7 days → wiki entries
    - Conflict: calendar wins (user edited there), mark wiki as [CONFLICT: source]
    """

    def __init__(self, config: dict):
        self.config = config
        calendar_cfg = config.get("calendar", {})
        self.provider = calendar_cfg.get("provider", "none")
        self.calendar_id = calendar_cfg.get("calendar_id", "primary")
        self.api_key = calendar_cfg.get("api_key", "")
        self._client = None

    def is_enabled(self) -> bool:
        return self.provider != "none"

    def _get_client(self):
        """Lazy-init Google Calendar client."""
        if self._client is not None:
            return self._client
        if self.provider == "google":
            try:
                from google.auth import default
                from googleapiclient.discovery import build

                creds, _ = default()
                self._client = build("calendar", "v3", credentials=creds)
            except ImportError:
                logger.warning(
                    "google-api-python-client not installed. Calendar sync disabled."
                )
                self.provider = "none"
            except Exception as e:
                logger.error(f"Failed to initialize Google Calendar client: {e}")
                self.provider = "none"
        return self._client

    def pull_calendar_events(
        self,
        days_ahead: int = 7,
        max_results: int = 50,
    ) -> list[dict]:
        """Pull upcoming events from Google Calendar into wiki-ready format.

        Returns list of event dicts ready to be turned into wiki entries.
        """
        if not self.is_enabled():
            return []

        client = self._get_client()
        if not client:
            return []

        now = datetime.now(timezone.utc).isoformat()
        end = (datetime.now(timezone.utc) + timedelta(days=days_ahead)).isoformat()

        try:
            events_result = (
                client.events()
                .list(
                    calendarId=self.calendar_id,
                    timeMin=now,
                    timeMax=end,
                    maxResults=max_results,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
            events = events_result.get("items", [])
            return [
                {
                    "id": e["id"],
                    "title": e.get("summary", "(No title)"),
                    "description": e.get("description", ""),
                    "start": e["start"].get("dateTime", e["start"].get("date")),
                    "end": e["end"].get("dateTime", e["end"].get("date")),
                    "all_day": "date" in e["start"],
                    "source": "calendar",
                }
                for e in events
            ]
        except Exception as e:
            logger.error(f"Failed to pull calendar events: {e}")
            return []

    def push_wiki_deadline(
        self,
        title: str,
        deadline: str,
        page_id: str,
        description: str = "",
    ) -> dict:
        """Push a wiki deadline to Google Calendar.

        Returns dict with event_id and calendar_url.
        """
        if not self.is_enabled():
            return {"error": "Calendar sync not enabled"}

        client = self._get_client()
        if not client:
            return {"error": "Calendar client not available"}

        try:
            if "T" in deadline:
                start_dt = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
            else:
                start_dt = datetime.strptime(deadline, "%Y-%m-%d").replace(
                    tzinfo=timezone.utc
                )
        except ValueError:
            return {"error": f"Invalid deadline format: {deadline}"}

        end_dt = start_dt + timedelta(minutes=30)

        event = {
            "summary": f"[Wiki] {title}",
            "description": f"From wiki page: {page_id}\n\n{description}",
            "start": {"dateTime": start_dt.isoformat()},
            "end": {"dateTime": end_dt.isoformat()},
            "colorId": "9",
        }

        try:
            created = (
                client.events().insert(calendarId=self.calendar_id, body=event).execute()
            )
            return {
                "event_id": created["id"],
                "calendar_url": created.get("htmlLink", ""),
                "title": title,
                "deadline": deadline,
            }
        except Exception as e:
            logger.error(f"Failed to push calendar event: {e}")
            return {"error": str(e)}

    def sync_all_deadlines(self) -> dict:
        """Find all wiki pages with deadlines and push to calendar.

        Returns summary of what was synced.
        """
        from ..wiki import Wiki

        wiki = Wiki(self.config["wiki_path"])

        synced = []
        failed = []
        skipped = 0

        for entry in wiki.walk_wiki():
            page_id = entry["path"].replace(".md", "")
            try:
                content = wiki.read_section(page_id)
                import frontmatter

                post = frontmatter.loads(content)
                deadline = post.get("deadline") or post.get("due")
                if not deadline:
                    skipped += 1
                    continue

                title = entry.get("title", page_id)
                result = self.push_wiki_deadline(
                    title=title,
                    deadline=deadline,
                    page_id=page_id,
                    description=post.content[:200] if post.content else "",
                )
                if "error" in result:
                    failed.append({"page_id": page_id, "error": result["error"]})
                else:
                    synced.append(
                        {
                            "page_id": page_id,
                            "event_id": result.get("event_id"),
                            "deadline": deadline,
                        }
                    )
            except Exception as e:
                logger.error(f"Error syncing {page_id}: {e}")
                failed.append({"page_id": page_id, "error": str(e)})

        return {
            "synced": synced,
            "failed": failed,
            "skipped": skipped,
            "total": len(synced) + len(failed) + skipped,
        }

    def get_upcoming_with_calendar(self, days: int = 7) -> dict:
        """Combine wiki deadlines and calendar events into a unified schedule.

        Returns sorted list of upcoming items (deadlines + events).
        """
        from ..wiki import Wiki

        wiki = Wiki(self.config["wiki_path"])

        items = []

        for entry in wiki.walk_wiki():
            page_id = entry["path"].replace(".md", "")
            try:
                content = wiki.read_section(page_id)
                import frontmatter

                post = frontmatter.loads(content)
                deadline = post.get("deadline") or post.get("due")
                if deadline:
                    date_str = (
                        deadline.isoformat()
                        if hasattr(deadline, "isoformat")
                        else str(deadline)
                    )
                    items.append(
                        {
                            "source": "wiki",
                            "title": entry.get("title", page_id),
                            "date": date_str,
                            "page_id": page_id,
                        }
                    )
            except Exception:
                continue

        events = self.pull_calendar_events(days_ahead=days)
        for event in events:
            items.append(
                {
                    "source": "calendar",
                    "title": event["title"],
                    "date": event["start"],
                    "event_id": event["id"],
                    "all_day": event.get("all_day", False),
                }
            )

        items.sort(key=lambda x: x["date"])
        return {"items": items, "count": len(items)}
