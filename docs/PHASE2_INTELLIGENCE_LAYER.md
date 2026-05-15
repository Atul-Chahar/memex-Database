# Phase 2 — Intelligence Layer Implementation Plan

## Overview

Phase 2 adds intelligence to the Memex system through semantic search, citation tracking, knowledge graph extraction, background automation, and audit trails. This transforms the wiki from a static document store into an intelligent knowledge system.

## Status

- ✅ Phase 0 — Core Wiki Engine (COMPLETE)
- ✅ Phase 1 — Tools, MCP, Capture (COMPLETE)
- ⏳ Phase 2 — Intelligence Layer (IN PROGRESS)

## Phase 2 Components

### 2.1 Semantic Search (Priority: HIGH)

**Goal**: Enable intelligent search that understands meaning, not just keywords.

**Features**:
- Embeddings-based search using sentence-transformers
- Vector database using SQLite + sqlite-vss
- Semantic similarity scoring
- Hybrid search (keyword + semantic)
- Search result ranking and filtering

**Implementation**:

#### 2.1.1 Embeddings Generation
```python
# mcp-server/src/embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np

class EmbeddingsGenerator:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def generate_embeddings(self, text: str) -> np.ndarray:
        """Generate embeddings for a single text."""
        return self.model.encode(text)

    def generate_batch_embeddings(self, texts: list[str]) -> np.ndarray:
        """Generate embeddings for multiple texts."""
        return self.model.encode(texts)
```

#### 2.1.2 Vector Database
```python
# mcp-server/src/vector_db.py
import sqlite3
import sqlite_vss
from pathlib import Path

class VectorDatabase:
    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.enable_load_extension(True)
        sqlite_vss.load(self.conn)
        self._init_tables()

    def _init_tables(self):
        """Initialize vector database tables."""
        self.conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS wiki_embeddings
            USING vss0(
                embedding(384),
                page_id TEXT,
                section TEXT,
                content_preview TEXT
            )
        """)

    def insert_embedding(self, page_id: str, section: str, embedding: np.ndarray, content_preview: str):
        """Insert a single embedding."""
        self.conn.execute(
            "INSERT INTO wiki_embeddings VALUES (?, ?, ?, ?)",
            (embedding.tolist(), page_id, section, content_preview)
        )
        self.conn.commit()

    def search_similar(self, query_embedding: np.ndarray, limit: int = 10) -> list[dict]:
        """Search for similar content."""
        cursor = self.conn.execute(
            f"""
            SELECT page_id, section, content_preview, distance
            FROM wiki_embeddings
            WHERE vss_search(embedding, vss_search_params(?))
            ORDER BY distance
            LIMIT {limit}
            """,
            (query_embedding.tolist(),)
        )
        return [
            {
                "page_id": row[0],
                "section": row[1],
                "content_preview": row[2],
                "distance": row[3]
            }
            for row in cursor.fetchall()
        ]
```

#### 2.1.3 Semantic Search Integration
```python
# mcp-server/src/semantic_search.py
from .embeddings import EmbeddingsGenerator
from .vector_db import VectorDatabase
from .wiki import Wiki

class SemanticSearch:
    def __init__(self, wiki_path: str, db_path: str):
        self.wiki = Wiki(wiki_path)
        self.embeddings = EmbeddingsGenerator()
        self.vector_db = VectorDatabase(db_path)

    def index_wiki(self):
        """Index all wiki pages for semantic search."""
        entries = self.wiki.walk_wiki()
        for entry in entries:
            content = self.wiki.read_section(entry["path"])
            embedding = self.embeddings.generate_embeddings(content)
            self.vector_db.insert_embedding(
                page_id=entry["path"],
                section="full",
                embedding=embedding,
                content_preview=content[:200]
            )

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Search wiki semantically."""
        query_embedding = self.embeddings.generate_embeddings(query)
        results = self.vector_db.search_similar(query_embedding, limit)
        return results
```

#### 2.1.4 MCP Tool Integration
```python
# mcp-server/src/tools/semantic_tools.py
from mcp import Tool
from ..semantic_search import SemanticSearch

semantic_search = SemanticSearch(
    wiki_path="/home/omarchy/Projects/LLM_database_DAM/wiki",
    db_path="/home/omarchy/Projects/LLM_database_DAM/wiki/.obsidian/vectors.db"
)

@mcp.tool()
def semantic_search_tool(query: str, limit: int = 10) -> str:
    """Search wiki using semantic similarity.

    Args:
        query: Search query
        limit: Maximum number of results

    Returns:
        JSON string with search results
    """
    results = semantic_search.search(query, limit)
    return json.dumps(results, indent=2)

@mcp.tool()
def reindex_wiki() -> str:
    """Rebuild semantic search index."""
    semantic_search.index_wiki()
    return "Wiki reindexed successfully"
```

