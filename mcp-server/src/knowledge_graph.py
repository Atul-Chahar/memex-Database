"""Knowledge graph built from wiki entities and relationships."""

from collections import deque

from .entities import EntityExtractor
from .relationships import RelationshipExtractor


class KnowledgeGraph:
    def __init__(self):
        self.extractor = EntityExtractor()
        self.rel_extractor = RelationshipExtractor()
        self.graph: dict[str, dict] = {}
        self._built = False

    def _ensure_built(self, wiki=None):
        if not self._built and wiki is not None:
            self.build_from_wiki(wiki)

    def build_from_wiki(self, wiki) -> dict:
        pages = wiki.walk_wiki()
        seen = set()
        for entry in pages:
            path = entry["path"]
            if path in seen:
                continue
            seen.add(path)
            try:
                content = wiki.read_section(path.replace(".md", ""))
                self.add_page(content, path)
            except Exception:
                continue
        self._built = True
        return self.get_stats()

    def add_page(self, content: str, page_id: str):
        entities = self.extractor.extract(content, page_id)
        entity_names = [e.name for e in entities]

        for entity in entities:
            key = entity.name.lower()
            if key not in self.graph:
                self.graph[key] = {
                    "name": entity.name,
                    "type": entity.type,
                    "pages": set(),
                    "connections": {},
                    "frequency": 0,
                }
            self.graph[key]["pages"].add(entity.page_id)
            self.graph[key]["frequency"] += entity.mentions

        relations = self.rel_extractor.extract(content, page_id, entity_names)
        for rel in relations:
            src_key = rel.source.lower()
            tgt_key = rel.target.lower()
            if src_key in self.graph:
                self.graph[src_key]["connections"][tgt_key] = {
                    "type": rel.type,
                    "source": rel.source,
                    "target": rel.target,
                    "confidence": max(
                        rel.confidence,
                        self.graph[src_key]["connections"].get(tgt_key, {}).get("confidence", 0),
                    ),
                }
            if tgt_key in self.graph:
                reverse_type = self._reverse_rel_type(rel.type)
                self.graph[tgt_key]["connections"][src_key] = {
                    "type": reverse_type,
                    "source": rel.target,
                    "target": rel.source,
                    "confidence": max(
                        rel.confidence,
                        self.graph[tgt_key]["connections"].get(src_key, {}).get("confidence", 0),
                    ),
                }

    def _reverse_rel_type(self, rel_type: str) -> str:
        mapping: dict[str, str] = {
            "is_a": "has_instance",
            "has": "belongs_to",
            "works_for": "employs",
            "located_in": "contains",
            "part_of": "contains",
            "created": "created_by",
            "uses": "used_by",
        }
        return mapping.get(rel_type, "related_to")

    def query(self, entity: str) -> dict:
        key = entity.lower()
        if key not in self.graph:
            for k, v in self.graph.items():
                if v["name"].lower() == key:
                    key = k
                    break
            else:
                return {"error": f"Entity '{entity}' not found in knowledge graph"}

        node = self.graph[key]
        connections = []
        for conn_key, conn_info in node["connections"].items():
            conn_node = self.graph.get(conn_key)
            connections.append({
                "entity": conn_info["target"] if conn_node else conn_key,
                "type": conn_info["type"],
                "confidence": conn_info["confidence"],
            })

        return {
            "name": node["name"],
            "type": node["type"],
            "frequency": node["frequency"],
            "pages": sorted(node["pages"]),
            "connections": sorted(connections, key=lambda c: c["confidence"], reverse=True),
        }

    def find_path(self, source: str, target: str) -> list[str]:
        src_key = source.lower()
        tgt_key = target.lower()

        name_to_key: dict[str, str] = {}
        for k, v in self.graph.items():
            name_to_key[v["name"].lower()] = k

        src_key = name_to_key.get(src_key, src_key)
        tgt_key = name_to_key.get(tgt_key, tgt_key)

        if src_key not in self.graph or tgt_key not in self.graph:
            return []

        queue = deque([(src_key, [src_key])])
        visited = {src_key}

        while queue:
            current, path = queue.popleft()
            if current == tgt_key:
                return [self.graph[k]["name"] for k in path]

            for neighbor in self.graph[current]["connections"]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return []

    def get_entity_network(self, entity: str, depth: int = 1) -> dict:
        key = entity.lower()
        for k, v in self.graph.items():
            if v["name"].lower() == key:
                key = k
                break
        else:
            return {"error": f"Entity '{entity}' not found in knowledge graph"}

        if key not in self.graph:
            return {"error": f"Entity '{entity}' not found in knowledge graph"}

        nodes: set[str] = {key}
        edges: list[dict] = []
        frontier = {key}
        levels: dict[str, int] = {key: 0}

        for d in range(depth):
            next_frontier: set[str] = set()
            for node in frontier:
                for conn_key, conn_info in self.graph[node]["connections"].items():
                    if conn_key not in nodes:
                        nodes.add(conn_key)
                        levels[conn_key] = d + 1
                    edges.append({
                        "source": self.graph[node]["name"],
                        "target": conn_info["target"],
                        "type": conn_info["type"],
                        "confidence": conn_info["confidence"],
                    })
                    if conn_key not in levels:
                        next_frontier.add(conn_key)
            frontier = next_frontier
            if not frontier:
                break

        node_list = []
        for n in nodes:
            node_list.append({
                "name": self.graph[n]["name"],
                "type": self.graph[n]["type"],
                "frequency": self.graph[n]["frequency"],
                "distance": levels.get(n, -1),
            })

        return {
            "entity": self.graph[key]["name"],
            "nodes": sorted(node_list, key=lambda x: x["distance"]),
            "edges": edges,
        }

    def get_stats(self) -> dict:
        type_counts: dict[str, int] = {}
        total_relationships = 0
        pages_indexed: set[str] = set()

        for entity in self.graph.values():
            t = entity["type"]
            type_counts[t] = type_counts.get(t, 0) + 1
            total_relationships += len(entity["connections"])
            pages_indexed.update(entity["pages"])

        return {
            "total_entities": len(self.graph),
            "entity_types": type_counts,
            "total_relationships": total_relationships,
            "pages_indexed": len(pages_indexed),
        }
