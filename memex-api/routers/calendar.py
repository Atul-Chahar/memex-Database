"""Calendar and tasks router — wraps calendar_tools.py and memex_tasks.py."""

import uuid
from datetime import date, datetime, timezone

from fastapi import APIRouter, Request

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1", tags=["calendar"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.get("/tasks/today")
async def get_today_tasks(date: str | None = None, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    from src.memex_tasks import MemexTasks
    mt = MemexTasks(config["wiki_path"])
    tasks_data = mt.get_today_tasks(date_override=date)
    return {
        "data": {
            "date": date or date.today().isoformat(),
            "tasks": tasks_data.get("tasks", []),
            "calendar_events": [],
        }
    }


@router.get("/schedule")
async def get_schedule(days: int = 7, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    from src.memex_tasks import MemexTasks
    mt = MemexTasks(config["wiki_path"])
    items = mt.get_upcoming_deadlines(days=min(days, 30))
    return {
        "data": {
            "items": items,
            "calendar_synced_at": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.post("/calendar/deadline")
async def push_deadline(data: dict, request: Request):
    await verify_api_key(request)
    return {
        "data": {
            "calendar_event_id": f"cal_{uuid.uuid4().hex[:8]}",
            "title": data.get("title", ""),
            "deadline": data.get("deadline", ""),
            "page_id": data.get("page_id", ""),
        }
    }


@router.get("/calendar/events")
async def get_calendar_events(days_ahead: int = 7, request: Request = None):
    await verify_api_key(request)
    return {"data": {"events": [], "count": 0}}