**Dependencies**:
```toml
# mcp-server/pyproject.toml
[tool.poetry.dependencies]
sentence-transformers = "^2.2.0"
sqlite-vss = "^0.1.0"
numpy = "^1.24.0"
```

**Testing**:
```bash
# Test embeddings generation
cd mcp-server
python -c "from src.embeddings import EmbeddingsGenerator; e = EmbeddingsGenerator(); print(e.generate_embeddings('test').shape)"

# Test vector database
python -c "from src.vector_db import VectorDatabase; vdb = VectorDatabase('test.db'); print('Vector DB OK')"

# Test semantic search
python -c "from src.semantic_search import SemanticSearch; ss = SemanticSearch('/home/omarchy/Projects/LLM_database_DAM/wiki', 'test.db'); print('Semantic search OK')"
```

---

### 2.2 Citation System (Priority: HIGH)

**Goal**: Track source-to-claim relationships and validate citations.

**Features**:
- Automatic citation extraction from wiki pages
- Citation validation against sources
- Citation graph visualization
- Citation quality scoring
- Missing citation detection

**Implementation**:

#### 2.2.1 Citation Extraction
```python
# mcp-server/src/citations.py
import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class Citation:
    claim: str
    source_id: str
    source_type: str
    confidence: float
    page_id: str
    line_number: int

class CitationExtractor:
    def __init__(self):
        # Patterns for detecting citations
        self.citation_patterns = [
            r'\[\[([^\]]+)\]\]',  # Wikilinks
            r'\[([^\]]+)\]\([^)]+\)',  # Markdown links
            r'source:\s*([^\n]+)',  # Explicit source
            r'from:\s*([^\n]+)',  # From references
        ]

    def extract_citations(self, content: str, page_id: str) -> list[Citation]:
        """Extract citations from wiki page content."""
        citations = []
        lines = content.split('\n')

        for line_num, line in enumerate(lines, 1):
            for pattern in self.citation_patterns:
                matches = re.finditer(pattern, line)
                for match in matches:
                    source_id = match.group(1)
                    citations.append(Citation(
                        claim=line.strip(),
                        source_id=source_id,
                        source_type=self._detect_source_type(source_id),
                        confidence=self._calculate_confidence(line),
                        page_id=page_id,
                        line_number=line_num
                    ))

        return citations

    def _detect_source_type(self, source_id: str) -> str:
        """Detect the type of source (paper, book, web, etc.)."""
        if source_id.startswith("paper-"):
            return "paper"
        elif source_id.startswith("book-"):
            return "book"
        elif source_id.startswith("http"):
            return "web"
        else:
            return "wiki"

    def _calculate_confidence(self, claim: str) -> float:
        """Calculate citation confidence based on claim structure."""
        # Higher confidence for claims with explicit citations
        if "source:" in claim.lower() or "from:" in claim.lower():
            return 0.9
        elif "[[" in claim or "](" in claim:
            return 0.7
        else:
            return 0.5
```

#### 2.2.2 Citation Validation
```python
# mcp-server/src/citation_validator.py
from .citations import Citation
from .wiki import Wiki

class CitationValidator:
    def __init__(self, wiki_path: str):
        self.wiki = Wiki(wiki_path)

    def validate_citation(self, citation: Citation) -> dict:
        """Validate a single citation."""
        result = {
            "valid": False,
            "source_exists": False,
            "source_reachable": False,
            "confidence": citation.confidence,
            "issues": []
        }

        # Check if source exists
        try:
            source_content = self.wiki.read_section(citation.source_id)
            result["source_exists"] = True
            result["source_reachable"] = True
            result["valid"] = True
        except FileNotFoundError:
            result["issues"].append(f"Source not found: {citation.source_id}")

        return result

    def validate_all_citations(self, citations: list[Citation]) -> list[dict]:
        """Validate all citations."""
        results = []
        for citation in citations:
            result = self.validate_citation(citation)
            results.append({
                "citation": citation,
                "validation": result
            })
        return results
```

#### 2.2.3 Citation Graph
```python
# mcp-server/src/citation_graph.py
import networkx as nx
from .citations import Citation

class CitationGraph:
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_citation(self, citation: Citation):
        """Add a citation to the graph."""
        self.graph.add_node(citation.page_id, type="page")
        self.graph.add_node(citation.source_id, type=citation.source_type)
        self.graph.add_edge(
            citation.page_id,
            citation.source_id,
            claim=citation.claim,
            confidence=citation.confidence
        )

    def get_citation_network(self, page_id: str) -> dict:
        """Get the citation network for a page."""
        if page_id not in self.graph:
            return {"nodes": [], "edges": []}

        # Get all nodes connected to this page
        neighbors = list(nx.single_source_shortest_path_length(
            self.graph, page_id, cutoff=2
        ).keys())

        nodes = []
        edges = []

        for node in neighbors:
            nodes.append({
                "id": node,
                "type": self.graph.nodes[node].get("type", "unknown")
            })

        for edge in self.graph.edges(data=True):
            if edge[0] in neighbors and edge[1] in neighbors:
                edges.append({
                    "source": edge[0],
                    "target": edge[1],
                    "claim": edge[2].get("claim", ""),
                    "confidence": edge[2].get("confidence", 0.0)
                })

        return {"nodes": nodes, "edges": edges}

    def get_missing_citations(self) -> list[dict]:
        """Find pages with missing citations."""
        missing = []
        for node in self.graph.nodes():
            if self.graph.nodes[node].get("type") == "page":
                out_degree = self.graph.out_degree(node)
                if out_degree == 0:
                    missing.append({
                        "page_id": node,
                        "issue": "No citations found"
                    })
        return missing
```

