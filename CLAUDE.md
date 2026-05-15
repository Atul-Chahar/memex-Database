# CLAUDE.md — Memex: The Universal AI Knowledge Layer

This file tells any AI agent (Claude Code, OpenCode, Cursor, etc.) how to operate
on Memex. Memex is a universal AI knowledge layer — not just a personal wiki.

## What Memex Actually Is

**A privacy-first knowledge database you can talk to, and any AI agent can query.**

You talk to Memex via WhatsApp, Telegram, or voice — about ideas, tasks, deadlines,
screenshots, links. It files everything into structured project folders. Then any AI
agent (Claude Code, OpenClaw, GPT, Grok, Hermes) connects via MCP to instantly
understand everything about you without you re-explaining context in every chat.

```
You (WhatsApp/voice/Telegram) → Memex (brain) → Claude Code
                                                  → OpenClaw
                                                  → GPT / Grok
                                                  → Any AI agent via MCP
```

**The core value**: "Work on Project X" → AI already knows everything about it.

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  INPUT LAYER                                                  │
│  WhatsApp · Telegram · Voice (whisper.cpp, local)           │
│  web-ui · links · screenshots · text                        │
└─────────────────────────────┬────────────────────────────────┘
                              ▼
┌──────────────────────────────────────────────────────────────┐
│  MEMEX CORE (mcp-server/)                                   │
│  57+ MCP tools: get_summary, get_project, search, etc.      │
│  Semantic search · Knowledge graph · LLM router (Ollama/Claude)│
│  File → classify → file pipeline                            │
└─────────────────────────────┬────────────────────────────────┘
                              ▼
┌──────────────────────────────────────────────────────────────┐
│  KNOWLEDGE BASE (wiki/)                                      │
│  personal/ · projects/ · business/ · research/              │
│  Structured project folders (README + idea + plan + etc.)   │
└──────────────────────────────────────────────────────────────┘
                              ▼
┌──────────────────────────────────────────────────────────────┐
│  AI AGENTS (MCP clients)                                    │
│  Claude Code · OpenClaw · GPT · Grok · Hermes               │
│  Any AI agent that supports MCP can query Memex             │
└──────────────────────────────────────────────────────────────┘
```

## Quick Start (for any new AI agent)

```bash
# 1. Start the FastAPI server (required for web UI)
cd memex-api && pip install --break-system-packages -r requirements.txt
python -m main  # → http://localhost:8080

# 2. Start the web UI
cd web-ui && npm install && npm run dev  # → http://localhost:3000

# 3. Run MCP server directly (for AI agent tools)
cd mcp-server && source .venv/bin/activate
python -m pytest -q  # Verify 205 tests pass
```

## Three Core Operations

### Ingest — New source to wiki

1. Read from `_raw-sources/`
2. Classify using signal table (below)
3. Write to wiki using appropriate template
4. Update `meta/index.md`
5. Cross-reference (bidirectional wikilinks)
6. Update related pages
7. Append to `meta/log.md`
8. Verify links and frontmatter

**Merge, don't duplicate** — if new info relates to an existing page, enrich it.

### Query — Answer from wiki

1. Read `meta/index.md` to find relevant pages
2. Read most relevant pages
3. Synthesize answer with `[[page-id]]` citations
4. Output in appropriate format: markdown, table, slide deck, chart
5. Offer to file back as new wiki page

### Lint — Health check

Health-check for: contradictions, stale claims, orphan pages, missing
cross-refs, dead links, missing frontmatter, gaps in coverage.
Offer automatic fixes where possible.

## Classification Signal Table

| Signal | Type | Template | Directory |
|--------|------|----------|-----------|
| "today I...", daily reflection | journal | daily-log | personal/journal/ |
| "goal", "quarterly", OKR | goal | goal | personal/goals/ |
| Health metrics, workout log | health-log | health-log | personal/health/ |
| Self-improvement, psychology | reflection | reflection | personal/psychology/ |
| Article read, podcast | learning-entry | learning-entry | personal/learning-log/ |
| ArXiv link, paper | paper-note | paper | research/papers/ |
| "thesis", evolving argument | research-thread | research-thread | research/active-threads/ |
| Book title + chapters | book-chapter | chapter | books/shelf/ |
| Meeting + attendees + decisions | meeting | meeting | business//meetings/ |
| Company features + pricing | competitor | competitor | competitive-analysis/ |
| Investment pitch, evaluation | dd-target | dd-target | due-diligence/ |
| Flight booking, itinerary | trip | trip | travel/trips/ |
| Lecture slides, class notes | lecture | lecture | learning/college/ |
| Assignment + deadline | assignment | assignment | learning/college/sem-*/ |
| "what if...", feature idea | idea | idea | projects/ideas.md |
| Person info (contact, notes) | person | person | people/contacts/ |
| Hobby technique, gear, project | hobby-exploration | hobby-exploration | hobbies// |

## Wiki Conventions

### Frontmatter (Required on Every Page)

```yaml
---
id: <kebab-case-unique-id>
title: "<Human readable>"
type: <journal|goal|health-log|reflection|learning-entry|paper-note|
       research-thread|book-chapter|meeting|competitor|dd-target|trip|
       lecture|assignment|idea|project|person|hobby-exploration>
