# Phase 3.5 — Closing Gaps

**Status**: Complete
**Date**: 2026-05-13
**Tests**: 205 passing, 0 failing
**Lint**: ruff clean (0 errors)

## What Was Built

Phase 3.5 closed the remaining gaps between Phases 1-3 and Phase 4 (Web UI), implementing the "last mile" tools and infrastructure that make Memex a complete, shippable product.

### 3.5a — CLI Tools (F3-F7) ✅

**New file**: `src/cli.py` (389 lines)

Unified `wiki` CLI with 8 subcommands:

| Command | Description |
|---------|-------------|
| `wiki status` | Wiki health overview (0-100 score, grade, component breakdown) |
| `wiki lint` | Quality gate checks across all pages, exits 1 on errors |
| `wiki index` | Rebuild meta/index.md from directory (with optional hot cache) |
| `wiki ingest <path>` | Copy source file to _raw-sources/, with --classify hints |
| `wiki skill` | Print AGENTS.md for onboarding new LLM agents |
| `wiki search <query>` | Grep-based wiki search with previews |
| `wiki tasks [--today\|--week\|--digest]` | Task/deadline extraction with daily digest |
| `wiki graph <cmd>` | Graph analytics CLI (pagerank, clusters, neighbors, keyword, etc.) |

Entry point registered in `pyproject.toml`:
```toml
[project.scripts]
wiki = "src.cli:main"
```

### 3.5b — URL Fetching MCP Tools (J2, O7) ✅

**New file**: `src/tools/url_tools.py` (224 lines)

| Tool | Description |
|------|-------------|
| `fetch_url(url, folder)` | Fetch URL → html2text → markdown, save to wiki + raw HTML to _raw-sources |
| `paste_text(content, category)` | Lightweight quick-note capture to category inbox |

**Security**: SSRF protection validates URL scheme (only http/https), blocks localhost/127.0.0.1/169.254.169.254. Atomic writes via temp file + rename. Logged to meta/log.md.

### 3.5c — Contradiction Detection (P3) ✅

**New file**: `src/contradiction.py` (224 lines)

`ContradictionDetector` class — scans all wiki pages for:
- **Sentiment conflicts**: same entity described positively in one page, negatively in another
- **Date conflicts**: same entity has different deadlines across pages

Uses NLP sentiment classification (positive/negative/neutral word sets) and regex pattern matching for structured claims. Adds `[CONTRADICTION: ...]` markers to affected pages.

MCP tool: `detect_contradictions()` — registered in `src/tools/daemon_tools.py`

### 3.5d — Concept Distillation (P4) ✅

**New file**: `src/concept_distillation.py` (207 lines)

`ConceptDistiller` class — discovers new page ideas from entity clusters:
1. Extract named entities from all pages using regex patterns
2. Build co-occurrence graph (entities appearing together)
3. Find tight clusters via BFS connected components
4. Check if cluster has a dedicated page — if not, suggest creation
5. Infer likely wiki category from cluster content

MCP tool: `distill_concepts(min_cluster_size=3)` — registered in `src/tools/daemon_tools.py`

### 3.5e — Marp Slide Generation (B12, E3) ✅

**New file**: `src/slide_gen.py` (146 lines)

`SlideGenerator` class — converts wiki pages to Marp markdown:
- Splits content into sections (H1/H2/H3 delimited)
- Groups bullets into slides (7 bullets per slide max)
- Breaks long paragraphs across multiple slides
- Adds Marp frontmatter (theme, paginate, title)
- Saves to `wiki/slides/<page-id>.md`

MCP tools:
- `generate_slides(page_id, output_path)` — generate and save
- `preview_slides(content, title)` — preview without saving

### 3.5f — Voice Capture Infrastructure (I1-I6) ✅

**New file**: `src/voice_capture.py` (273 lines)

`VoiceCapture` class with full pipeline:
- whisper.cpp local transcription (privacy-first, no cloud)
- OpenAI Whisper API fallback (higher accuracy, needs API key)
- Records to `_raw-sources/audio/`
- Transcribes and adds to wiki category inbox

