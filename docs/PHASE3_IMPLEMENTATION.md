# Phase 3 Implementation Notes

Phase 3 delivers four parallel workstreams of advanced intelligence features.

## 3.1 Graph Query Analytics Implementation

### Architecture
- **GraphAnalytics** wraps `KnowledgeGraph` (Phase 2) with analytics layer
- **TokenIndex** replaces `index.md` bottleneck with in-memory inverted index
- **O(1) per-term** lookup via `dict[str, set[str]]`
- **Mtime detection** for lazy rebuild when wiki changes

### Key Design Decisions
- PageRank via `networkx.algorithms.link_analysis.pagerank`
- Clusters via entity co-occurrence (simpler than graph clustering)
- TokenIndex uses simple `str.split()` + `re.sub()` — no stemming needed for wiki scale
- Dead-end detection: entities without edges after building full graph

### Edge Cases Handled
- Empty graph → returns empty list, no crash
- Entity not found → returns {"error": "..."} dict
- Wiki with no pages → TokenIndex.search returns []

## 3.2 Multi-Model Hot-Swap Implementation

### Architecture
- **LLMRouter** centralizes all LLM calls; tools never call APIs directly
- **Per-operation routing** via operation→model_key→provider→config chain
- **Three internal methods**: `_call_anthropic`, `_call_openai`, `_call_ollama`
- **Model registry** in `llm_config.py` as plain data (no runtime dependencies)

### Key Design Decisions
- Cost tracking: input tokens × input_rate + output tokens × output_rate
- Mock-friendly: API calls in named methods, patchable by tests
- No API key in repo: uses env vars; tests mock all API calls
- Hot-swap: updates `_operation_models` dict in-memory; persists only config-level

## 3.3 Quality Gates Implementation

### Architecture
- **QualityGate** is stateless — created on each check call, no persistence
- **Five checks**: schema, wikilinks, content quality, duplicates, placeholder text
- **WikiHealth** is batch — builds score on `calculate()` call
- **Score components**: equal weight (20 pts each) for simplicity

### Key Design Decisions
- Duplicate check: first 200 chars overlap, not semantic similarity
- Placeholder detection: regex on common strings ("todo", "fill in", "replace this")
- Broken link severity: "error" (blocks write) vs content quality: "warning" (doesn't block)
- Health score 0-100 with A-F grading for human readability

## 3.4 Calendar Integration Implementation

### Architecture
- **CalendarSync** is optional — `provider=none` is default, all methods degrade gracefully
- **Two flows**: push (wiki deadline → calendar event) and pull (calendar event → wiki context)
- **Google Calendar API** via `googleapiclient.discovery`, wrapped in try/except
- **No config file dependency** for tests — all behavior testable with mocks

### Key Design Decisions
- Disabled by default (privacy: opt-in, not opt-out)
- Graceful degradation: if Google API unavailable → no crash, returns empty/error dict
- Wiki deadlines parsed from frontmatter `deadline:` or `due:` field
- Unified schedule: wiki deadlines + calendar events, sorted by date

## Testing Strategy

- **graph**: 24 tests (token index × 9, analytics × 14, edge cases × 1)
- **llm**: 12 tests (registry × 5, routing × 4, mock calls × 2, reload × 1)
- **quality**: 17 tests (quality gate × 11, health score × 6)
- **calendar**: 10 tests (initialization × 2, push × 2, pull × 2, wiki deadlines × 2, mock × 2)

Total: 63 Phase 3 tests + 111 Phase 0-2 tests = 174 tests
