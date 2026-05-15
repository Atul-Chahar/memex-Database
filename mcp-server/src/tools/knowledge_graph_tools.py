"""MCP tools for knowledge graph queries."""

import json

from ..entities import EntityExtractor
from ..knowledge_graph import KnowledgeGraph
from ..relationships import RelationshipExtractor
from ..wiki import Wiki

_knowledge_graph: KnowledgeGraph | None = None


def _get_kg(wiki_path: str) -> KnowledgeGraph:
    global _knowledge_graph
    if _knowledge_graph is None:
        _knowledge_graph = KnowledgeGraph()
    return _knowledge_graph


def _serialize(obj):
    if hasattr(obj, "__dataclass_fields__"):
        result = {}
        for field_name, field_value in obj.__dataclass_fields__.items():
            value = getattr(obj, field_name)
            if field_name == "contexts":
                continue
            if isinstance(value, set):
                value = sorted(value)
            result[field_name] = value
        return result
    raise TypeError(f"Object of type {type(obj).__name__} is not serializable")


def register_knowledge_graph_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def extract_entities(page_id: str) -> str:
        """Extract named entities from a wiki page.

        Uses regex patterns to identify people, organizations, dates,
        wikilinks, hashtags, URLs, locations, and concepts in the page.
        Entities are classified by type with mention counts.

        Args:
            page_id: Wiki page path relative to wiki root
                (e.g. 'projects/active/my-project')
        """
        wiki = Wiki(wiki_path)
        content = wiki.read_section(page_id)
        extractor = EntityExtractor()
        entities = extractor.extract(content, page_id)
        result = [json.dumps(_serialize(e)) for e in entities]
        return "\n".join(result) if result else f"No entities found in '{page_id}'."

    @mcp.tool()
    def extract_relationships(page_id: str) -> str:
        """Extract relationships between entities in a wiki page.

        Identifies semantic relationships like is_a, works_for, located_in,
        part_of, created, and uses between entities found on the page.
        Each relationship includes a confidence score and source sentence.

        Args:
            page_id: Wiki page path relative to wiki root
        """
        wiki = Wiki(wiki_path)
        content = wiki.read_section(page_id)
        entity_extractor = EntityExtractor()
        entities = entity_extractor.extract(content, page_id)
        entity_names = [e.name for e in entities]

        if not entity_names:
            return f"No entities found in '{page_id}' to extract relationships from."

        rel_extractor = RelationshipExtractor()
        relationships = rel_extractor.extract(content, page_id, entity_names)
        result = [json.dumps(_serialize(r)) for r in relationships]
        return "\n".join(result) if result else f"No relationships found in '{page_id}'."

    @mcp.tool()
    def query_entity(entity_name: str) -> str:
        """Get comprehensive information about a specific entity.

        Returns the entity's type, mention frequency, all pages it appears in,
        and its connections to other entities with relationship types and
        confidence scores.

        Args:
            entity_name: The exact or partial name of the entity to look up
        """
        kg = _get_kg(wiki_path)
        kg._ensure_built(Wiki(wiki_path))
        result = kg.query(entity_name)
        return json.dumps(result, indent=2)

    @mcp.tool()
    def build_knowledge_graph() -> str:
        """Build or rebuild the knowledge graph from all wiki pages.

        Walks every page in the wiki, extracts entities and relationships,
        and constructs the full knowledge graph in memory. Returns stats
        after completion.

        Use this after making significant changes to wiki content, or on
        first use to populate the graph.
        """
        wiki = Wiki(wiki_path)
        kg = _get_kg(wiki_path)
        kg._built = False
        stats = kg.build_from_wiki(wiki)
        return json.dumps(stats, indent=2)

    @mcp.tool()
    def get_kg_stats() -> str:
        """Get knowledge graph statistics.

        Returns total entities, breakdown by entity type (person, organization,
        concept, etc.), total relationships, and number of pages indexed.

        Use to understand the current size and composition of the graph.
        """
        kg = _get_kg(wiki_path)
        kg._ensure_built(Wiki(wiki_path))
        stats = kg.get_stats()
        return json.dumps(stats, indent=2)

    @mcp.tool()
    def find_entity_path(source: str, target: str) -> str:
        """Find the shortest connection path between two entities.

        Uses BFS to discover how two entities are connected through
        intermediate entities and relationships. Returns the path
        as a list of entity names.

        Args:
            source: Name of the starting entity
            target: Name of the target entity
        """
        kg = _get_kg(wiki_path)
        kg._ensure_built(Wiki(wiki_path))
        path = kg.find_path(source, target)
        if path:
            return json.dumps({"path": path}, indent=2)
        return json.dumps({"error": f"No path found between '{source}' and '{target}'"}, indent=2)

    @mcp.tool()
    def get_entity_network(entity_name: str, depth: int = 1) -> str:
        """Get the network of entities connected to a given entity.

        Expands outward from the entity up to the specified depth,
        returning all connected nodes and edges. Useful for exploring
        how an entity relates to the broader knowledge graph.

        Args:
            entity_name: Name of the central entity
            depth: How many hops to expand (default 1, max 3)
        """
        kg = _get_kg(wiki_path)
        kg._ensure_built(Wiki(wiki_path))
        depth = min(depth, 3)
        result = kg.get_entity_network(entity_name, depth)
        return json.dumps(result, indent=2)