MCP tools:
- `transcribe_audio(audio_path, model)` — transcribe any audio file
- `voice_to_wiki(audio_path, category)` — full pipeline: record → transcribe → wiki
- `get_voice_status()` — check which backend is configured

Requires: `whisper.cpp` binary OR `OPENAI_API_KEY` env var.

### 3.5g — Security Review ✅

**External agent**: Completed 2026-05-13
**Report**: `docs/SECURITY_REVIEW.md`

Key findings:
| Severity | Issue | Status |
|----------|-------|--------|
| HIGH | SSRF in `fetch_url` — no URL validation | Fixed: scheme + host validation |
| MEDIUM | Missing atomic writes in background_tasks | Fixed: atomic writes in place |
| LOW | Empty env var fallback | Known limitation, documented |

Path traversal protection confirmed correct in `wiki.py`. No hardcoded secrets.

### 3.5h — Phase 4 API Design ✅

**External agent**: Completed 2026-05-13
**Report**: `docs/PHASE4_API_DESIGN.md`

REST API design for Next.js web UI:
- 10 route groups: pages, search, graph, citations, quality, tasks, calendar, daemon, ingest, llm
- FastAPI adapter layer over existing Python modules
- API key auth (`X-API-Key`), offset pagination, response envelope pattern
- WebSocket for real-time updates, polling fallback
- Rate limits: 30/60/120 req/min by operation tier

## Test Summary

| Module | Tests | Status |
|--------|-------|--------|
| test_cli.py | 12 | ✅ |
| test_url_tools.py | 7 | ✅ |
| test_contradiction.py | 11 | ✅ |
| All existing | 175 | ✅ |
| **Total** | **205** | **✅** |

## Files Added/Changed

### Added
- `src/cli.py` — 389 lines (CLI tool)
- `src/tools/url_tools.py` — 224 lines (URL fetch + paste)
- `src/contradiction.py` — 224 lines (contradiction detection)
- `src/concept_distillation.py` — 207 lines (concept distillation)
- `src/slide_gen.py` — 146 lines (Marp generation)
- `src/voice_capture.py` — 273 lines (voice infrastructure)
- `src/tools/url_tools.py` — updated (html2text dependency)
- `tests/test_cli.py` — 12 tests
- `tests/test_url_tools.py` — 7 tests
- `tests/test_contradiction.py` — 11 tests
- `docs/PHASE4_API_DESIGN.md` — API design document
- `docs/SECURITY_REVIEW.md` — Security review report

### Modified
- `src/server.py` — added slide/voice tool registration
- `src/tools/daemon_tools.py` — added contradiction + distillation MCP tools
- `pyproject.toml` — added `wiki` CLI entry point, `html2text` dependency

## Verification Commands

```bash
# Run all tests
cd mcp-server && source .venv/bin/activate && python -m pytest -q

# Ruff lint
cd mcp-server && source .venv/bin/activate && ruff check src/

# CLI help
cd mcp-server && source .venv/bin/activate && wiki --help

# Health check
cd mcp-server && source .venv/bin/activate && wiki status --wiki ../wiki

# Detect contradictions
cd mcp-server && python -c "from src.contradiction import ContradictionDetector; ..."

# Generate slides
cd mcp-server && source .venv/bin/activate && wiki slides my-page-id --wiki ../wiki

# Test voice status
cd mcp-server && source .venv/bin/activate && python -c \
  "from src.voice_capture import VoiceCapture; \
   vc = VoiceCapture('../wiki'); print(vc._has_whisper_binary())"
```

## Next Steps (Phase 4)

1. **Next.js Web UI** — implement the REST API from PHASE4_API_DESIGN.md
2. **Voice UI** — build push-to-talk interface on top of voice_capture.py
3. **Obsidian plugin** — configure Marp plugin in Obsidian for slide preview
4. **Docker** — create Dockerfile for production MCP server deployment