category: <personal|research|book|business|competitive|
            due-diligence|travel|learning|hobby|project|person|system>
created: <YYYY-MM-DD HH:MM UTC>
updated: <YYYY-MM-DD HH:MM UTC>
tags: [domain:<>, topic:<>, type:<>, project:<>, course:<>, hobby:<>]
status: <draft|in-progress|reviewed|final|archived>
rev: <incrementing-number>
source: <path-to-raw-source | "manual">
source-type: <pdf|transcript|slack|audio|web-clip|url|manual|import>
cross-refs:
  people: [<page-ids>]
  projects: [<page-ids>]
  books: [<page-ids>]
  topics: [<page-ids>]
---
```

### ID Generation
Format: `type-unique-slug` (e.g., `meeting-2026-04-30-standup`, `book-ch-deep-work-03`)

### Wikilinks
Use `[[page-id]]` syntax. Links must be bidirectional.

### Log Format (append-only)
```
## [YYYY-MM-DD]
[HH:MM UTC] <new|update|lint> | <category> | [[page-id]]: description
```

## Tools Available

### MCP Server Tools (57+ tools)
Run via: `cd mcp-server && source .venv/bin/activate && memex-mcp`

| Module | Tools | Description |
|--------|-------|-------------|
| read_tools | 7 | get_summary, get_section, get_wiki_index, list_categories, walk_wiki, etc. |
| write_tools | 2 | add_entry, write_page |
| lint_tools | 2 | lint_wiki, check_broken_links |
| semantic_tools | 3 | semantic_search, index_wiki, get_embedding |
| citation_tools | 5 | extract_citations, validate_citations, get_citation_graph, etc. |
| knowledge_graph_tools | 7 | build_graph, query_graph, get_entity_info, etc. |
| daemon_tools | 7 | health_check, reindex, contradiction_scan, concept_distill, etc. |
| audit_tools | 5 | export_audit_log, get_change_history, etc. |
| graph_tools | 7 | pagerank, clusters, dead_ends, neighbors, etc. |
| llm_tools | 4 | get_llm_status, switch_model, list_models, call_llm |
| quality_tools | 3 | quality_check, get_health_score, check_frontmatter |
| calendar_tools | 4 | sync_calendar, push_deadline, get_events, get_unified_schedule |
| url_tools | 2 | fetch_url (SSRF-protected), paste_text |
| audit_tools | 5 | Various audit/export tools |

### CLI Tools
Run via: `cd mcp-server && source .venv/bin/activate && wiki <command>`

| Command | Description |
|---------|-------------|
| `wiki status` | Wiki health overview (0-100 score, grade, components) |
| `wiki lint` | Quality gate checks, exits 1 on errors |
| `wiki index` | Rebuild meta/index.md from directory |
| `wiki ingest <path>` | Copy source to _raw-sources/, classify into wiki |
| `wiki skill` | Print AGENTS.md for new agent onboarding |
| `wiki search <query>` | Grep-based wiki search with previews |
| `wiki tasks [--today\|--week\|--digest]` | Extract tasks/deadlines, daily digest |
| `wiki graph <cmd>` | Graph analytics: pagerank, clusters, neighbors, etc. |
| `wiki slides <page-id>` | Generate Marp slides from wiki page |

### REST API Endpoints (port 8080)
Run via: `cd memex-api && python -m main`

Base: `/api/v1`

| Route Group | Endpoints |
|-------------|-----------|
| Pages | GET/POST/PUT/PATCH/DELETE /pages, /pages/:id/history |
| Search | GET /search, /search/semantic, /search/hybrid, POST /search/index/rebuild |
| Graph | GET /graph, /graph/entities, /graph/entities/:name, /graph/entities/:name/network, /graph/path, /graph/analytics/* |
| Citations | GET /citations/page/:id, /citations/page/:id/validate, /citations/graph/:id, /citations/missing, /citations/stats |
| Quality | GET /quality/score, POST /quality/check, GET /lint, /lint/links |
| Calendar | GET /tasks/today, /schedule, /calendar/events, POST /calendar/deadline |
| Daemon | POST /daemon/health-check, /reindex, /contradictions/scan, /concepts/distill, /stale-pages; GET /daemon/notifications |
| Ingest | POST /ingest/url, /ingest/text |
| LLM | GET /llm/status, /llm/models; PATCH /llm/models/:operation; POST /llm/call |
| Index | GET /index, /summary, /activity, /categories, /categories/:name/pages |

WebSocket: `ws://localhost:8080/ws` (real-time page updates)