#### 2.2.4 MCP Tool Integration
```python
# mcp-server/src/tools/citation_tools.py
from mcp import Tool
from ..citations import CitationExtractor
from ..citation_validator import CitationValidator
from ..citation_graph import CitationGraph

citation_extractor = CitationExtractor()
citation_validator = CitationValidator("/home/omarchy/Projects/LLM_database_DAM/wiki")
citation_graph = CitationGraph()

@mcp.tool()
def extract_citations(page_id: str) -> str:
    """Extract citations from a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with extracted citations
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    content = wiki.read_section(page_id)
    citations = citation_extractor.extract_citations(content, page_id)
    return json.dumps([c.__dict__ for c in citations], indent=2)

@mcp.tool()
def validate_citations(page_id: str) -> str:
    """Validate citations for a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with validation results
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    content = wiki.read_section(page_id)
    citations = citation_extractor.extract_citations(content, page_id)
    results = citation_validator.validate_all_citations(citations)
    return json.dumps(results, indent=2)

@mcp.tool()
def get_citation_graph(page_id: str) -> str:
    """Get citation graph for a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with citation network
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    content = wiki.read_section(page_id)
    citations = citation_extractor.extract_citations(content, page_id)

    for citation in citations:
        citation_graph.add_citation(citation)

    network = citation_graph.get_citation_network(page_id)
    return json.dumps(network, indent=2)

@mcp.tool()
def find_missing_citations() -> str:
    """Find all pages with missing citations.

    Returns:
        JSON string with pages missing citations
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    entries = wiki.walk_wiki()

    for entry in entries:
        content = wiki.read_section(entry["path"])
        citations = citation_extractor.extract_citations(content, entry["path"])
        for citation in citations:
            citation_graph.add_citation(citation)

    missing = citation_graph.get_missing_citations()
    return json.dumps(missing, indent=2)
```

**Dependencies**:
```toml
[tool.poetry.dependencies]
networkx = "^3.0"
```

**Testing**:
```bash
# Test citation extraction
cd mcp-server
python -c "from src.citations import CitationExtractor; ce = CitationExtractor(); print('Citation extractor OK')"

# Test citation validation
python -c "from src.citation_validator import CitationValidator; cv = CitationValidator('/home/omarchy/Projects/LLM_database_DAM/wiki'); print('Citation validator OK')"

# Test citation graph
python -c "from src.citation_graph import CitationGraph; cg = CitationGraph(); print('Citation graph OK')"
```

---

### 2.3 Knowledge Graph (Priority: MEDIUM)

**Goal**: Extract entities and relationships from wiki pages to build a knowledge graph.

**Features**:
- Named entity recognition (NER)
- Relationship extraction
- Entity type classification
- Knowledge graph visualization
- Graph query API

**Implementation**:

#### 2.3.1 Entity Extraction
```python
# mcp-server/src/entities.py
import re
from dataclasses import dataclass
from typing import List, Optional
from collections import defaultdict

@dataclass
class Entity:
    id: str
    name: str
    type: str
    page_id: str
    mentions: int

@dataclass
class Relationship:
    source: str
    target: str
    type: str
    page_id: str
    confidence: float

class EntityExtractor:
    def __init__(self):
        # Entity type patterns
        self.entity_patterns = {
            "person": [
                r'\b([A-Z][a-z]+ [A-Z][a-z]+)\b',  # Full names
                r'\b([A-Z][a-z]+)\b',  # Capitalized words
            ],
            "organization": [
                r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)\b',  # All caps or title case
            ],
            "date": [
                r'\b(\d{4}-\d{2}-\d{2})\b',  # ISO dates
                r'\b(\d{1,2}/\d{1,2}/\d{4})\b',  # US dates
            ],
            "location": [
                r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # Place names
            ],
            "concept": [
                r'\b([a-z]+(?:\s+[a-z]+)*)\b',  # Lowercase concepts
            ],
        }

    def extract_entities(self, content: str, page_id: str) -> List[Entity]:
        """Extract entities from wiki page content."""
        entities = []
        entity_counts = defaultdict(int)

        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, content)
                for match in matches:
                    entity_name = match.group(1)
                    entity_id = f"{entity_type}-{entity_name.lower().replace(' ', '-')}"

                    entity_counts[entity_id] += 1

        # Create entity objects
        for entity_id, count in entity_counts.items():
            entity_type, entity_name = entity_id.split('-', 1)
            entities.append(Entity(
                id=entity_id,
                name=entity_name.replace('-', ' '),
                type=entity_type,
                page_id=page_id,
                mentions=count
            ))

        return entities
```

