"""MCP tools for semantic search."""

from pathlib import Path

from ..semantic_search import SemanticSearch

_SEMANTIC_SEARCH_INSTANCE = None
_WIKI_PATH = None


def _get_semantic_search(wiki_path: str) -> SemanticSearch:
    global _SEMANTIC_SEARCH_INSTANCE, _WIKI_PATH
    if _SEMANTIC_SEARCH_INSTANCE is None or _WIKI_PATH != wiki_path:
        db_path = str(Path(wiki_path) / ".obsidian" / "vectors.json")
        _SEMANTIC_SEARCH_INSTANCE = SemanticSearch(wiki_path, db_path=db_path)
        _WIKI_PATH = wiki_path
    return _SEMANTIC_SEARCH_INSTANCE


def register_semantic_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def semantic_search(query: str, limit: int = 10) -> str:
        """Search wiki using semantic similarity (meaning-based search).

        Finds pages whose content embeddings are most similar to the query
        embedding. Uses cosine similarity for ranking. Better at finding
        conceptually related content than exact keyword matching.

        Args:
            query: Natural language query describing what you're looking for
            limit: Maximum number of results (default 10)
        """
        ss = _get_semantic_search(wiki_path)
        results = ss.search(query, limit=limit)
        return ss.to_markdown(results)

    @mcp.tool()
    def reindex_wiki() -> str:
        """Rebuild the semantic search index for all wiki pages.

        Reads every markdown page, generates embeddings, and stores them
        in the vector database. Run this after adding or modifying many
        pages, or after changing the embedding model.

        Returns a summary with pages indexed and any errors.
        """
        ss = _get_semantic_search(wiki_path)
        result = ss.index_wiki()
        lines = [
            "Indexing complete.",
            f"Pages indexed: {result['pages_indexed']}",
        ]
        if result["errors"]:
            lines.append(f"Errors: {len(result['errors'])}")
            for err in result["errors"][:5]:
                lines.append(f"  - {err}")
        return "\n".join(lines)

    @mcp.tool()
    def hybrid_search(query: str, limit: int = 10) -> str:
        """Combined keyword + semantic search for best results.

        Runs both full-text keyword search and semantic similarity search,
        then blends the results with keyword matches contributing 40% and
        semantic matches 60% of the final score. Pages found by both
        methods get the highest ranking.

        Use this as the default search tool when you want comprehensive results.

        Args:
            query: Search query for both keyword and semantic matching
            limit: Maximum number of results (default 10)
        """
        ss = _get_semantic_search(wiki_path)
        results = ss.hybrid_search(query, limit=limit)
        return ss.to_markdown(results)