## Rules

1. **Never modify `_raw-sources/`** — immutable
2. **Never duplicate content** — enrich existing pages
3. **Always cross-reference** — bidirectional wikilinks
4. **Append to log.md** — never edit past entries
5. **Don't make up sources** — only reference files that exist
6. **Flag contradictions** — `[CONTRADICTION: ...]` marker, don't resolve silently
7. **Use `[[wikilinks]]`** — not absolute file paths
8. **Fill frontmatter completely** — no missing fields
9. **Keep index.md current** — navigation entry point
10. **Human readability first** — any file should be understandable by a human
11. **Privacy first** — no sensitive data unless explicitly asked
12. **Write for future agents** — pages self-contained for fresh agent context

## Special Files

- `wiki/meta/index.md` — content-oriented catalog, update on every ingest
- `wiki/meta/log.md` — chronological append-only record
- `wiki/meta/summary.md` — high-level summary of user context
- `wiki/meta/tags-index.md` — master tag taxonomy
- `wiki/hot.md` — session hot cache for fast context loading

## Directory Structure

```
wiki/                    # The wiki vault (primary workspace)
├── personal/            # Journals, goals, health, psychology, learning log
├── research/            # Paper notes, active threads, literature maps
├── books/               # Book shelf, chapters, characters, themes
├── business/            # EliteFolks, meetings, customers, transcripts
├── competitive-analysis/ # Competitor profiles, feature matrices
├── due-diligence/        # Evaluation frameworks, target analysis
├── travel/              # Trip planning, itineraries, bookings
├── learning/            # College courses, assignments, deadlines
├── hobbies/             # Photography, chess, cooking, etc.
├── projects/            # Active projects — see Project Folders below
│   └── _template/       # Structured project folder template
├── people/              # Contacts, mentors, colleagues
├── templates/           # Page templates for each content type
├── meta/                # index.md, log.md, summary.md, tags-index.md
└── _raw-sources/        # Immutable original documents (never modify)
```

### Project Folders — The Core AI Context Structure

Every project in `projects/<slug>/` has a structured folder. **When an AI agent
connects via MCP and asks about a project, it reads this folder first.**

```
projects/<project-slug>/    ← AI reads this first
├── README.md              ← One-sentence + full context (always current)
├── idea.md                 ← Original idea, motivation, problem solved
├── plan.md                 ← Current execution plan, next 5 steps
├── progress.md             ← What's done, what's in progress, what's blocked
├── files.md                ← Codebase structure, key files, architecture
├── decisions.md            ← Key decisions + reasoning (prevents re-litigating)
├── deadlines.md            ← Deadlines, milestones, time constraints
├── people.md               ← Contributors, stakeholders, roles
└── notes/                  ← Meeting notes, research, misc
```