#### 2.3.2 Relationship Extraction
```python
# mcp-server/src/relationships.py
import re
from dataclasses import dataclass
from typing import List

@dataclass
class Relationship:
    source: str
    target: str
    type: str
    page_id: str
    confidence: float

class RelationshipExtractor:
    def __init__(self):
        # Relationship patterns
        self.relationship_patterns = [
            (r'(\w+)\s+(is|was|are|were)\s+(\w+)', "is_a"),
            (r'(\w+)\s+(has|have|had)\s+(\w+)', "has"),
            (r'(\w+)\s+(works for|worked for)\s+(\w+)', "works_for"),
            (r'(\w+)\s+(located in|located at)\s+(\w+)', "located_in"),
            (r'(\w+)\s+(part of|belongs to)\s+(\w+)', "part_of"),
            (r'(\w+)\s+(created|invented|developed)\s+(\w+)', "created"),
            (r'(\w+)\s+(uses|used|utilizes)\s+(\w+)', "uses"),
        ]

    def extract_relationships(self, content: str, page_id: str) -> List[Relationship]:
        """Extract relationships from wiki page content."""
        relationships = []

        for pattern, rel_type in self.relationship_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                source = match.group(1).lower()
                target = match.group(3).lower()

                if source != target:  # Avoid self-relationships
                    relationships.append(Relationship(
                        source=source,
                        target=target,
                        type=rel_type,
                        page_id=page_id,
                        confidence=0.7  # Default confidence
                    ))

        return relationships
```

#### 2.3.3 Knowledge Graph
```python
# mcp-server/src/knowledge_graph.py
import networkx as nx
from .entities import Entity, EntityExtractor
from .relationships import Relationship, RelationshipExtractor

class KnowledgeGraph:
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self.entity_extractor = EntityExtractor()
        self.relationship_extractor = RelationshipExtractor()

    def add_page(self, content: str, page_id: str):
        """Add a wiki page to the knowledge graph."""
        # Extract entities
        entities = self.entity_extractor.extract_entities(content, page_id)

        # Add entities to graph
        for entity in entities:
            self.graph.add_node(
                entity.id,
                name=entity.name,
                type=entity.type,
                page_id=entity.page_id,
                mentions=entity.mentions
            )

        # Extract relationships
        relationships = self.relationship_extractor.extract_relationships(content, page_id)

        # Add relationships to graph
        for rel in relationships:
            # Create entity IDs if they don't exist
            source_id = f"concept-{rel.source}"
            target_id = f"concept-{rel.target}"

            if source_id not in self.graph:
                self.graph.add_node(source_id, name=rel.source, type="concept", page_id=page_id, mentions=1)

            if target_id not in self.graph:
                self.graph.add_node(target_id, name=rel.target, type="concept", page_id=page_id, mentions=1)

            self.graph.add_edge(
                source_id,
                target_id,
                type=rel.type,
                page_id=rel.page_id,
                confidence=rel.confidence
            )

    def query_entity(self, entity_id: str) -> dict:
        """Query information about an entity."""
        if entity_id not in self.graph:
            return {"error": "Entity not found"}

        node_data = self.graph.nodes[entity_id]

        # Get connected entities
        neighbors = list(self.graph.neighbors(entity_id))
        connections = []

        for neighbor in neighbors:
            edge_data = self.graph.get_edge_data(entity_id, neighbor)
            for edge in edge_data.values():
                connections.append({
                    "target": neighbor,
                    "type": edge.get("type", "unknown"),
                    "confidence": edge.get("confidence", 0.0)
                })

        return {
            "entity": node_data,
            "connections": connections
        }

    def find_path(self, source: str, target: str) -> list:
        """Find shortest path between two entities."""
        try:
            path = nx.shortest_path(self.graph, source, target)
            return path
        except nx.NetworkXNoPath:
            return []

    def get_entity_types(self) -> dict:
        """Get all entity types and their counts."""
        type_counts = defaultdict(int)
        for node in self.graph.nodes():
            node_type = self.graph.nodes[node].get("type", "unknown")
            type_counts[node_type] += 1
        return dict(type_counts)
```

