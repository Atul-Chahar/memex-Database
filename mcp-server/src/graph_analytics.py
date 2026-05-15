"""Graph analytics built on top of the knowledge graph."""

from collections import defaultdict

import networkx as nx

from .knowledge_graph import KnowledgeGraph
from .wiki import Wiki


class GraphAnalytics:
    def __init__(self, wiki_path: str):
        self.wiki_path = wiki_path
        self._kg: KnowledgeGraph | None = None
        self._token_index: dict[str, set[str]] | None = None
        self._built = False

    def build(self) -> None:
        if self._built:
            return
        wiki = Wiki(self.wiki_path)
        self._kg = KnowledgeGraph()
        self._kg.build_from_wiki(wiki)
        self._build_token_index(wiki)
        self._built = True

    def _build_token_index(self, wiki: Wiki) -> None:
        self._token_index = defaultdict(set)
        pages = wiki.walk_wiki()
        for entry in pages:
            path = entry["path"]
            try:
                content = wiki.read_section(path.replace(".md", ""))
                tokens = self._tokenize(content)
                for token in tokens:
                    self._token_index[token].add(path)
            except Exception:
                continue

    def _tokenize(self, text: str) -> list[str]:
        import re

        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        tokens = text.split()
        return [t for t in tokens if len(t) > 2]

    def pagerank(self, top_n: int = 10) -> list[dict]:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return []

        g = nx.DiGraph()
        for entity_key, entity_data in self._kg.graph.items():
            g.add_node(entity_key, **entity_data)
            for conn_key in entity_data["connections"]:
                if conn_key in self._kg.graph:
                    g.add_edge(entity_key, conn_key)

        if g.number_of_nodes() == 0:
            return []

        try:
            pr = nx.pagerank(g, alpha=0.85, max_iter=100)
        except Exception:
            pr = {}

        ranked = []
        for key, score in sorted(pr.items(), key=lambda x: x[1], reverse=True)[:top_n]:
            node = self._kg.graph[key]
            ranked.append({
                "entity": node["name"],
                "type": node["type"],
                "score": round(score, 6),
                "connections": len(node["connections"]),
                "frequency": node["frequency"],
            })
        return ranked

    def connected_components(self) -> list[dict]:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return []

        g = nx.Graph()
        for entity_key, entity_data in self._kg.graph.items():
            g.add_node(entity_key)
            for conn_key in entity_data["connections"]:
                if conn_key in self._kg.graph:
                    g.add_edge(entity_key, conn_key)

        components = []
        for i, comp in enumerate(nx.connected_components(g), 1):
            comp_nodes = list(comp)
            connections_sample = []
            for n in comp_nodes[:2]:
                conns = list(self._kg.graph[n]["connections"].keys())[:2]
                connections_sample.extend(
                    [(self._kg.graph[n]["name"], self._kg.graph.get(c, {}).get("name", c))
                     for c in conns]
                )

            components.append({
                "id": i,
                "size": len(comp_nodes),
                "entities": [self._kg.graph[n]["name"] for n in comp_nodes],
                "sample_connections": connections_sample[:5],
            })

        return sorted(components, key=lambda c: c["size"], reverse=True)

    def most_referenced(self, top_n: int = 10) -> list[dict]:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return []

        by_page = defaultdict(set)
        for entity_key, entity_data in self._kg.graph.items():
            for page in entity_data["pages"]:
                by_page[entity_key].add(page)

        referenced = []
        for entity_key, pages in sorted(
            by_page.items(), key=lambda x: len(x[1]), reverse=True
        )[:top_n]:
            if entity_key in self._kg.graph:
                node = self._kg.graph[entity_key]
                referenced.append({
                    "entity": node["name"],
                    "type": node["type"],
                    "page_count": len(pages),
                    "pages": sorted(list(pages))[:5],
                })
        return referenced

    def dead_ends(self) -> list[dict]:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return []

        dead = []
        for entity_key, entity_data in self._kg.graph.items():
            has_outgoing = len(entity_data["connections"]) > 0
            has_incoming = False
            for other_key, other_data in self._kg.graph.items():
                if entity_key in other_data["connections"]:
                    has_incoming = True
                    break
            if not has_outgoing and not has_incoming:
                dead.append({
                    "entity": entity_data["name"],
                    "type": entity_data["type"],
                    "frequency": entity_data["frequency"],
                    "pages": sorted(list(entity_data["pages"]))[:3],
                })
        return dead

    def clusters(self, min_size: int = 3) -> list[dict]:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return []

        page_to_entities: dict[str, set[str]] = defaultdict(set)
        for entity_key, entity_data in self._kg.graph.items():
            for page in entity_data["pages"]:
                page_to_entities[page].add(entity_key)

        cooccurrence: dict[tuple[str, str], int] = defaultdict(int)
        for page, entities in page_to_entities.items():
            entities_list = sorted(entities)
            for i, e1 in enumerate(entities_list):
                for e2 in entities_list[i + 1:]:
                    pair = (e1, e2) if e1 < e2 else (e2, e1)
                    cooccurrence[pair] += 1

        g = nx.Graph()
        for (e1, e2), weight in cooccurrence.items():
            if weight >= 1:
                g.add_edge(e1, e2, weight=weight)

        if g.number_of_nodes() == 0:
            return []

        clusters_out = []
        seen_clusters: set[frozenset] = set()

        for component in nx.connected_components(g):
            comp_set = frozenset(component)
            if comp_set in seen_clusters or len(component) < min_size:
                continue
            seen_clusters.add(comp_set)

            cluster_entities = []
            for entity_key in component:
                if entity_key in self._kg.graph:
                    cluster_entities.append(self._kg.graph[entity_key]["name"])

            edges = list(g.edges(component))[:5]

            clusters_out.append({
                "id": len(clusters_out) + 1,
                "size": len(component),
                "entities": cluster_entities,
                "sample_edges": [
                    (self._kg.graph.get(e1, {}).get("name", e1),
                     self._kg.graph.get(e2, {}).get("name", e2))
                    for e1, e2 in edges
                ],
            })

        return sorted(clusters_out, key=lambda c: c["size"], reverse=True)

    def get_entity_neighborhood(self, entity_name: str, depth: int = 1) -> dict:
        if not self._built or self._kg is None:
            self.build()
        if self._kg is None:
            return {"error": "Knowledge graph not available"}

        entity_key = None
        for k, v in self._kg.graph.items():
            if v["name"].lower() == entity_name.lower():
                entity_key = k
                break

        if entity_key is None:
            for k in self._kg.graph:
                if entity_name.lower() in k:
                    entity_key = k
                    break

        if entity_key is None or entity_key not in self._kg.graph:
            return {"error": f"Entity '{entity_name}' not found in knowledge graph"}

        depth = min(depth, 3)
        result = self._kg.get_entity_network(entity_name, depth)
        return result
