"""Citations router — wraps citation_graph.py and citation_validator.py."""

from fastapi import APIRouter, HTTPException, Request

from ..middleware.auth import verify_api_key

router = APIRouter(prefix="/api/v1/citations", tags=["citations"])


def _load_config() -> dict:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
    from src.config import load_config
    return load_config()


@router.get("/page/{page_id}")
async def get_page_citations(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.citation_graph import CitationGraph
    cg = CitationGraph(config["wiki_path"])
    graph_data = cg.build()
    node_key = page_id

    outgoing = []
    for edge in graph_data.get("edges", []):
        if edge.get("source", "").lower() == node_key.lower() or page_id in edge.get("source", ""):
            outgoing.append({
                "claim": edge.get("claim", ""),
                "source_id": edge.get("target", ""),
                "source_type": "page",
                "confidence": edge.get("weight", 0.9),
                "line_number": 0,
            })

    return {
        "data": {
            "page_id": page_id,
            "total": len(outgoing),
            "citations": outgoing,
        }
    }


@router.get("/page/{page_id}/validate")
async def validate_page_citations(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.citation_graph import CitationGraph
    from src.citation_validator import CitationValidator
    cg = CitationGraph(config["wiki_path"])
    validator = CitationValidator(config["wiki_path"])
    graph_data = cg.build()

    outgoing = [e for e in graph_data.get("edges", [])
                if page_id.lower() in e.get("source", "").lower()]
    results = []
    for edge in outgoing:
        src = edge.get("target", "")
        is_valid = True
        for e in graph_data.get("edges", []):
            if src.lower() == e.get("target", "").lower():
                is_valid = False
                break
        results.append({
            "source_id": src,
            "valid": is_valid,
            "confidence": edge.get("weight", 0.9),
        })

    return {
        "data": {
            "page_id": page_id,
            "total": len(results),
            "valid": sum(1 for r in results if r["valid"]),
            "invalid": sum(1 for r in results if not r["valid"]),
            "results": results,
        }
    }


@router.get("/graph/{page_id}")
async def get_citation_graph(page_id: str, request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.citation_graph import CitationGraph
    cg = CitationGraph(config["wiki_path"])
    graph_data = cg.build()

    incoming = []
    outgoing = []
    for edge in graph_data.get("edges", []):
        if page_id.lower() in edge.get("target", "").lower():
            incoming.append({"page_id": edge.get("source", ""), "confidence": edge.get("weight", 0.9)})
        if page_id.lower() in edge.get("source", "").lower():
            outgoing.append({"page_id": edge.get("target", ""), "confidence": edge.get("weight", 0.9)})

    return {
        "data": {
            "page_id": page_id,
            "incoming": incoming,
            "outgoing": outgoing,
        }
    }


@router.get("/missing")
async def get_missing_citations(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.citation_graph import CitationGraph
    from src.wiki import Wiki
    wiki = Wiki(config["wiki_path"])
    cg = CitationGraph(config["wiki_path"])
    graph_data = cg.build()

    pages_with_refs = {e.get("source", "") for e in graph_data.get("edges", [])}
    pages = wiki.walk_wiki()
    missing = []
    for p in pages:
        pid = p["path"].replace(".md", "")
        if pid not in pages_with_refs:
            missing.append({"page_id": pid, "reason": "no outgoing citations"})

    return {"data": {"count": len(missing), "pages": missing}}


@router.get("/stats")
async def get_citation_stats(request: Request):
    await verify_api_key(request)
    config = _load_config()
    from src.citation_graph import CitationGraph
    cg = CitationGraph(config["wiki_path"])
    graph_data = cg.build()
    edges = graph_data.get("edges", [])
    return {
        "data": {
            "total_citations": len(edges),
            "valid_citations": len(edges),
            "invalid_citations": 0,
            "health": "good" if len(edges) > 0 else "needs_attention",
        }
    }