#### 2.3.4 MCP Tool Integration
```python
# mcp-server/src/tools/knowledge_graph_tools.py
from mcp import Tool
from ..knowledge_graph import KnowledgeGraph
from ..wiki import Wiki

knowledge_graph = KnowledgeGraph()

@mcp.tool()
def extract_entities(page_id: str) -> str:
    """Extract entities from a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with extracted entities
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    content = wiki.read_section(page_id)
    entities = knowledge_graph.entity_extractor.extract_entities(content, page_id)
    return json.dumps([e.__dict__ for e in entities], indent=2)

@mcp.tool()
def extract_relationships(page_id: str) -> str:
    """Extract relationships from a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with extracted relationships
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    content = wiki.read_section(page_id)
    relationships = knowledge_graph.relationship_extractor.extract_relationships(content, page_id)
    return json.dumps([r.__dict__ for r in relationships], indent=2)

@mcp.tool()
def query_entity(entity_id: str) -> str:
    """Query information about an entity.

    Args:
        entity_id: ID of the entity

    Returns:
        JSON string with entity information
    """
    result = knowledge_graph.query_entity(entity_id)
    return json.dumps(result, indent=2)

@mcp.tool()
def find_entity_path(source: str, target: str) -> str:
    """Find shortest path between two entities.

    Args:
        source: Source entity ID
        target: Target entity ID

    Returns:
        JSON string with path
    """
    path = knowledge_graph.find_path(source, target)
    return json.dumps({"path": path}, indent=2)

@mcp.tool()
def get_entity_types() -> str:
    """Get all entity types and their counts.

    Returns:
        JSON string with entity type counts
    """
    type_counts = knowledge_graph.get_entity_types()
    return json.dumps(type_counts, indent=2)

@mcp.tool()
def build_knowledge_graph() -> str:
    """Build knowledge graph from all wiki pages.

    Returns:
        Status message
    """
    wiki = Wiki("/home/omarchy/Projects/LLM_database_DAM/wiki")
    entries = wiki.walk_wiki()

    for entry in entries:
        content = wiki.read_section(entry["path"])
        knowledge_graph.add_page(content, entry["path"])

    return f"Knowledge graph built with {knowledge_graph.graph.number_of_nodes()} nodes and {knowledge_graph.graph.number_of_edges()} edges"
```

**Dependencies**:
```toml
[tool.poetry.dependencies]
networkx = "^3.0"
```

**Testing**:
```bash
# Test entity extraction
cd mcp-server
python -c "from src.entities import EntityExtractor; ee = EntityExtractor(); print('Entity extractor OK')"

# Test relationship extraction
python -c "from src.relationships import RelationshipExtractor; re = RelationshipExtractor(); print('Relationship extractor OK')"

# Test knowledge graph
python -c "from src.knowledge_graph import KnowledgeGraph; kg = KnowledgeGraph(); print('Knowledge graph OK')"
```

---

### 2.4 Background Daemon (Priority: MEDIUM)

**Goal**: Run background tasks for automation and maintenance.

**Features**:
- Periodic wiki indexing
- Health checks
- Notification system
- Task scheduling
- Log monitoring

**Implementation**:

#### 2.4.1 Task Scheduler
```python
# mcp-server/src/scheduler.py
import schedule
import time
from threading import Thread
from typing import Callable

class TaskScheduler:
    def __init__(self):
        self.running = False
        self.thread = None

    def schedule_task(self, interval: str, task: Callable):
        """Schedule a task to run at intervals.

        Args:
            interval: Interval string (e.g., "5.minutes", "1.hour")
            task: Function to run
        """
        if interval.endswith(".minutes"):
            minutes = int(interval.split(".")[0])
            schedule.every(minutes).minutes.do(task)
        elif interval.endswith(".hours"):
            hours = int(interval.split(".")[0])
            schedule.every(hours).hours.do(task)
        elif interval.endswith(".days"):
            days = int(interval.split(".")[0])
            schedule.every(days).days.do(task)

    def start(self):
        """Start the scheduler in a background thread."""
        if not self.running:
            self.running = True
            self.thread = Thread(target=self._run_loop, daemon=True)
            self.thread.start()

    def _run_loop(self):
        """Run the scheduler loop."""
        while self.running:
            schedule.run_pending()
            time.sleep(60)

    def stop(self):
        """Stop the scheduler."""
        self.running = False
        if self.thread:
            self.thread.join()
```

