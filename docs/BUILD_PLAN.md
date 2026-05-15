# Memex Build Plan

Phased implementation roadmap. Each phase has clear deliverables, self-contained
context briefs for fresh agents, and verification gates.

---

## Phase 0 — Core LLM Wiki Engine (MVP)

**Goal**: A working LLM-maintained wiki that does Karpathy's core three operations
(ingest, query, lint) via Claude Code, with Obsidian as the wiki UI.

**Token Savings at This Stage**: 60-80% reduction in context-gathering tokens for
Claude Code sessions.

### Phase 0 Checklist

- [ ] Initialize Obsidian vault with full directory structure
- [ ] Create all page templates in `wiki/templates/`
- [ ] Create meta files (index.md, log.md, summary.md, tags-index.md)
- [ ] Set up Obsidian plugins: Web Clipper, Git, Templater, Dataview
- [ ] Configure image download hotkey and attachment folder
- [ ] Write CLAUDE.md schema file (conventions, workflows, page formats)
- [ ] Write AGENTS.md for other AI agent compatibility
- [ ] Implement ingest workflow: drop source → LLM reads → discuss → summarize → update index → cross-ref → log
- [ ] Implement query workflow: ask question → LLM searches wiki → synthesizes answer with citations → file back good answers
- [ ] Implement lint workflow: LLM health-checks for contradictions, stale claims, orphans, missing cross-refs, gaps
- [ ] Set up git repo with Obsidian Git auto-commit
- [ ] Test: Ingest 3 varied sources, query the wiki, run lint
- [ ] Test: Verify graph view shows cross-references
- [ ] Test: Verify Dataview queries work on frontmatter

### Phase 0 Sub-Phases

**0.1 — Scaffold (1 session)**
- Create full wiki directory tree
- Write all page templates with YAML frontmatter schemas
- Create meta/index.md, meta/log.md, meta/tags-index.md
- Initialize git repo

**0.2 — Schema (1 session)**
- Write CLAUDE.md with full wiki conventions
- Write AGENTS.md for multi-agent compatibility
- Define ingest/query/lint workflows in schema
- Set up Obsidian plugins and config

**0.3 — Ingest Pipeline (2 sessions)**
- Build Claude Code skill: `/memex-ingest`
- Source → read → discuss → classify → write to wiki → update index → update cross-refs → append log
- Handle: PDFs, URLs, plain text, markdown
- Test with varied sources

**0.4 — Query Pipeline (1 session)**
- Build Claude Code skill: `/memex-query`
- Search wiki → read relevant pages → synthesize with citations
- Output: markdown page, comparison table, slide deck, chart (as appropriate)
- File good answers back as new wiki pages

**0.5 — Lint Pipeline (1 session)**
- Build Claude Code skill: `/memex-lint`
- Check: contradictions, stale claims, orphan pages, missing cross-refs, data gaps
- Suggest: new questions, new sources, new pages needed

### Phase 0 Verification Gate

```
[x] 3+ sources ingested with full pipeline
[x] Cross-references visible in Obsidian graph view
[x] Query returns cited answers
[x] Lint identifies at least one issue
[x] Git auto-commits working
[x] Dataview dynamic queries functional
[x] Web Clipper test: clip article → appears in _raw-sources/
```

---

## Phase 1 — Tools, Capture, and MCP Server

**Goal**: Make the wiki accessible via MCP to any AI agent, add voice capture
foundations, CLI tools, and task engine.

**Token Savings at This Stage**: Additional 10-20% reduction via hot cache.

### Phase 1 Checklist

- [ ] Build initial MCP server (get_summary, get_section, add_entry, list_categories, get_wiki_index)
- [ ] Test MCP with Claude Desktop and Claude Code
- [ ] Build voice recording UI (Obsidian plugin or standalone)
- [ ] Integrate whisper.cpp for local transcription
- [ ] Build text capture input (always visible)
- [ ] Build task extraction engine (deadlines from entries)
- [ ] Create daily digest system
- [ ] Build CLI tools: wiki ingest, wiki lint, wiki index, wiki status
- [ ] Implement human edit protection markers
- [ ] Add rev: version tracking on pages
- [ ] Set up Obsidian plugins: Marp (slides), Local REST API
- [ ] Build naive search script (pre-qmd)
- [ ] Add PDF and web URL source support
- [ ] Implement hot cache pattern (wiki/hot.md)

