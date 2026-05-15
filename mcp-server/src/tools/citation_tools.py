"""MCP tools for citation management."""
import json

from ..citation_graph import CitationGraph
from ..citation_validator import CitationValidator
from ..citations import CitationExtractor
from ..wiki import Wiki


def register_citation_tools(mcp):
    wiki_path = mcp.config["wiki_path"]
    extractor = CitationExtractor()
    validator = CitationValidator(wiki_path)

    @mcp.tool()
    def extract_citations(page_id: str) -> str:
        """Extract all citations from a wiki page. Returns JSON.

        Finds [[wikilinks]], source:/from: references, and markdown links.
        Each citation includes claim text, source type, confidence score,
        and line number.

        Args:
            page_id: Page path relative to wiki root (e.g. 'research/papers/2024/transformer')
        """
        wiki = Wiki(wiki_path)
        content = wiki.read_section(page_id)
        citations = extractor.extract_citations(content, page_id)
        results = [{
            "claim": c.claim,
            "source_id": c.source_id,
            "source_type": c.source_type,
            "confidence": c.confidence,
            "page_id": c.page_id,
            "line_number": c.line_number,
        } for c in citations]
        return json.dumps({"citations": results, "count": len(results)}, indent=2)

    @mcp.tool()
    def validate_citations(page_id: str) -> str:
        """Validate citations for a wiki page. Returns JSON with validation results.

        Checks if each cited source exists in the wiki, evaluates confidence scores,
        and reports any issues found.

        Args:
            page_id: Page path relative to wiki root
        """
        wiki = Wiki(wiki_path)
        content = wiki.read_section(page_id)
        citations = extractor.extract_citations(content, page_id)
        results = validator.validate_all_citations(citations)
        valid_count = sum(1 for r in results if r["valid"])
        return json.dumps({
            "page_id": page_id,
            "total": len(results),
            "valid": valid_count,
            "invalid": len(results) - valid_count,
            "results": results,
        }, indent=2)

    @mcp.tool()
    def get_citation_graph(page_id: str) -> str:
        """Get citation network for a wiki page. Returns JSON with nodes and edges.

        Shows what the page references (outgoing) and what references the page (incoming).
        Includes citation confidence and source type metadata.

        Args:
            page_id: Page path relative to wiki root
        """
        wiki = Wiki(wiki_path)
        graph = CitationGraph()

        all_pages = wiki.walk_wiki()
        for page in all_pages:
            rel = page["path"].replace(".md", "")
            content = wiki.read_section(rel)
            for citation in extractor.extract_citations(content, rel):
                graph.add_citation(citation)

        network = graph.get_page_citations(page_id)
        return json.dumps(network, indent=2)

    @mcp.tool()
    def find_missing_citations() -> str:
        """Find all pages with missing citations. Returns JSON list.

        Scans entire wiki and reports pages that have no outgoing references.
        Good for identifying pages that need source attribution.
        """
        wiki = Wiki(wiki_path)
        graph = CitationGraph()

        all_pages = wiki.walk_wiki()
        for page in all_pages:
            rel = page["path"].replace(".md", "")
            try:
                content = wiki.read_section(rel)
                for citation in extractor.extract_citations(content, rel):
                    graph.add_citation(citation)
            except Exception:
                continue

        missing = graph.find_missing_citations()
        if not missing:
            return json.dumps(
            {"message": "No pages with missing citations.", "missing": []}, indent=2,
        )
        return json.dumps({"missing": missing, "count": len(missing)}, indent=2)

    @mcp.tool()
    def get_citation_stats() -> str:
        """Get overall citation health statistics. Returns JSON.

        Aggregates totals across the entire wiki: total citations, valid vs invalid,
        missing sources, and a health indicator (good / needs_attention).
        """
        stats = validator.get_citation_stats()
        return json.dumps(stats, indent=2)