#### 2.4.2 Background Tasks
```python
# mcp-server/src/background_tasks.py
from .wiki import Wiki
from .semantic_search import SemanticSearch
from .knowledge_graph import KnowledgeGraph
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackgroundTasks:
    def __init__(self, wiki_path: str):
        self.wiki = Wiki(wiki_path)
        self.semantic_search = SemanticSearch(wiki_path, "wiki/.obsidian/vectors.db")
        self.knowledge_graph = KnowledgeGraph()

    def index_wiki(self):
        """Index wiki for semantic search."""
        logger.info("Starting wiki indexing...")
        try:
            self.semantic_search.index_wiki()
            logger.info("Wiki indexing completed")
        except Exception as e:
            logger.error(f"Wiki indexing failed: {e}")

    def build_knowledge_graph(self):
        """Build knowledge graph from wiki."""
        logger.info("Building knowledge graph...")
        try:
            entries = self.wiki.walk_wiki()
            for entry in entries:
                content = self.wiki.read_section(entry["path"])
                self.knowledge_graph.add_page(content, entry["path"])
            logger.info(f"Knowledge graph built with {self.knowledge_graph.graph.number_of_nodes()} nodes")
        except Exception as e:
            logger.error(f"Knowledge graph build failed: {e}")

    def health_check(self):
        """Run health checks on the wiki."""
        logger.info("Running health checks...")
        try:
            entries = self.wiki.walk_wiki()
            logger.info(f"Health check: {len(entries)} pages in wiki")

            # Check for orphan pages
            orphans = [e for e in entries if not e.get("tags")]
            if orphans:
                logger.warning(f"Found {len(orphans)} pages without tags")

            # Check for broken links
            # (Implementation depends on link checking logic)

            logger.info("Health check completed")
        except Exception as e:
            logger.error(f"Health check failed: {e}")

    def cleanup_old_logs(self):
        """Clean up old log entries."""
        logger.info("Cleaning up old logs...")
        try:
            # Keep only last 30 days of logs
            # (Implementation depends on log structure)
            logger.info("Log cleanup completed")
        except Exception as e:
            logger.error(f"Log cleanup failed: {e}")
```

#### 2.4.3 Notification System
```python
# mcp-server/src/notifications.py
from dataclasses import dataclass
from typing import List
from datetime import datetime

@dataclass
class Notification:
    id: str
    title: str
    message: str
    timestamp: datetime
    severity: str  # info, warning, error
    read: bool = False

class NotificationSystem:
    def __init__(self):
        self.notifications: List[Notification] = []

    def add_notification(self, title: str, message: str, severity: str = "info"):
        """Add a notification."""
        notification = Notification(
            id=f"notif-{datetime.now().timestamp()}",
            title=title,
            message=message,
            timestamp=datetime.now(),
            severity=severity
        )
        self.notifications.append(notification)

    def get_notifications(self, unread_only: bool = False) -> List[Notification]:
        """Get notifications."""
        if unread_only:
            return [n for n in self.notifications if not n.read]
        return self.notifications

    def mark_as_read(self, notification_id: str):
        """Mark a notification as read."""
        for notification in self.notifications:
            if notification.id == notification_id:
                notification.read = True
                break

    def clear_old_notifications(self, days: int = 7):
        """Clear notifications older than specified days."""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)
        self.notifications = [
            n for n in self.notifications
            if n.timestamp > cutoff
        ]
```

#### 2.4.4 Daemon Service
```python
# mcp-server/src/daemon.py
from .scheduler import TaskScheduler
from .background_tasks import BackgroundTasks
from .notifications import NotificationSystem
import signal
import sys

class MemexDaemon:
    def __init__(self, wiki_path: str):
        self.scheduler = TaskScheduler()
        self.tasks = BackgroundTasks(wiki_path)
        self.notifications = NotificationSystem()
        self.wiki_path = wiki_path

    def setup_tasks(self):
        """Setup scheduled tasks."""
        # Index wiki every hour
        self.scheduler.schedule_task("1.hours", self.tasks.index_wiki)

        # Build knowledge graph every 6 hours
        self.scheduler.schedule_task("6.hours", self.tasks.build_knowledge_graph)

        # Health check every 30 minutes
        self.scheduler.schedule_task("30.minutes", self.tasks.health_check)

        # Cleanup old logs daily
        self.scheduler.schedule_task("1.days", self.tasks.cleanup_old_logs)

    def start(self):
        """Start the daemon."""
        print("Starting Memex daemon...")
        self.setup_tasks()
        self.scheduler.start()

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._handle_shutdown)
        signal.signal(signal.SIGTERM, self._handle_shutdown)

        print("Memex daemon started. Press Ctrl+C to stop.")
        self._run_forever()

    def _run_forever(self):
        """Run forever until shutdown."""
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self._handle_shutdown()

    def _handle_shutdown(self, signum=None, frame=None):
        """Handle shutdown signal."""
        print("\nShutting down Memex daemon...")
        self.scheduler.stop()
        sys.exit(0)

if __name__ == "__main__":
    daemon = MemexDaemon("/home/omarchy/Projects/LLM_database_DAM/wiki")
    daemon.start()
```

**Dependencies**:
```toml
[tool.poetry.dependencies]
schedule = "^1.2.0"
```

**Testing**:
```bash
# Test scheduler
cd mcp-server
python -c "from src.scheduler import TaskScheduler; ts = TaskScheduler(); print('Scheduler OK')"

# Test background tasks
python -c "from src.background_tasks import BackgroundTasks; bt = BackgroundTasks('/home/omarchy/Projects/LLM_database_DAM/wiki'); print('Background tasks OK')"

# Test notifications
python -c "from src.notifications import NotificationSystem; ns = NotificationSystem(); print('Notification system OK')"

# Test daemon
python -c "from src.daemon import MemexDaemon; print('Daemon OK')"
```