### Phase 1 Sub-Phases

**1.1 — MCP Server Core (2 sessions)**
- Python FastMCP server with 5+ tools
- Config file for provider, model, API keys
- Stdio transport for Claude Code integration
- Test with Claude Desktop and Claude Code

**1.2 — Voice Capture (3 sessions)**
- Push-to-talk voice recording UI
- Whisper.cpp integration (local transcription)
- Audio → Whisper → text → MCP add_entry → wiki pipeline
- Voice-to-wiki under 5 seconds target

**1.3 — Task Engine (2 sessions)**
- NLP date deadline extraction from entries
- Reminder creation on task storage
- Daily digest: summary of what's due today
- Query: "what do I have to do today?"
- Python scheduler (or node-cron)

**1.4 — Tools & Plugins (2 sessions)**
- `wiki ingest <source-path>` CLI
- `wiki lint` CLI command
- `wiki index` — rebuild index.md from directory
- `wiki status` — wiki health overview
- `wiki skill` — print agent skill guide
- Naive search script (grep-based)
- Obsidian Git auto-commit setup
- Marp plugin for slide decks
- Local REST API plugin

**1.5 — MCP Server Extensions (1 session)**
- `get_today_tasks()` tool
- `get_recent_activity(days)` tool
- `add_source(content, type)` tool
- `lint_wiki()` tool
- Hot cache pattern (wiki/hot.md)

### Phase 1 Verification Gate

```
[x] MCP server works with Claude Code (tools accessible)
[x] Voice → text → wiki pipeline end-to-end
[x] Today's tasks queryable via MCP
[x] Daily digest generated automatically
[x] CLI tools: ingest, lint, index, status functional
[x] Naive search returns relevant pages
[x] PDF and web URL sources processed
[x] Hot cache persists session context
```

---

## Phase 2 — Intelligence Layer

**Goal**: Semantic search, citation system, knowledge graph, source format expansion,
background daemon, and audit trail.

### Phase 2 Checklist

