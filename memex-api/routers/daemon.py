"""Daemon and background tasks router."""

from datetime import datetime, timezone

from fastapi import APIRouter, Request
from fastapi.responses import Response

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1/daemon", tags=["daemon"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.post("/health-check")
async def health_check(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    from src.lint_tools import run_wiki_lint
    wiki = Wiki(config["wiki_path"])
    lint_result = run_wiki_lint(wiki)
    return {
        "data": {
            "total_pages": lint_result.get("total_pages", 0),
            "orphan_pages": sum(1 for i in lint_result.get("issues", []) if i.get("type") == "ORPHAN"),
            "stale_pages": 0,
            "missing_frontmatter": sum(1 for i in lint_result.get("issues", []) if i.get("type") == "MISSING-FRONTMATTER"),
            "run_at": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.post("/reindex")
async def reindex(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    entries = wiki.walk_wiki()
    return {
        "data": {
            "total_pages": len(entries),
            "categories_indexed": len(set(e.get("category", "") for e in entries)),
            "run_at": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.get("/notifications")
async def get_notifications(unread_only: bool = False, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    try:
        from src.notifications import NotificationManager
        nm = NotificationManager(config["wiki_path"])
        notifications = nm.get_all()
        if unread_only:
            notifications = [n for n in notifications if not n.get("read", False)]
        return {"data": notifications}
    except Exception:
        return {"data": []}


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str, request: Request):
    await verify_api_key(request)
    return Response(status_code=204)


@router.post("/contradictions/scan")
async def scan_contradictions(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.contradiction import ContradictionDetector
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    detector = ContradictionDetector(wiki)
    result = detector.scan()
    return {
        "data": {
            "pages_scanned": result.get("pages_scanned", 0),
            "contradictions_found": result.get("total_found", 0),
            "contradictions": result.get("contradictions", []),
        }
    }


@router.post("/concepts/distill")
async def distill_concepts(min_cluster_size: int = 3, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    from src.concept_distillation import ConceptDistiller
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    distiller = ConceptDistiller(wiki)
    suggestions = distiller.suggest_pages(min_cluster_size=min_cluster_size)
    return {
        "data": {
            "clusters_found": len(suggestions),
            "page_suggestions": suggestions,
        }
    }


@router.post("/stale-pages")
async def find_stale_pages(days: int = 30, request: Request = None):
    await verify_api_key(request)
    config = _load_config()
    from src.graph_analytics import GraphAnalytics
    ga = GraphAnalytics(config["wiki_path"])
    ga.build()
    orphans = ga.get_orphan_entities()
    return {"data": [{"entity": e, "days_stale": days} for e in orphans]}