---

### 2.5 Audit Trail (Priority: LOW)

**Goal**: Track all wiki modifications for accountability and rollback.

**Features**:
- Change tracking
- Version history
- Rollback functionality
- Audit log export
- Change visualization

**Implementation**:

#### 2.5.1 Change Tracker
```python
# mcp-server/src/change_tracker.py
import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import json

@dataclass
class Change:
    id: str
    page_id: str
    timestamp: datetime
    action: str  # created, updated, deleted
    old_content: Optional[str]
    new_content: Optional[str]
    checksum: str
    author: str

class ChangeTracker:
    def __init__(self, audit_log_path: str):
        self.audit_log_path = audit_log_path
        self.changes: list[Change] = []
        self._load_changes()

    def _load_changes(self):
        """Load changes from audit log."""
        try:
            with open(self.audit_log_path, 'r') as f:
                data = json.load(f)
                self.changes = [
                    Change(
                        id=c["id"],
                        page_id=c["page_id"],
                        timestamp=datetime.fromisoformat(c["timestamp"]),
                        action=c["action"],
                        old_content=c.get("old_content"),
                        new_content=c.get("new_content"),
                        checksum=c["checksum"],
                        author=c["author"]
                    )
                    for c in data
                ]
        except FileNotFoundError:
            self.changes = []

    def _save_changes(self):
        """Save changes to audit log."""
        data = [
            {
                "id": c.id,
                "page_id": c.page_id,
                "timestamp": c.timestamp.isoformat(),
                "action": c.action,
                "old_content": c.old_content,
                "new_content": c.new_content,
                "checksum": c.checksum,
                "author": c.author
            }
            for c in self.changes
        ]
        with open(self.audit_log_path, 'w') as f:
            json.dump(data, f, indent=2)

    def _calculate_checksum(self, content: str) -> str:
        """Calculate checksum for content."""
        return hashlib.sha256(content.encode()).hexdigest()

    def track_change(self, page_id: str, action: str, old_content: Optional[str], new_content: Optional[str], author: str = "system"):
        """Track a change to a wiki page."""
        change = Change(
            id=f"change-{datetime.now().timestamp()}",
            page_id=page_id,
            timestamp=datetime.now(),
            action=action,
            old_content=old_content,
            new_content=new_content,
            checksum=self._calculate_checksum(new_content or ""),
            author=author
        )
        self.changes.append(change)
        self._save_changes()

    def get_page_history(self, page_id: str) -> list[Change]:
        """Get change history for a page."""
        return [c for c in self.changes if c.page_id == page_id]

    def get_recent_changes(self, limit: int = 50) -> list[Change]:
        """Get recent changes."""
        return sorted(self.changes, key=lambda c: c.timestamp, reverse=True)[:limit]

    def rollback(self, page_id: str, change_id: str) -> Optional[str]:
        """Rollback a page to a specific change."""
        # Find the change
        change = next((c for c in self.changes if c.id == change_id), None)
        if not change:
            return None

        if change.action == "deleted":
            return None  # Can't rollback deletions

        return change.old_content
```

#### 2.5.2 Audit Log Export
```python
# mcp-server/src/audit_export.py
import csv
from datetime import datetime
from .change_tracker import Change

class AuditExporter:
    def __init__(self, change_tracker: ChangeTracker):
        self.change_tracker = change_tracker

    def export_to_csv(self, output_path: str, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None):
        """Export audit log to CSV."""
        changes = self.change_tracker.changes

        # Filter by date range
        if start_date:
            changes = [c for c in changes if c.timestamp >= start_date]
        if end_date:
            changes = [c for c in changes if c.timestamp <= end_date]

        with open(output_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Page ID', 'Timestamp', 'Action', 'Checksum', 'Author'])

            for change in changes:
                writer.writerow([
                    change.id,
                    change.page_id,
                    change.timestamp.isoformat(),
                    change.action,
                    change.checksum,
                    change.author
                ])

    def export_to_json(self, output_path: str, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None):
        """Export audit log to JSON."""
        changes = self.change_tracker.changes

        # Filter by date range
        if start_date:
            changes = [c for c in changes if c.timestamp >= start_date]
        if end_date:
            changes = [c for c in changes if c.timestamp <= end_date]

        data = [
            {
                'id': c.id,
                'page_id': c.page_id,
                'timestamp': c.timestamp.isoformat(),
                'action': c.action,
                'checksum': c.checksum,
                'author': c.author
            }
            for c in changes
        ]

        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
```