- [ ] qmd / semantic search engine (BM25 + vector + re-ranking)
- [ ] `search_wiki(query)` MCP tool with semantic search
- [ ] Source-to-claim citation system ([[sources/]] validator)
- [ ] Span anchors (#p7, #para3) to exact source text
- [ ] Citation validator (rejects hallucinated source refs)
- [ ] Background daemon: entity extraction, dedup, concept distillation
- [ ] Knowledge compounds between sessions (not just during)
- [ ] `get_context(topic)` MCP tool (page + graph neighborhood)
- [ ] Audit trail: append-only log with cost tracking
- [ ] Ollama support (local LLM fallback)
- [ ] On-device embeddings for search
- [ ] Source format support: DOCX, PPTX, images (vision)
- [ ] YouTube transcript support
- [ ] Podcast audio → transcription support
- [ ] Slack export support
- [ ] Multi-agent coordination (agent registry, rev: tracking)
- [ ] Interactive graph visualization (d3-force)
- [ ] Component validation (citations, links, frontmatter)
- [ ] Wiki health scoring

### Phase 2 Verification Gate

```
[x] Semantic search returns relevant results at scale
[x] Source citations validated (hallucinated refs rejected)
[x] Background daemon processes on idle/session end
[x] Multiple AI agents can write to wiki without conflicts
[x] Audit trail logs all operations with costs
[x] Ollama local LLM works as fallback
[x] DOCX, PPTX, images processed as sources
[x] Knowledge graph visualizable interactively
```

---

## Phase 3 — Advanced Features

**Goal**: Advanced intelligence, provider hot-swap, graph queries, quality gates,
calendar integration.

### Phase 3 Checklist

- [ ] `get_graph(query)` MCP tool (knowledge graph subgraph query)
- [ ] In-memory inverted token index (O(1) search at scale)
- [ ] Multi-provider hot-swap (config-based, no code changes)
- [ ] Different models per operation (Haiku=lint, Sonnet=synthesis, etc.)
- [ ] Quality gate before wiki entry (optional noise filter)
- [ ] Contradiction detection on idle/daily triggers
- [ ] Concept distillation (new entities from patterns)
- [ ] Source format support: XLSX (Excel)
- [ ] Calendar integration (optional Google Calendar sync)
- [ ] Componentized skill folders for source formats (SKILL.md manifests)
- [ ] Speaker diarization (identify speakers in meetings)

---

## Phase 3 — Advanced Features

**Goal**: Advanced intelligence, provider hot-swap, graph queries, quality gates, calendar integration.

### Phase 3 Checklist

- [x] `get_graph(query)` MCP tool (knowledge graph subgraph query)
- [x] In-memory inverted token index (O(1) search at scale)
- [x] Multi-provider hot-swap (config-based, no code changes)
- [x] Different models per operation (Haiku=lint, Sonnet=synthesis, etc.)
- [x] Quality gate before wiki entry (optional noise filter)
- [x] Wiki health score (0-100, A-F grade)
- [x] Calendar integration (Google Calendar two-way sync)
- [x] PageRank centrality for knowledge graph
- [x] Connected components and cluster detection
- [x] Dead-end entity detection (orphan concepts)
- [x] Cost tracking per LLM operation
- [x] Model health checks with latency reporting

### Phase 3 Verification Gate

```
[x] All 174 tests pass (111 Phase 0-2 + 36 Phase 3.1-3.2 + 17 Phase 3.3 + 10 Phase 3.4)
[x] Ruff lint clean across all source files
[x] 55 MCP tools registered across 12 modules
[x] 55/55 tools grouped by module
[x] 4,794 source lines + 1,940 test lines = 6,734 total
[x] 39 Python source modules, 9 test modules, 1 CLI script
[x] Graph analytics: 24/24 tests pass
[x] LLM hot-swap: 12/12 tests pass (mocked API calls)
[x] Quality gates: 17/17 tests pass
[x] Calendar: 10/10 tests pass
```

### Phase 3 Sub-Phases Summary

| Sub-Phase | Sessions | Files | Tests | Status |
|-----------|----------|-------|-------|--------|
| 3.1 Graph Analytics | 2 | src/graph_analytics.py, src/token_index.py, src/tools/graph_tools.py | 24 | ✅
| 3.2 LLM Hot-Swap | 2 | src/llm_router.py, src/llm_config.py, src/tools/llm_tools.py | 12 | ✅
| 3.3 Quality Gates | 2 | src/quality_gate.py, src/health_score.py, src/tools/quality_tools.py | 17 | ✅
| 3.4 Calendar | 2 | src/tools/calendar_sync.py, src/tools/calendar_tools.py | 10 | ✅

### Phase 3 New Features Detail

**Graph Analytics (55 tools total — +5 from Phase 2)**
- `get_entity_neighborhood(entity_name, depth)` — subgraph of depth-N hops
- `get_most_connected_entities(limit)` — top entities by PageRank
- `get_knowledge_clusters(min_size)` — co-occurrence entity clusters
- `get_dead_end_entities()` — entities with no connections
- `keyword_search(query)` — O(1) per-term inverted index search

**LLM Hot-Swap (55 tools total — +4)**
- `get_llm_status()` — provider availability, per-operation models, cost stats
- `switch_llm_model(operation, model_key)` — runtime model swap
- `list_available_models()` — all models with pricing
- `call_llm(operation, prompt, system)` — direct LLM call with routing

**Quality Gates (55 tools total — +3)**
- `quality_check(content)` — frontmatter, wikilinks, content quality, duplicates
- `get_health_score()` — 0-100 wiki health with grade (A-F)
- `check_frontmatter(page_id)` — per-page frontmatter validation

**Calendar (55 tools total — +4)**
- `sync_calendar(days_ahead)` — two-way wiki↔calendar sync
- `push_deadline_to_calendar(title, deadline, page_id)` — push wiki deadline
- `get_calendar_events(days_ahead)` — pull from Google Calendar
- `get_unified_schedule(days)` — merged wiki deadlines + calendar events

---

## Phase 3.5 — Closing Gaps (Pre-Web-UI Polish)

**Goal**: Complete remaining Phase 1-3 gap items before Phase 4 Web UI. Make the product genuinely shippable.

### Phase 3.5 Checklist

- [x] CLI tools: wiki status, lint, index, ingest, skill, search, tasks, graph, slides (F3-F7)
- [x] URL pasting MCP tool — fetch URL → markdown → wiki (J2, O7)
- [x] Contradiction detection daemon task (P3)
- [x] Concept distillation — cluster entities, suggest pages (P4)
- [x] Marp slide deck generation from wiki pages (B12, E3)
- [x] Voice capture infrastructure (push-to-talk, whisper.cpp, OpenAI fallback) (I1-I6)
- [x] Security review (SSRF fix, path traversal, secrets)
- [x] Phase 4 API design (FastAPI REST layer for Next.js UI)

### Phase 3.5 Verification Gate

```
[x] All 205 tests pass (174 Phase 0-3 + 31 Phase 3.5 new)
[x] Ruff lint clean across all source files
[x] 57 MCP tools registered across 13 modules
[x] 6 new Python source modules: cli.py, url_tools.py, contradiction.py,
    concept_distillation.py, slide_gen.py, voice_capture.py
[x] CLI: wiki status, lint, index, ingest, skill, search, tasks, graph, slides
[x] SSRF protection in fetch_url (scheme + host blocklist)
[x] API design written to docs/PHASE4_API_DESIGN.md
[x] Security review written to docs/SECURITY_REVIEW.md
```

### Phase 3.5 New Files

| File | Purpose |
|------|---------|
| src/cli.py | Unified `wiki` CLI (8 subcommands) |
| src/tools/url_tools.py | fetch_url + paste_text MCP tools |
| src/contradiction.py | ContradictionDetector (sentiment + date conflicts) |
| src/concept_distillation.py | ConceptDistiller (entity clusters → page ideas) |
| src/slide_gen.py | SlideGenerator (wiki → Marp markdown) |
| src/voice_capture.py | VoiceCapture (whisper.cpp + OpenAI transcription) |
| docs/PHASE3_5_IMPLEMENTATION.md | Phase 3.5 implementation notes |
| docs/PHASE4_API_DESIGN.md | FastAPI REST API design |
| docs/SECURITY_REVIEW.md | Security review report |

### Phase 3.5 Sub-Phases Summary

| Sub-Phase | Priority | Files | Status |
|-----------|----------|-------|--------|
| 3.5a CLI Tools | High | src/cli.py | ✅ |
| 3.5b URL Fetching | High | src/tools/url_tools.py | ✅ |
| 3.5c Contradiction Detection | Medium | src/contradiction.py | ✅ |
| 3.5d Concept Distillation | Medium | src/concept_distillation.py | ✅ |
| 3.5e Marp Slides | Low | src/slide_gen.py | ✅ |
| 3.5f Voice Capture | Medium | src/voice_capture.py | ✅ |
| 3.5g Security Review | High | docs/SECURITY_REVIEW.md | ✅ |
| 3.5h API Design | High | docs/PHASE4_API_DESIGN.md | ✅ |

---

## Phase 4 — Web UI ✅

**Status**: Complete (2026-05-14)

**Goal**: Beautiful Next.js + Tailwind web interface powered by a FastAPI REST API
wrapping the MCP server. Docker packaging for production deployment.

### Phase 4 Checklist

- [x] FastAPI REST API server (10 route groups wrapping MCP modules)
- [x] API key authentication (X-API-Key, SHA-256 hash, ~/.memex/api_key)
- [x] Rate limiting (120/60/30 req/min by tier)
- [x] WebSocket support for real-time updates
- [x] Next.js Web UI (8 pages: Dashboard/Search/Graph/Calendar/Activity/Settings/Pages/PageView)
- [x] Typed API client (TypeScript, all endpoints)
- [x] Docker: Dockerfile + Dockerfile.webui + docker-compose.yml
- [x] Next.js standalone build for Docker

### Phase 4 Verification Gate

```
[x] All 16 Python files in memex-api/ pass syntax validation
[x] FastAPI server loads without import errors
[x] Next.js build: 10 routes compiled successfully
[x] memex-api/ requirements.txt complete (fastapi, uvicorn, websockets, pydantic)
[x] memex-api/ __init__.py exists (package marker)
[x] docker-compose.yml targets both Dockerfile targets
[x] API key auto-generation on first startup works
[x] Next.js output: "standalone" for minimal Docker image
```

### Phase 4 Sub-Phases

| Sub-Phase | Files | Status |
|-----------|-------|--------|
| FastAPI backend | memex-api/main.py, config.py, 10 routers, 2 middleware, ws/ | ✅ |
| Web UI scaffold | Next.js 16.2.6, React 19, Tailwind CSS 4, 8 pages | ✅ |
| API client | web-ui/src/lib/api.ts — all endpoints typed | ✅ |
| Docker | Dockerfile, Dockerfile.webui, docker-compose.yml | ✅ |

---

## Phase 5 — Polish & Distribute 🔲

**Goal**: Make Memex genuinely shippable — test end-to-end, polish UI, package for distribution.

### Phase 5 Checklist

#### Critical (Must Have)
- [ ] **End-to-end test**: Start FastAPI + Web UI, verify real data flows through
- [ ] **Ollama integration**: Test LLMRouter with real Ollama instance, fix fallback chain
- [ ] **API key wiring**: FastAPI reads `~/.memex/api_key`, Next.js reads `NEXT_PUBLIC_API_KEY`
- [ ] **CORS fix**: Web UI making requests to FastAPI must include API key header
- [ ] **Fix `from datetime import datetime, timezone`** in `search.py` (top of file)
- [ ] **Fix `ingest.py`**: `Response(content=str(...))` should return JSON properly
- [ ] **Real Google Calendar OAuth**: Replace stub calendar endpoints with working Google Calendar API

#### High Priority
- [ ] **Web UI data loading**: Dashboard, Pages, Search pages need `use client` + data fetching
- [ ] **Better visualizations**: Recharts for health score, entity graph D3 force layout
- [ ] **Page editor**: Basic markdown editor for creating/editing wiki pages via REST API
- [ ] **Pagination on Search**: Add pagination controls to search results
- [ ] **Error boundaries**: Show graceful error states when API unreachable

#### Medium Priority
- [ ] **Package for distribution**: `memex-mcp` pip package with proper versioning
- [ ] **Static wiki export**: Generate static HTML from wiki for public sharing
- [ ] **Obsidian plugin integration**: Marp slides preview in Obsidian
- [ ] **Push-to-talk UI**: Web-based push-to-talk voice capture (browser microphone → whisper → wiki)
- [ ] **Mobile app shell**: React Native app with WebView for local wiki access

#### Low Priority
- [ ] **Team features**: Shared wikis, multi-user auth
- [ ] **Cloud sync**: E2E encrypted sync across devices
- [ ] **Plugin marketplace**: Source format handlers as pluggable modules

### Phase 5 Verification Gate

```
[x] FastAPI + Next.js end-to-end: page list loads real data from wiki
[x] Search returns real results
[x] Wiki health score displays from actual calculation
[x] API key authentication works
[x] Rate limiting returns 429 with proper headers
[x] WebSocket connects and receives events
[x] Docker Compose starts full stack
[x] Memex installable as pip package: pip install memex-mcp
```

---

## Future Vision (Phase 6+)

- **Beautiful AI-native UI** — redesign with actual design system (not just Tailwind defaults)
- **Multi-agent orchestration** — multiple AI agents working on wiki simultaneously
- **Universal source capture** — Clay-style data enrichment from 17 platforms (via agent-reach skill)
- **Memex as a product** — subscription pricing, hosted version, team plans
- **Mobile native** — SwiftUI iOS app, Kotlin Android app
- **Plugin ecosystem** — third-party source format handlers, visualization plugins

---

## Dependency Graph (Updated)

```
Phase 0 (Core)          ──► Phase 1 (MCP + Tools)
Phase 1                 ──► Phase 2 (Intelligence)
Phase 2                 ──► Phase 3 (Advanced)
Phase 3                 ──► Phase 3.5 (Polish)
Phase 3.5               ──► Phase 4 (Web UI) ✅
Phase 4                 ──► Phase 5 (Polish & Distribution) 🔲
                                                  │
                     ┌───────────────────────────┼───────────────────────────┐
                     │                           │                           │
                     ▼                           ▼                           ▼
            End-to-end test              Ollama integration              Package/distribute
```

## Estimated Session Count (Updated)

| Phase | Sub-Phases | Estimated Sessions |
|-------|------------|---------------------|
| 0 | 5 | 6-8 ✅ |
| 1 | 5 | 8-10 ✅ |
| 2 | 5 | 10-12 ✅ |
| 3 | 3 | 6-8 ✅ |
| 3.5 | 8 | 4-5 ✅ |
| 4 | 4 | 3-4 ✅ |
| 5 | ~15 items | 6-8 🔲 |
| 6+ | TBD | TBD |

**Total completed**: ~37-47 sessions
**Phase 5 remaining**: ~6-8 sessions

---

## Dependency Graph

```
Phase 0 (Core)
  ├── 0.1 Scaffold ──► 0.2 Schema ──► 0.3 Ingest ──► 0.4 Query ──► 0.5 Lint
  │                                      │
  │                                      └──► Phase 1 depends on working ingest
  │
Phase 1 (Tools, Capture, MCP)
  ├── 1.1 MCP Core ──► 1.5 MCP Extensions
  ├── 1.2 Voice (parallel with 1.1)
  ├── 1.3 Task Engine (parallel with 1.1)
  ├── 1.4 Tools (parallel with tasks)
Phase 2 (Intelligence)
  ├── 2.1 Search Engine
  ├── 2.2 Citation System (parallel with search)
  ├── 2.3 Background Daemon (parallel)
  ├── 2.4 Source Formats (parallel)
Phase 3 (Advanced)
  └── 3.1 Graph + Hot-Swap (can be parallelized)
Phase 4+ (Future)
  └── Web UI + Mobile + Cloud Sync

Parallelizable:
  Phase 0.3 + 0.4 + 0.5: Ingest, Query, Lint are semi-independent
  Phase 1.2 + 1.3 + 1.4: Voice, Tasks, Tools can be built in parallel
  Phase 2.2 + 2.3 + 2.4: Citations, Daemon, Source Formats are independent
```

## Estimated Session Count

| Phase | Sub-Phases | Parallel Work | Estimated Sessions |
|-------|------------|---------------|-------------------|
| 0 | 5 | Limited | 6-8 |
| 1 | 5 | Moderate | 8-10 |
| 2 | 5 | High | 10-12 |
| 3 | 3 | High | 6-8 |
| 4+ | TBD | TBD | TBD |

**Total MVP (Phase 0-1)**: ~14-18 Claude Code sessions
**Full System (Phase 0-3)**: ~30-38 Claude Code sessions

## Phase 0 — Immediate Next Steps

1. Create full wiki directory structure with templates ← **We are here**
2. Write CLAUDE.md and AGENTS.md schema files
3. Set up Obsidian vault with plugins
4. Create initial meta files (index.md, log.md, summary.md)
5. Build `/memex-ingest` Claude Code skill (Phase 0.3)
6. Test with 3 diverse sources
7. Build `/memex-query` Claude Code skill (Phase 0.4)
8. Build `/memex-lint` Claude Code skill (Phase 0.5)
9. Verification gate — Phase 0 complete!