mcp-server/              # Python MCP server
├── src/
│   ├── server.py         # FastMCP 3.0 server, 14 tool modules registered
│   ├── cli.py            # Unified wiki CLI (8 subcommands)
│   ├── wiki.py           # Core wiki read/write/search
│   ├── config.py         # Config loader (yaml + env resolution)
│   ├── semantic_search.py # Embeddings + TF-IDF search
│   ├── knowledge_graph.py # Entity extraction + graph
│   ├── citation_graph.py  # Citation tracking
│   ├── quality_gate.py    # Write-time quality validation
│   ├── health_score.py    # Wiki health 0-100 scoring
│   ├── graph_analytics.py # PageRank, clusters, dead ends
│   ├── contradiction.py    # Sentiment + date conflict detection
│   ├── concept_distillation.py # Entity cluster → page suggestions
│   ├── slide_gen.py        # Wiki → Marp markdown conversion
│   ├── voice_capture.py    # whisper.cpp + OpenAI transcription
│   ├── llm_router.py      # Multi-provider LLM routing
│   ├── tools/             # 14 MCP tool modules (57+ tools total)
│   └── tests/             # pytest test suite
├── config.yaml           # Configuration (wiki_path, LLM providers, etc.)
└── pyproject.toml        # pip package config, CLI entry points

memex-api/               # FastAPI REST API server
├── main.py               # FastAPI app with all routers + WebSocket
├── config.py             # Config loader (shared with mcp-server)
├── requirements.txt       # fastapi, uvicorn, websockets, pydantic
├── routers/              # 10 route groups wrapping MCP tools
│   ├── pages.py, search.py, graph.py, citations.py
│   ├── quality.py, calendar.py, daemon.py
│   ├── ingest.py, llm.py, index_.py
├── middleware/            # auth.py (X-API-Key), rate_limit.py
└── ws/handler.py         # WebSocket event handler

web-ui/                   # Next.js Web UI
├── src/app/              # Next.js App Router pages
│   ├── page.tsx          # Dashboard (health score, graph, activity)
│   ├── pages/page.tsx    # Browsable wiki page list
│   ├── pages/[id]/       # Individual page view
│   ├── search/page.tsx   # Keyword/semantic/hybrid search
│   ├── graph/page.tsx    # Knowledge graph overview
│   ├── calendar/page.tsx # 14-day schedule view
│   ├── activity/page.tsx # 30-day activity log
│   └── settings/page.tsx # API key + config
├── components/Sidebar.tsx
└── lib/api.ts            # Typed API client (all REST endpoints)

docs/                     # Implementation and design docs
├── PHASE4_IMPLEMENTATION.md  # Phase 4 complete (Web UI + API)
├── PHASE3_5_IMPLEMENTATION.md # Phase 3.5 complete (gaps closed)
├── PHASE4_API_DESIGN.md       # FastAPI REST API design spec
├── SECURITY_REVIEW.md         # SSRF fix, path traversal confirmed
├── BUILD_PLAN.md              # Full phased roadmap (updated through Phase 4)
└── PHASES.md                  # Quick phase tracker

Dockerfile                # API server container (Python base)
Dockerfile.webui          # Web UI container (Node alpine)
docker-compose.yml        # Full stack: memex-api + web-ui
```

## Verification Commands

```bash
# MCP server — run tests
cd mcp-server && source .venv/bin/activate && python -m pytest -q

# MCP server — lint
cd mcp-server && source .venv/bin/activate && ruff check src/

# CLI tools
cd mcp-server && source .venv/bin/activate && wiki --help

# FastAPI server — check syntax
python -c "import sys; sys.path.insert(0,'memex-api'); import ast; [ast.parse(open(f).read()) for f in ['memex-api/main.py','memex-api/config.py','memex-api/routers/pages.py','memex-api/routers/search.py','memex-api/routers/graph.py']]; print('All OK')"

# Next.js — build
cd web-ui && npm run build

# Start FastAPI server
cd memex-api && python -m main

# Start web UI
cd web-ui && npm run dev
```

## When to Update This File

When patterns emerge:
- New content types needing templates
- New tool modules added to MCP server
- Changed wiki structure
- New agents joining the system

## Agent Context

- **User**: Atul Chahar — student at IIT Delhi, building EliteFolks (gaming social platform)
- **Platform**: Arch Linux with Omarchy rice
- **Privacy**: All data stays local; whisper.cpp for local transcription
- **API key**: Auto-generated at `~/.memex/api_key` (SHA-256 hashed)
- **Wiki path**: `/home/omarchy/Projects/LLM_database_DAM/wiki/`
- **MCP server config**: `mcp-server/config.yaml`
- **Key constraint**: `.venv` inside `mcp-server/` must be activated before `pip install`
- **sentence-transformers ~530MB** — TF-IDF fallback exists and works
- **Skip pre-commit for plugin JS**: `ECC_SKIP_PRECOMMIT=1 git commit`