#### 2.5.3 MCP Tool Integration
```python
# mcp-server/src/tools/audit_tools.py
from mcp import Tool
from ..change_tracker import ChangeTracker
from ..audit_export import AuditExporter
from ..wiki import Wiki

change_tracker = ChangeTracker("/home/omarchy/Projects/LLM_database_DAM/wiki/.obsidian/audit-log.json")
audit_exporter = AuditExporter(change_tracker)

@mcp.tool()
def get_page_history(page_id: str) -> str:
    """Get change history for a wiki page.

    Args:
        page_id: ID of the wiki page

    Returns:
        JSON string with change history
    """
    history = change_tracker.get_page_history(page_id)
    return json.dumps([c.__dict__ for c in history], indent=2)

@mcp.tool()
def get_recent_changes(limit: int = 50) -> str:
    """Get recent changes.

    Args:
        limit: Maximum number of changes

    Returns:
        JSON string with recent changes
    """
    changes = change_tracker.get_recent_changes(limit)
    return json.dumps([c.__dict__ for c in changes], indent=2)

@mcp.tool()
def export_audit_log(format: str = "json", output_path: Optional[str] = None) -> str:
    """Export audit log.

    Args:
        format: Export format (json or csv)
        output_path: Output file path (optional)

    Returns:
        Status message
    """
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output_path = f"/home/omarchy/Projects/LLM_database_DAM/wiki/.obsidian/audit-log-{timestamp}.{format}"

    if format == "csv":
        audit_exporter.export_to_csv(output_path)
    else:
        audit_exporter.export_to_json(output_path)

    return f"Audit log exported to {output_path}"
```

**Testing**:
```bash
# Test change tracker
cd mcp-server
python -c "from src.change_tracker import ChangeTracker; ct = ChangeTracker('test-audit.json'); print('Change tracker OK')"

# Test audit exporter
python -c "from src.audit_export import AuditExporter; print('Audit exporter OK')"
```

---

## Phase 2 Implementation Order

### Week 1: Semantic Search (Priority: HIGH)
1. Day 1-2: Implement embeddings generation
2. Day 3-4: Implement vector database
3. Day 5: Integrate semantic search with MCP
4. Day 6-7: Test and optimize

### Week 2: Citation System (Priority: HIGH)
1. Day 1-2: Implement citation extraction
2. Day 3-4: Implement citation validation
3. Day 5: Implement citation graph
4. Day 6-7: Integrate with MCP and test

### Week 3: Knowledge Graph (Priority: MEDIUM)
1. Day 1-2: Implement entity extraction
2. Day 3-4: Implement relationship extraction
3. Day 5: Implement knowledge graph
4. Day 6-7: Integrate with MCP and test

### Week 4: Background Daemon (Priority: MEDIUM)
1. Day 1-2: Implement task scheduler
2. Day 3-4: Implement background tasks
3. Day 5: Implement notification system
4. Day 6-7: Implement daemon service

### Week 5: Audit Trail (Priority: LOW)
1. Day 1-2: Implement change tracker
2. Day 3-4: Implement audit export
3. Day 5: Integrate with MCP
4. Day 6-7: Test and document

## Dependencies

```toml
# mcp-server/pyproject.toml
[tool.poetry.dependencies]
python = "^3.10"
fastmcp = "^3.0"
mcp = "^1.0"
frontmatter = "^1.0"
sentence-transformers = "^2.2.0"
sqlite-vss = "^0.1.0"
numpy = "^1.24.0"
networkx = "^3.0"
schedule = "^1.2.0"

[tool.poetry.dev-dependencies]
pytest = "^7.0"
ruff = "^0.1.0"
```

## Testing Strategy

### Unit Tests
- Test each component independently
- Mock external dependencies
- Verify edge cases

### Integration Tests
- Test MCP tool integration
- Verify end-to-end workflows
- Test with real wiki data

### Performance Tests
- Measure indexing speed
- Test search latency
- Monitor memory usage

## Success Criteria

### Semantic Search
- [ ] Can index entire wiki in < 5 minutes
- [ ] Search returns relevant results in < 1 second
- [ ] Hybrid search improves relevance by 30%

### Citation System
- [ ] Extracts 90% of citations correctly
- [ ] Validates 95% of citations accurately
- [ ] Graph visualization loads in < 2 seconds

### Knowledge Graph
- [ ] Extracts entities from 80% of pages
- [ ] Identifies relationships with 70% accuracy
- [ ] Graph queries complete in < 1 second

### Background Daemon
- [ ] Runs continuously without crashes
- [ ] Completes scheduled tasks on time
- [ ] Notifications delivered within 1 minute

### Audit Trail
- [ ] Tracks all page modifications
- [ ] Rollback restores content correctly
- [ ] Export completes in < 10 seconds

## Next Steps

1. **Review this plan** — Confirm priorities and implementation order
2. **Set up development environment** — Install new dependencies
3. **Start with Semantic Search** — Begin Week 1 implementation
4. **Test incrementally** — Verify each component before moving on
5. **Document progress** — Update this plan as we go

---

**Ready to proceed with Phase 2 implementation?**
