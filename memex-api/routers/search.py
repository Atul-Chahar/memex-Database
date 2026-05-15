"""Search router — wraps semantic_search.py and token_index.py."""

import sys
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Request

from ..middleware.auth import verify_api_key

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
from src.config import load_config
from src.semantic_search import SemanticSearch
from src.wiki import Wiki

router = APIRouter(prefix="/api/v1/search", tags=["search"])


@router.get("")
async def keyword_search(q: str, limit: int = 10, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    results = wiki.search(q, max_results=min(limit, 50))
    data = []
    for i, r in enumerate(results):
        data.append({
            "rank": i + 1,
            "page_id": r["path"].replace(".md", "").replace("/", "-"),
            "title": r.get("title", ""),
            "snippet": r.get("preview", "")[:200],
            "score": 1.0 - (i * 0.05),
            "path": r["path"].replace(".md", ""),
            "updated": "",
        })
    return {
        "data": data,
        "meta": {"query": q, "total": len(data), "method": "keyword"},
    }


@router.get("/semantic")
async def semantic_search(q: str, limit: int = 10, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    try:
        ss = SemanticSearch(config["wiki_path"])
        results = ss.search(q, top_k=min(limit, 50))
        data = []
        for i, r in enumerate(results):
            data.append({
                "rank": i + 1,
                "page_id": r.get("page_id", ""),
                "title": r.get("title", ""),
                "snippet": r.get("text", "")[:200],
                "score": r.get("score", 0.0),
                "path": r.get("page_id", "").replace("-", "/"),
                "updated": "",
            })
        return {"data": data, "meta": {"query": q, "total": len(data), "method": "semantic"}}
    except Exception as e:
        return {"data": [], "meta": {"query": q, "total": 0, "method": "semantic", "error": str(e)}}


@router.get("/hybrid")
async def hybrid_search(q: str, limit: int = 10, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])

    kw_results = wiki.search(q, max_results=min(limit, 50))
    kw_map = {}
    for i, r in enumerate(kw_results):
        pid = r["path"].replace(".md", "").replace("/", "-")
        kw_map[pid] = {
            "page_id": pid,
            "title": r.get("title", ""),
            "snippet": r.get("preview", "")[:200],
            "kw_score": 1.0 - (i * 0.05),
            "sem_score": 0.0,
        }

    try:
        ss = SemanticSearch(config["wiki_path"])
        sem_results = ss.search(q, top_k=min(limit, 50))
        for r in sem_results:
            pid = r.get("page_id", "")
            if pid in kw_map:
                kw_map[pid]["sem_score"] = r.get("score", 0.0)
            else:
                kw_map[pid] = {
                    "page_id": pid,
                    "title": r.get("title", ""),
                    "snippet": r.get("text", "")[:200],
                    "kw_score": 0.0,
                    "sem_score": r.get("score", 0.0),
                }
    except Exception:
        pass

    sorted_items = sorted(kw_map.values(), key=lambda x: 0.4 * x["kw_score"] + 0.6 * x["sem_score"], reverse=True)[:limit]
    data = []
    for i, item in enumerate(sorted_items):
        data.append({
            "rank": i + 1,
            **item,
            "score": 0.4 * item["kw_score"] + 0.6 * item["sem_score"],
            "path": item["page_id"].replace("-", "/"),
        })

    return {
        "data": data,
        "meta": {"query": q, "total": len(data), "method": "hybrid", "keyword_weight": 0.4, "semantic_weight": 0.6},
    }


@router.post("/index/rebuild")
async def rebuild_index(request: Request):
    await verify_api_key(request)
    config = load_config()
    import threading
    ss = SemanticSearch(config["wiki_path"])

    def background_index():
        ss.index_wiki()

    t = threading.Thread(target=background_index, daemon=True)
    t.start()
    return {
        "data": {
            "status": "indexing",
            "pages_indexed": 0,
            "started_at": datetime.now(timezone.utc).isoformat(),
        },
        "meta": {},
        "message": "Index rebuild started in background",
    }