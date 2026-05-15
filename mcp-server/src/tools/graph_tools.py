"""MCP tools for graph analytics and keyword search."""

import json

from ..graph_analytics import GraphAnalytics
from ..token_index import TokenIndex

_ga: GraphAnalytics | None = None


def _get_ga(wiki_path: str) -> GraphAnalytics:
    global _ga
    if _ga is None:
        _ga = GraphAnalytics(wiki_path)
    return _ga


def register_graph_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def get_entity_neighborhood(entity_name: str, depth: int = 1) -> str:
        """Get the local subgraph around an entity.

        Returns nodes and edges within N hops of the entity.
        Useful for exploring related concepts.

        Args:
            entity_name: Name of the central entity
            depth: How many hops to expand (default 1, max 3)
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.get_entity_neighborhood(entity_name, depth=depth)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_most_connected_entities(limit: int = 10) -> str:
        """Find entities with highest PageRank in the knowledge graph.

        These are the most central/conceptually important entities
        based on their position in the relationship network.

        Args:
            limit: Number of top entities to return (default 10)
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.pagerank(top_n=limit)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_knowledge_clusters(min_size: int = 3) -> str:
        """Find clusters of co-occurring entities.

        Entities that frequently appear together on the same pages
        form a cluster — likely related topics or projects.

        Args:
            min_size: Minimum cluster size to include (default 3)
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.clusters(min_size=min_size)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_dead_end_entities() -> str:
        """Find entities that have no connections in the knowledge graph.

        These may indicate: typos in wikilinks, missing cross-references,
        or isolated topics needing integration.
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.dead_ends()
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_connected_components() -> str:
        """Find connected components in the knowledge graph.

        Groups of entities that are tightly interconnected suggest
        strong topical or project relationships.
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.connected_components()
        return json.dumps(result, indent=2)

    @mcp.tool()
    def get_most_referenced_entities(limit: int = 10) -> str:
        """Find entities that appear across the most pages.

        High page co-occurrence suggests important or cross-cutting
        concepts that connect many areas of the wiki.

        Args:
            limit: Number of top entities to return (default 10)
        """
        ga = _get_ga(wiki_path)
        ga.build()
        result = ga.most_referenced(top_n=limit)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def keyword_search(query: str, limit: int = 10) -> str:
        """Fast keyword search using inverted token index (O(1) per term).

        Unlike semantic_search which uses meaning, keyword_search matches
        exact terms. Use this for code names, specific phrases, exact titles.

        Args:
            query: Search terms (all must match for AND search)
            limit: Maximum results to return (default 10)
        """
        ti = TokenIndex(wiki_path)
        ti.build_from_wiki(wiki_path)
        results = ti.search(query, max_results=limit)
        return json.dumps(results, indent=2)

    @mcp.tool()
    def keyword_search_or(query: str, limit: int = 10) -> str:
        """Fast OR keyword search using inverted token index.

        Returns pages that contain ANY of the search terms.

        Args:
            query: Search terms (any can match)
            limit: Maximum results to return (default 10)
        """
        ti = TokenIndex(wiki_path)
        ti.build_from_wiki(wiki_path)
        results = ti.search_or(query, max_results=limit)
        return json.dumps(results, indent=2)
