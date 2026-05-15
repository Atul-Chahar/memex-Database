"""Citation graph for tracking source relationships."""
from collections import defaultdict

from .citations import Citation


class CitationGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = []
        self._neighbors = defaultdict(set)

    def add_citation(self, citation: Citation):
        node_key = citation.page_id
        if node_key not in self.nodes:
            self.nodes[node_key] = {
                "type": "page",
                "citation_count": 0,
                "cited_by": [],
            }
        self.nodes[node_key]["citation_count"] += 1

        target_key = citation.source_id
        if target_key not in self.nodes:
            self.nodes[target_key] = {
                "type": "page",
                "citation_count": 0,
                "cited_by": [],
            }

        edge = (node_key, citation.source_id, {
            "source_type": citation.source_type,
            "confidence": citation.confidence,
            "line_number": citation.line_number,
        })
        self.edges.append(edge)
        self._neighbors[node_key].add(citation.source_id)

    def get_page_citations(self, page_id: str) -> dict:
        outgoing = [
            e for e in self.edges if e[0] == page_id
        ]
        incoming = [
            e for e in self.edges if e[1] == page_id
        ]
        return {
            "page_id": page_id,
            "references_from": [
                {"target": e[1], "confidence": e[2]["confidence"]} for e in outgoing
            ],
            "referenced_by": [
                {"source": e[0], "confidence": e[2]["confidence"]} for e in incoming
            ],
            "reference_count": len(outgoing),
            "cited_by_count": len(incoming),
        }

    def find_missing_citations(self) -> list[dict]:
        results = []
        for node_id, node_data in self.nodes.items():
            if node_data["citation_count"] == 0:
                results.append({
                    "page_id": node_id,
                    "type": "no_citations",
                    "message": "Page has no outgoing citations",
                })
        return results

    def get_citation_network(self, page_id: str, depth: int = 1) -> dict:
        visited = set()
        queue = [(page_id, 0)]
        nodes = {}
        edges_out = []

        while queue:
            current, current_depth = queue.pop(0)
            if current in visited or current_depth > depth:
                continue
            visited.add(current)

            if current in self.nodes:
                nodes[current] = self.nodes[current]
            for edge in self.edges:
                if edge[0] == current:
                    edges_out.append({
                        "source": edge[0],
                        "target": edge[1],
                        "metadata": edge[2],
                    })
                    if edge[1] not in visited:
                        queue.append((edge[1], current_depth + 1))

        return {
            "root": page_id,
            "depth": depth,
            "nodes": list(nodes.keys()),
            "edges": edges_out,
        }
