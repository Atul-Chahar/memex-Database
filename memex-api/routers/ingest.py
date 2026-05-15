"""Content ingestion router — wraps url_tools.py."""

import time
import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1/ingest", tags=["ingest"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.post("/url")
async def ingest_url(data: dict, request: Request):
    await verify_api_key(request)
    url = data.get("url", "")
    folder = data.get("folder", "research/inbox")
    config = _load_config()

    if not url:
        raise HTTPException(status_code=422, detail={
            "error": {"code": "validation_error", "message": "url is required", "details": []}
        })

    start = time.time()
    from src.url_tools import fetch_url as _fetch
    result = _fetch(url, folder, config["wiki_path"])

    elapsed = time.time() - start
    try:
        parsed = eval(result)
    except Exception:
        parsed = {"content": result, "title": url.split("/")[-1]}

    title = parsed.get("title", url.split("/")[-1][:50])
    page_id = f"{folder}/{title}".replace(" ", "-").lower()[:100]

    return JSONResponse(
        status_code=201,
        content={
            "data": {
                "page_id": page_id,
                "title": title,
                "url": url,
                "folder": folder,
                "chars_saved": len(parsed.get("content", "")),
                "fetch_time_seconds": round(elapsed, 2),
            }
        },
    )


@router.post("/text")
async def ingest_text(data: dict, request: Request):
    await verify_api_key(request)
    content = data.get("content", "")
    category = data.get("category", "general")
    config = _load_config()
    from src.url_tools import paste_text
    paste_text(content, category, config["wiki_path"])

    return JSONResponse(
        status_code=201,
        content={
            "data": {
                "stored_in": f"{category}/notes.md" if category != "general" else "personal/notes.md",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        },
    )