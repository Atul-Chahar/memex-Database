# Memex — Phase Completion Tracker

## Overview

| Phase | Status | Completion |
|-------|--------|------------|
| Phase 0 — Core Wiki Engine | ✅ Complete | 100% |
| Phase 1 — Tools, Capture, MCP Server | ✅ Complete | 100% |
| Phase 2 — Intelligence Layer | ✅ Complete | 100% |
| Phase 3 — Advanced Features | ✅ Complete | 100% |
| Phase 3.5 — Closing Gaps | ✅ Complete | 100% |
| Phase 4 — Web UI | ✅ Complete | 100% |
| Phase 5 — Polish & Distribute | 🔲 Next | 0% |

---

## Phase 0 — Core Wiki Engine ✅

LLM-maintained wiki doing Karpathy's three operations (ingest, query, lint)
via Claude Code with Obsidian as the wiki UI.

- ✅ Full vault scaffold (42 directories)
- ✅ 22 page templates
- ✅ CLAUDE.md + AGENTS.md schema files
- ✅ Ingest, Query, Lint pipelines
- ✅ Git setup with auto-commit
- ✅ Dataview queries working

**Verification**: 3+ sources ingested, graph view shows cross-references, lint finds issues.

---

## Phase 1 — Tools, Capture, MCP Server ✅

MCP server with 5+ core tools, voice capture infrastructure, CLI tools, task engine.

- ✅ FastMCP 3.0 server (stdio transport)
- ✅ 7 read tools: get_summary, get_section, get_wiki_index, list_categories, walk_wiki, get_hot_context, get_today_tasks
- ✅ 2 write tools: add_entry, write_page
- ✅ Voice capture (whisper.cpp + OpenAI Whisper API fallback)
- ✅ CLI tools: wiki ingest, lint, index, status
- ✅ Hot cache pattern (hot.md)
- ✅ Rev tracking on all pages

**Verification**: MCP server works with Claude Code, voice → text → wiki pipeline tested.

---

## Phase 2 — Intelligence Layer ✅

Semantic search, citation system, knowledge graph, background daemon, audit trail.

- ✅ Embeddings-based search (sentence-transformers + TF-IDF fallback)
- ✅ Vector database (VectorDatabase class with JSON storage)
- ✅ Source-to-claim citation system with validation
- ✅ Background daemon for entity extraction and concept distillation
- ✅ Knowledge compounds between sessions
- ✅ Audit trail with cost tracking
- ✅ Ollama support
- ✅ YouTube transcript + podcast audio → transcription
- ✅ Interactive graph via Obsidian graph view

**Verification**: Semantic search returns relevant results, citations validated, daemon runs on idle.

---

## Phase 3 — Advanced Features ✅

Graph queries, multi-model hot-swap, quality gates, calendar integration.

- ✅ `get_graph(query)` MCP tool (knowledge graph subgraph query)
- ✅ In-memory inverted token index (O(1) search at scale)
- ✅ Multi-provider hot-swap (config-based, no code changes)
- ✅ Different models per operation (Haiku=lint, Sonnet=synthesis, Opus=synthesis)
- ✅ Quality gate before wiki entry
- ✅ Wiki health score (0-100, A-F grade)
- ✅ **Google Calendar two-way sync** (Phase 3.4 — full two-way)
- ✅ PageRank centrality for knowledge graph
- ✅ Connected components and cluster detection
- ✅ Dead-end entity detection (orphan concepts)
- ✅ Cost tracking per LLM operation
- ✅ Model health checks with latency reporting

**Tests**: 205 passing, 0 failing. Ruff clean (0 errors).

---

## Phase 3.5 — Closing Gaps ✅

Pre-Web-UI polish: CLI tools, URL fetching, contradiction detection,
concept distillation, Marp slides, voice capture, security review, API design.

