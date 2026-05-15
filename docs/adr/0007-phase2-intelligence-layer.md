# ADR-0007: Phase 2 Intelligence Layer Architecture

## Status
Accepted

## Context
Phase 0 and Phase 1 have established the core wiki engine and basic tooling. Phase 2 aims to add intelligence capabilities to transform the wiki from a static document store into an intelligent knowledge system.

## Decision
Implement Phase 2 in five major components:

1. **Semantic Search** (Priority: HIGH)
   - Use sentence-transformers for embeddings
   - SQLite + sqlite-vss for vector database
   - Hybrid search (keyword + semantic)

2. **Citation System** (Priority: HIGH)
   - Automatic citation extraction
   - Citation validation against sources
   - Citation graph visualization

3. **Knowledge Graph** (Priority: MEDIUM)
   - Named entity recognition
   - Relationship extraction
   - Graph query API

4. **Background Daemon** (Priority: MEDIUM)
   - Periodic wiki indexing
   - Health checks
   - Notification system

5. **Audit Trail** (Priority: LOW)
   - Change tracking
   - Version history
   - Rollback functionality

## Rationale

### Semantic Search First
- Highest user value: enables finding content by meaning, not just keywords
- Foundation for other intelligence features
- Well-established technology (sentence-transformers, sqlite-vss)

### Citation System Second
- Critical for knowledge validation
- Builds trust in wiki content
- Enables fact-checking workflows

### Knowledge Graph Third
- Enables advanced queries and insights
- Useful for research and analysis
- Builds on semantic search and citations

### Background Daemon Fourth
- Enables automation and maintenance
- Reduces manual overhead
- Improves system reliability

### Audit Trail Last
- Important for accountability
- Lower priority for initial users
- Can be added incrementally

## Consequences

### Positive
- Transforms wiki into intelligent knowledge system
- Enables advanced use cases (research, analysis, fact-checking)
- Improves user productivity and knowledge discovery

### Negative
- Increases system complexity
- Requires additional dependencies
- May impact performance (mitigated by background indexing)

### Neutral
- Requires 5 weeks to implement fully
- Can be implemented incrementally
- Each component provides value independently

## Implementation Order

1. Week 1: Semantic Search
2. Week 2: Citation System
3. Week 3: Knowledge Graph
4. Week 4: Background Daemon
5. Week 5: Audit Trail

## Alternatives Considered

### Alternative 1: Implement all components simultaneously
- **Rejected**: Too complex, high risk of failure
- **Better**: Implement incrementally with testing

### Alternative 2: Start with Knowledge Graph
- **Rejected**: Requires semantic search as foundation
- **Better**: Build semantic search first

### Alternative 3: Use external vector database (Pinecone, Weaviate)
- **Rejected**: Adds external dependency and cost
- **Better**: Use SQLite + sqlite-vss for self-hosted solution

## References
- [Phase 2 Implementation Plan](../PHASE2_INTELLIGENCE_LAYER.md)
- [Complete Feature Matrix](../COMPLETE_FEATURE_MATRIX.md)
- [Build Plan](../BUILD_PLAN.md)
