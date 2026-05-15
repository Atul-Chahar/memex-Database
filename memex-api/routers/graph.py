"""Knowledge graph router — wraps knowledge_graph.py and graph_analytics.py."""

import sys
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from ..middleware.auth import verify_api_key

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mcp-server"))
from src.config import load_config
from src.graph_analytics import GraphAnalytics
from src.knowledge_graph import KnowledgeGraph
from src.wiki import Wiki

router = APIRouter(prefix="/api/v1/graph", tags=["graph"])


@router.get("")
async def get_graph_stats(request: Request):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    kg = KnowledgeGraph()
    kg.build_from_wiki(wiki)

    entity_types: dict[str, int] = {}
    for node in kg.graph.values():
        t = node.get("type", "concept")
        entity_types[t] = entity_types.get(t, 0) + 1

    return {
        "data": {
            "total_entities": len(kg.graph),
            "total_relationships": sum(len(n.get("connections", {})) for n in kg.graph.values()) // 2,
            "entity_types": entity_types,
            "pages_indexed": len(wiki.walk_wiki()),
            "built_at": datetime.now(timezone.utc).isoformat(),
        }
    }


@router.get("/entities")
async def list_entities(type: str | None = None, page: int = 1, per_page: int = 50, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    kg = KnowledgeGraph()
    kg.build_from_wiki(wiki)

    entities = []
    for key, node in kg.graph.items():
        if type and node.get("type") != type:
            continue
        entities.append({
            "name": node.get("name", key),
            "type": node.get("type", "concept"),
            "mention_count": node.get("frequency", 0),
            "pages": list(node.get("pages", set())),
            "connections": list(node.get("connections", {}).keys()),
        })

    total = len(entities)
    per_page = min(per_page, 200)
    start = (page - 1) * per_page
    sliced = entities[start:start + per_page]
    return {
        "data": sliced,
        "meta": {"total": total, "page": page, "per_page": per_page, "total_pages": (total + per_page - 1) // per_page if per_page else 0},
    }


@router.get("/entities/{name}")
async def get_entity(name: str, request: Request):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    kg = KnowledgeGraph()
    kg.build_from_wiki(wiki)

    key = name.lower()
    if key not in kg.graph:
        raise HTTPException(status_code=404, detail={
            "error": {"code": "not_found", "message": f"Entity '{name}' not found", "details": []}
        })
    node = kg.graph[key]
    return {
        "data": {
            "name": node.get("name", name),
            "type": node.get("type", "concept"),
            "mention_count": node.get("frequency", 0),
            "pages": list(node.get("pages", set())),
            "connections": [
                {"entity": tgt, "relationship": info.get("type", ""), "confidence": 0.9}
                for tgt, info in node.get("connections", {}).items()
            ],
            "contexts": [],
        }
    }


@router.get("/entities/{name}/network")
async def get_entity_network(name: str, depth: int = 1, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    kg = KnowledgeGraph()
    kg.build_from_wiki(wiki)

    key = name.lower()
    if key not in kg.graph:
        raise HTTPException(status_code=404, detail={
            "error": {"code": "not_found", "message": f"Entity '{name}' not found", "details": []}
        })

    depth = min(max(depth, 1), 3)
    visited = set()
    queue = deque([(key, 0)])
    nodes = []
    edges = []

    while queue:
        current, d = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        node = kg.graph.get(current, {})
        nodes.append({"id": node.get("name", current), "type": node.get("type", "concept")})
        if d < depth:
            for tgt in node.get("connections", {}):
                if tgt not in visited:
                    edges.append({
                        "source": node.get("name", current),
                        "target": kg.graph.get(tgt, {}).get("name", tgt),
                        "relationship": node["connections"][tgt].get("type", ""),
                        "confidence": 0.9,
                    })
                if tgt not in visited:
                    queue.append((tgt, d + 1))

    return {"data": {"center": name, "depth": depth, "nodes": nodes, "edges": edges}}


@router.get("/path")
async def find_path(source: str, target: str, request: Request):
    await verify_api_key(request)
    config = load_config()
    wiki = Wiki(config["wiki_path"])
    kg = KnowledgeGraph()
    kg.build_from_wiki(wiki)

    sk, tk = source.lower(), target.lower()
    if sk not in kg.graph or tk not in kg.graph:
        raise HTTPException(status_code=404, detail={
            "error": {"code": "not_found", "message": "Source or target entity not found", "details": []}
        })

    visited = {sk: [sk]}
    queue = deque([sk])
    while queue:
        curr = queue.popleft()
        if curr == tk:
            path = visited[curr]
            return {"data": {"path": path, "length": len(path)}}
        for neighbor in kg.graph.get(curr, {}).get("connections", {}):
            if neighbor not in visited:
                visited[neighbor] = visited[curr] + [neighbor]
                queue.append(neighbor)

    raise HTTPException(status_code=404, detail={
        "error": {"code": "no_path_found", "message": f"No path found between '{source}' and '{target}'", "details": []}
    })


@router.get("/analytics/pagerank")
async def get_pagerank(limit: int = 10, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    ga = GraphAnalytics(config["wiki_path"])
    ga.build()
    result = ga.pagerank(top_n=min(limit, 100))
    return {
        "data": [{"entity": r.get("entity", ""), "score": r.get("score", 0.0), "rank": i + 1}
                 for i, r in enumerate(result)],
        "meta": {"total_entities": len(result)},
    }


@router.get("/analytics/clusters")
async def get_clusters(min_size: int = 3, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    ga = GraphAnalytics(config["wiki_path"])
    ga.build()
    clusters = ga.get_clusters(min_size=min_size)
    return {
        "data": [{"cluster_id": i + 1, "members": c, "size": len(c), "coherence": 0.8}
                 for i, c in enumerate(clusters)],
        "meta": {"total_clusters": len(clusters)},
    }


@router.get("/analytics/dead-ends")
async def get_dead_ends(request: Request):
    await verify_api_key(request)
    config = load_config()
    ga = GraphAnalytics(config["wiki_path"])
    ga.build()
    orphans = ga.get_orphan_entities()
    return {"data": [{"entity": e} for e in orphans], "meta": {"total_dead_ends": len(orphans)}}


@router.get("/analytics/most-referenced")
async def get_most_referenced(limit: int = 10, request: Request = None):
    await verify_api_key(request)
    config = load_config()
    ga = GraphAnalytics(config["wiki_path"])
    ga.build()
    refs = ga.get_most_referenced_entities(min_freq=1)
    data = [{"entity": r.get("entity", ""), "count": r.get("frequency", 0), "rank": i + 1}
            for i, r in enumerate(refs[:min(limit, 100)])]
    return {"data": data, "meta": {"total_entities": len(refs)}}