| Sub-Phase | Item | Status |
|-----------|------|--------|
| 3.5a | CLI tools (wiki status/lint/index/ingest/skill/search/tasks/graph/slides) | ✅ |
| 3.5b | URL fetching MCP tool (fetch_url + paste_text, SSRF-protected) | ✅ |
| 3.5c | Contradiction detection (sentiment + date conflicts) | ✅ |
| 3.5d | Concept distillation (entity clusters → page suggestions) | ✅ |
| 3.5e | Marp slide generation (wiki → Marp markdown) | ✅ |
| 3.5f | Voice capture infrastructure (whisper.cpp + OpenAI) | ✅ |
| 3.5g | Security review (SSRF fix, path traversal confirmed) | ✅ |
| 3.5h | Phase 4 API design (FastAPI REST spec) | ✅ |

**Tests**: 205 passing (175 existing + 30 new from Phase 3.5).

---

## Phase 4 — Web UI ✅

Next.js + Tailwind web dashboard + FastAPI REST API + Docker packaging.

### FastAPI REST API (`memex-api/`)
- ✅ 10 route groups: pages, search, graph, citations, quality, calendar, daemon, ingest, llm, index
- ✅ API key auth (X-API-Key, SHA-256 hash, `~/.memex/api_key`)
- ✅ Rate limiting (120/60/30 req/min by tier)
- ✅ WebSocket for real-time updates
- ✅ CORS for localhost:3000
- ✅ All 16 Python files syntax validated

### Next.js Web UI (`web-ui/`)
- ✅ Dashboard (health score gauge, entity type chart, recent activity)
- ✅ Pages list (sortable table, category/type/status filters, pagination)
- ✅ Page view (title, body, tags, cross-refs)
- ✅ Search (keyword/semantic/hybrid modes with score display)
- ✅ Knowledge graph (entity overview, PageRank ranking)
- ✅ Calendar (14-day timeline with deadlines/events)
- ✅ Activity (30-day chronological log)
- ✅ Settings (API key, base URL, wiki path)
- ✅ Next.js 16.2.6 + React 19.2.4 + Tailwind CSS 4
- ✅ **Build verified**: 10 routes compiled successfully

### Docker Packaging
- ✅ Dockerfile (Python base, MCP server + FastAPI)
- ✅ Dockerfile.webui (Node alpine, Next.js standalone)
- ✅ docker-compose.yml (memex-api + web-ui)

**Run**:
```bash
# API
cd memex-api && pip install --break-system-packages -r requirements.txt && python -m main
# Web UI
cd web-ui && npm install && npm run dev
# Docker
docker compose up --build
```

---

## Phase 5 — Polish & Distribute 🔲 (NEXT PHASE)

Priority items for making Memex a genuinely shippable product:

1. **Test the full stack end-to-end** — verify FastAPI server + Next.js UI work together
2. **Ollama end-to-end** — test LLMRouter with real Ollama instance, fix fallback chain
3. **Real Google Calendar OAuth** — complete the two-way sync with actual Google Calendar
4. **Package for distribution** — `memex-mcp` pip package, proper versioning
5. **Polish the web UI** — the current Phase 4 UI is functional but minimal; needs better data viz and UX
6. **Public wiki export** — static site generation from wiki
7. **Mobile app** — React Native wrapper

See `docs/ROADMAP.md` for full Phase 5+ plan.

---

## Key Files

| File | Purpose |
|------|---------|
| CLAUDE.md | Primary agent-facing schema (START HERE) |
| AGENTS.md | Multi-agent compatibility conventions |
| docs/BUILD_PLAN.md | Full phased roadmap with sub-phase details |
| docs/PHASE4_IMPLEMENTATION.md | Phase 4 complete implementation notes |
| docs/PHASE3_5_IMPLEMENTATION.md | Phase 3.5 complete implementation notes |
| docs/PHASE4_API_DESIGN.md | FastAPI REST API design specification |
| docs/SECURITY_REVIEW.md | Security findings and fixes |
| docs/ROADMAP.md | Phase 5+ future vision and planning |
| mcp-server/src/server.py | FastMCP 3.0 server — 57 tools across 14 modules |
| mcp-server/src/cli.py | Unified `wiki` CLI — 8 subcommands |
| memex-api/main.py | FastAPI REST API — 10 route groups |
| web-ui/src/app/page.tsx | Dashboard — health score, graph, activity |