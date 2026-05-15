# ADR-0008: Phase 3 — Advanced Features (Graph Queries, LLM Hot-Swap, Quality Gates, Calendar)

## Status

**Accepted — COMPLETE**

Date: 2027-02-13 (session)
Verification: 174/174 tests pass, ruff 0 errors, 55 MCP tools

## Context

Phase 2 (Intelligence Layer) delivered semantic search, citation system, knowledge graph, background daemon, and audit trail. Phase 3 adds production-grade capabilities: advanced graph analytics, per-operation LLM model routing, pre-write quality validation, and calendar integration.

## Decision

Implement Phase 3 in four parallel workstreams:

### 3.1 — Graph Query Analytics (Priority: HIGH)
- **GraphAnalytics**: PageRank centrality, connected components, dead-end detection, co-occurrence clustering
- **TokenIndex**: In-memory inverted token index for O(1) AND/OR keyword search
- **MCP tools**: `get_entity_neighborhood`, `get_most_connected_entities`, `get_knowledge_clusters`, `get_dead_end_entities`, `keyword_search`
- **CLI**: `scripts/wiki-graph.sh` (pagerank, connected, dead-ends, neighbors, cluster, keyword, rank-order, referenced)

### 3.2 — Multi-Model Hot-Swap (Priority: HIGH)
- **LLMRouter**: Unified client for Anthropic, OpenAI, Ollama with per-operation model routing
- **Model registry**: Anthropic (haiku, sonnet, opus), OpenAI (gpt4o-mini, gpt4o), Ollama (llama3)
- **MCP tools**: `get_llm_status`, `switch_llm_model`, `list_available_models`, `call_llm`
- **Features**: Health checks, cost tracking, runtime hot-swap, config reload

### 3.3 — Quality Gates (Priority: HIGH)
- **QualityGate**: Pre-write validation (frontmatter, wikilinks, content quality, duplicate detection)
- **WikiHealth**: 0-100 aggregate health score (5 components × 20 pts each)
- **MCP tools**: `quality_check`, `get_health_score`, `check_frontmatter`
- **Components**: frontmatter completeness, link integrity, freshness, cross-reference density, activity level

### 3.4 — Calendar Integration (Priority: MEDIUM)
- **CalendarSync**: Two-way Google Calendar sync (pull events, push deadlines, unified schedule)
- **MCP tools**: `sync_calendar`, `push_deadline_to_calendar`, `get_calendar_events`, `get_unified_schedule`
- **Features**: Graceful degradation when google-api-python-client unavailable

## Rationale

### Graph Analytics First
- Already has KnowledgeGraph from Phase 2; analytics build on top
- Enables „most important concepts" visualization and orphan detection
- TokenIndex addresses the index.md bottleneck for large wikis

### LLM Hot-Swap Second
- Cost optimization: Haiku for lint, Sonnet for ingest, Opus for synthesis
- Enables local model fallback (Ollama) → stays private
- Runtime hot-swap without restart = production agility

### Quality Gates Third
- Prevents bad data from entering wiki (garbage-in-garbage-out)
- Catches broken links before they accumulate
- Duplicate detection prevents knowledge bloat

### Calendar Fourth
- Wiki is a personal knowledge system → time-sensitive tasks matter
- Two-way sync keeps calendar and wiki in sync
- Optional: degrades gracefully when not configured

## Consequences

### Positive
- 55 tools total across 11 modules (more than 10× Phase 0 tools)
- Production-grade LLM routing with cost awareness
- Pre-write validation prevents degradation of wiki quality
- Graph analytics surface hidden knowledge connections

### Negative
- Google Calendar API dependency (but optional, degrades gracefully)
- LLM API calls in test suite require careful mocking
- Graph analytics on large wikis may be CPU-intensive (mitigated by background tasks)

## Files Added

```
src/graph_analytics.py           # Graph analytics engine
src/token_index.py               # Inverted keyword index
src/tools/graph_tools.py         # Graph MCP tools
src/llm_router.py                # Multi-provider LLM router
src/llm_config.py                # Model registry
src/tools/llm_tools.py           # LLM management MCP tools
src/quality_gate.py              # Pre-write quality validation
src/health_score.py              # Wiki health scoring
src/tools/quality_tools.py       # Quality MCP tools
src/tools/calendar_sync.py       # Calendar sync engine
src/tools/calendar_tools.py      # Calendar MCP tools
scripts/wiki-graph.sh            # CLI graph tool
tests/test_graph.py              # 24 tests
tests/test_llm_router.py       # 12 tests
tests/test_quality.py            # 17 tests
tests/test_calendar.py           # 10 tests
tests/test_knowledge_graph.py    # 25 tests (Phase 2)
```

## Verification

- **ruff lint**: 0 errors across all source files
- **pytest**: 174/174 passed (111 Phase 0-2 + 36 Phase 3.1-3.2 + 17 Phase 3.3 + 10 Phase 3.4)
- **MCP tools registered**: 55 across 11 modules
- **Source lines**: ~5,300 total across src/ and tests/

## References

- [Phase 3 Implementation](../PHASE3_IMPLEMENTATION.md)
- [Complete Feature Matrix](../COMPLETE_FEATURE_MATRIX.md)
- [Build Plan](../BUILD_PLAN.md)
