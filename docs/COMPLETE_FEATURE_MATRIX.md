# Complete Feature Matrix

Every feature planned for Memex, mapped to phases, with rationale for inclusion.

| # | Feature | Source | Phase | Priority | Effort | Rationale |
|---|---------|--------|-------|----------|--------|-----------|
| A1 | Structured markdown wiki | Karpathy core | 0 | P0 | M | Core pattern — wiki is the persistent artifact |
| A2 | Three operations: Ingest, Query, Lint | Karpathy core | 0 | P0 | L | Core LLM Wiki operations |
| A3 | index.md — content-oriented catalog | Karpathy core | 0 | P0 | S | LLM reads index first, drills into pages |
| A4 | log.md — chronological append-only | Karpathy core | 0 | P0 | S | grep "^## \[" log.md parseable history |
| A5 | Schema document (CLAUDE.md) | Karpathy core | 0 | P0 | M | Makes LLM a disciplined maintainer |
| A6 | Source ingest flow (discuss → summarize → index → cross-ref → log) | Karpathy core | 0 | P0 | L | Single source touches 10-15 pages |
| A7 | Query with citations | Karpathy core | 0 | P0 | M | Answers cite sources |
| A8 | File good answers back as new wiki pages | Karpathy core | 0 | P0 | S | Knowledge compounds from queries too |
| A9 | Lint: contradictions, stale claims, orphans, gaps | Karpathy core | 0 | P1 | M | Health check keeps wiki trustworthy |
| A10 | Batch ingest (many sources at once) | Karpathy core | 1 | P2 | M | For bulk imports |
| B1 | Full directory tree for 9 use cases | Karpathy examples | 0 | P0 | L | Complete structure from day one |
| B2 | YAML frontmatter on all pages | Karpathy tips | 0 | P0 | M | Dataview queries, tag filtering |
| B3 | Page templates for each content type | Karpathy tips | 0 | P0 | M | LLM fills templates with content |
| B4 | Tags taxonomy (domain:, topic:, type:, project:) | Community (DevGuyRash) | 0 | P1 | S | Consistent tagging for search |
| B5 | Wikilink syntax (Obsidian-compatible) | Karpathy tips | 0 | P0 | S | Graph view, auto-backlinks |
| B6 | Cross-reference graph (bidirectional) | Karpathy core | 0 | P1 | M | References materialized as links |
| B7 | status lifecycle (draft→in-progress→reviewed→final→archived) | Community (WikiLoom) | 0 | P2 | S | Content maturity tracking |
| B8 | Obsidian Web Clipper → _raw-sources | Karpathy tips | 0 | P1 | None | Browser extension setup |
| B9 | Download images locally (Ctrl+Shift+D) | Karpathy tips | 0 | P2 | None | Obsidian config |
| B10 | Attachment folder: _raw-sources/assets/ | Karpathy tips | 0 | P2 | None | Obsidian config |
| B11 | Graph view — see shape of wiki | Karpathy tips | 0 | P1 | None | Built into Obsidian |
| B12 | Marp plugin for slide decks | Karpathy tips | 1 | P3 | S | Generate presentations from wiki |
| B13 | Dataview plugin — dynamic tables from frontmatter | Karpathy tips | 1 | P2 | S | Auto-aggregate wiki data |
| B14 | Obsidian Git plugin — auto-commit | Karpathy tips | 1 | P2 | None | Implicit version control |
| B15 | Templater plugin — auto-fill templates | Karpathy tips | 1 | P2 | None | Structured note creation |
| C1 | Intent classification (task/idea/event/note) | Atul's spec | 0 | P0 | L | Core organizer intelligence |
| C2 | Content → correct wiki location routing | Atul's spec | 0 | P0 | L | Maps intent to directory |
| C3 | Merge and update existing entries (no duplicates) | Atul's spec | 0 | P1 | L | Knowledge enriches not duplicates |
| C4 | Auto-tag extraction from content | Atul's spec | 0 | P1 | M | Tags from named entities |
| C5 | Cross-reference scanning + bidirectional links | Karpathy core | 0 | P1 | M | Maintains graph integrity |
| C6 | Deterministic code for structure, LLM for judgment | Community (WikiLoom) | 0 | P1 | L | Prevents LLM wiki corruption |
| C7 | Human edit protection (markers/git conventions) | Community (WikiLoom, TheKnowledge) | 1 | P2 | S | `<!-- wikiloom:auto -->` markers |
| C8 | Multi-agent coordination (agent registry, rev: tracking) | Community (AEVYRA) | 2 | P3 | M | Multiple AIs writing to same wiki |
| D1 | Every claim requires [[sources/]] link | Community (TheKnowledge) | 2 | P2 | L | Citation grounding prevents BS |
| D2 | Source link must resolve to ingested file | Community (TheKnowledge) | 2 | P2 | M | Validator rejects halluciations |
| D3 | Span anchors (#p7, #para3) to exact position | Community (TheKnowledge) | 2 | P3 | M | Traceable to exact source text |
| D4 | Bidirectional source ↔ wiki backlinks | Community (TheKnowledge) | 2 | P2 | M | Source shows what pages cite it |
| D5 | Confabulation validator on write | Community (TheKnowledge) | 2 | P2 | M | Reject writes with fake source refs |
| E1 | Markdown pages (standard output) | Karpathy core | 0 | P0 | S | Default format |
| E2 | Comparison tables | Karpathy query | 1 | P2 | S | For competitive analysis |
| E3 | Slide decks via Marp | Karpathy tips | 1 | P3 | S | Presentations from wiki content |
| E4 | Charts via matplotlib/plotly | Karpathy query | 1 | P3 | S | Data visualizations |
| E5 | Canvas / visual diagrams | Karpathy query | 2 | P3 | M | Excalidraw integration |
| E6 | File back good answers as wiki pages | Karpathy query | 0 | P0 | S | Queries compound knowledge |
| F1 | qmd — hybrid BM25 + vector + re-ranking search | Karpathy CLI | 2 | P2 | M | Local, on-device markdown search |
| F2 | wiki search <query> CLI | Karpathy CLI | 2 | P2 | M | Command-line search |
| F3 | wiki ingest <source-path> CLI | Karpathy CLI | 1 | P2 | M | CLI source ingestion |
| F4 | wiki lint CLI | Karpathy CLI | 1 | P2 | S | CLI health check |
| F5 | wiki index CLI (rebuild from directory) | Karpathy CLI | 1 | P2 | S | Regenerate index.md |
| F6 | wiki status CLI | Karpathy CLI | 1 | P2 | S | Wiki overview |
| F7 | wiki skill CLI (print agent guide) | Community (llmwiki-cli) | 1 | P3 | S | Onboard new LLM agents |
| F8 | Git backend with auto-commit | Karpathy tips | 1 | P2 | S | Version control via git |
| F9 | Interactive graph visualization | Community (Link, WeKnora) | 2 | P3 | L | d3-force or Obsidian graph built-in |
| F10 | Naive search script (pre-qmd vibe code) | Karpathy CLI | 1 | P3 | S | Simple grep-based search |
| G1 | Obsidian Web Clipper setup | Karpathy tips | 0 | P1 | None | Browser extension |
| G2 | Image download hotkey setup | Karpathy tips | 0 | P2 | None | Obsidian config |
| G3 | Graph view usage | Karpathy tips | 0 | P1 | None | Built into Obsidian |
| G4 | Marp plugin config | Karpathy tips | 1 | P3 | None | Obsidian plugin |
| G5 | Dataview plugin config | Karpathy tips | 1 | P2 | None | Obsidian plugin |
| G6 | Obsidian Git plugin config | Karpathy tips | 1 | P2 | None | Obsidian plugin |
| G7 | Templater plugin config | Karpathy tips | 1 | P2 | None | Obsidian plugin |
| G8 | Local REST API plugin (port 27124) | Community (claude-obsidian) | 2 | P3 | None | Backend API integration |
| H1 | get_summary() MCP tool | Atul's spec | 0 | P0 | M | Core AI context tool |
| H2 | get_section(section_name) MCP tool | Atul's spec | 0 | P0 | M | Core AI context tool |
| H3 | get_wiki_index() MCP tool | Atul's spec | 0 | P1 | S | LLM navigation starting point |
| H4 | list_categories() MCP tool | Atul's spec | 0 | P1 | S | Discover available sections |
| H5 | add_entry(content, category) MCP tool | Atul's spec | 0 | P0 | L | Core write operation |
| H6 | search_wiki(query) MCP tool | Atul's spec | 2 | P2 | L | Semantic + keyword search |
| H7 | get_today_tasks() MCP tool | Atul's spec | 1 | P1 | M | Task extraction from wiki |
| H8 | get_recent_activity(days) MCP tool | Atul's spec | 1 | P2 | S | Recent changes feed |
| H9 | add_source(content, type) MCP tool | Atul's spec | 1 | P2 | M | Raw source ingestion |
| H10 | lint_wiki() MCP tool | Karpathy lint | 1 | P2 | M | Structural + LLM health check |
| H11 | get_context(topic) MCP tool | Community (Link) | 2 | P3 | M | Page + graph neighborhood |
| H12 | get_graph(query) MCP tool | Community (Link, WeKnora) | 3 | P4 | L | Knowledge graph subgraph query |
| H13 | Works with Claude Desktop/Code, Cursor, ChatGPT, Kimi | Atul's spec | 0 | P0 | M | Universal AI access via MCP |
| H14 | In-memory inverted token index (O(1) search) | Community (Link) | 3 | P3 | M | Scale: no index.md bottleneck |
| H15 | Hot cache (wiki/hot.md updated at session end) | Community (claude-obsidian) | 1 | P2 | S | Cross-session context persistence |
| I1 | Voice recording UI | Atul's spec | 1 | P1 | L | Primary capture method |
| I2 | Local Whisper transcription (whisper.cpp) | Atul's spec | 1 | P0 | M | Privacy-first, offline |
| I3 | Optional OpenAI Whisper API | Atul's spec | 1 | P3 | S | Higher accuracy option |
| I4 | Audio → Whisper → text → MCP add_entry pipeline | Atul's spec | 1 | P1 | L | End-to-end voice capture |
| I5 | Push-to-talk mode | Atul's spec | 1 | P2 | M | Quick capture UX |
| I6 | Voice-to-wiki under 5 seconds | Atul's spec | 1 | P2 | M | Fast capture constraint |
| I7 | Speaker diarization | Atul's spec | 2 | P4 | M | Who said what in meetings |
| J1 | Text input (always visible) | Atul's spec | 0 | P0 | M | Fallback capture method |
| J2 | URL pasting support | Atul's spec | 1 | P2 | S | Quick source saving |
| J3 | Quote/note pasting support | Atul's spec | 0 | P1 | S | Quick capture |
| K1 | Deadline extraction from entries | Atul's spec | 1 | P1 | M | NLP date parsing |
| K2 | Reminder creation on task storage | Atul's spec | 1 | P2 | M | Task reminders |
| K3 | Daily digest (summary of what's due today) | Atul's spec | 1 | P1 | M | Morning summary |
| K4 | Query interface ("what do I have to do today?") | Atul's spec | 1 | P1 | M | Task querying |
| K5 | node-cron / Python scheduler | Atul's spec | 1 | P2 | S | Timed execution |
| K6 | Calendar integration (optional) | Atul's spec | 3 | P4 | L | Google Calendar sync |
| L1 | All data local by default | Atul's spec | 0 | P0 | By design | Privacy constraint |
| L2 | Plain markdown (human-readable) | Atul's spec | 0 | P0 | By design | Portability constraint |
| L3 | Git-tracked (version history) | Karpathy tips | 0 | P1 | By design | Free version control |
| L4 | No cloud by default | Atul's spec | 0 | P0 | By design | Privacy constraint |
| L5 | Optional Claude API | Atul's spec | 0 | P2 | Config | Primary LLM |
| L6 | Optional Ollama (local LLM) | Atul's spec | 2 | P2 | L | Local fallback |
| L7 | On-device embeddings (all-MiniLM-L6-v2) | Atul's spec | 2 | P2 | M | Privacy-preserving search |
| L8 | Zero telemetry | Atul's spec | 0 | P0 | By design | Privacy constraint |
| L9 | Audit trail (append-only, cost tracking) | Community (Synthadoc) | 2 | P3 | M | Cost and operation visibility |
| M1 | Claude API support | Atul's spec | 0 | P0 | Config | Primary LLM provider |
| M2 | Ollama support | Atul's spec | 2 | P2 | M | Local model integration |
| M3 | OpenAI API support | Atul's spec | 2 | P3 | S | Alternative cloud provider |
| M4 | Different models per operation (Haiku=lint, Sonnet=synthesis) | Community (Synthadoc) | 3 | P3 | M | Cost optimization |
| M5 | Config file (provider, model, API keys) | Atul's spec | 0 | P1 | S | YAML/TOML config |
| M6 | Hot-swap between providers | Community (Synthadoc) | 3 | P3 | M | Config change only |
| N1 | Quality gate before wiki entry | Community (origin, TheKnowledge) | 3 | P3 | M | Filter noise at the door |
| N2 | Audit trail (ingest, change, cost, timestamp) | Community (Synthadoc) | 2 | P3 | M | Complete operation history |
| N3 | Component validation (citations, links, frontmatter) | Atul's spec | 1 | P2 | M | Schema enforcement |
| N4 | Wiki health score | Community | 2 | P3 | S | Aggregate health metric |
| N5 | rev: version tracking on pages | Community (AEVYRA) | 1 | P2 | S | Change tracking |
| O1 | Plain text / markdown source support | Atul's spec | 0 | P0 | S | Basic format |
| O2 | PDF source support | Atul's spec | 1 | P2 | M | Academic papers, reports |
| O3 | DOCX (Word) support | Community (TheKnowledge) | 2 | P3 | M | Meeting notes, documents |
| O4 | PPTX (PowerPoint) support | Community (TheKnowledge) | 2 | P3 | S | Presentation extraction |
| O5 | XLSX (Excel) support | Community (TheKnowledge) | 3 | P4 | S | Data file extraction |
| O6 | Image support (Claude Vision / OCR) | Community (TheKnowledge) | 2 | P3 | M | Screenshots, diagrams |
| O7 | Web URL support (fetch → markdown) | Karpathy core | 1 | P2 | M | Web articles as sources |
| O8 | YouTube transcript support | Community (TheKnowledge) | 2 | P3 | M | Video content ingestion |
| O9 | Podcast audio support (transcribe → text) | Atul's spec | 2 | P4 | M | Podcast notes |
| O10 | Slack export support | Atul's spec | 2 | P3 | M | Team chat history |
| O11 | Componentized skill folders for formats | Community (Synthadoc) | 3 | P4 | L | SKILL.md manifest per format |
| P1 | Entity extraction on session end | Community (origin) | 2 | P3 | M | Background knowledge building |
| P2 | Dedup detection between sessions | Community (origin) | 2 | P3 | M | Prevent duplicate knowledge |
| P3 | Contradiction detection on idle/daily triggers | Community (origin) | 3 | P4 | M | Quality maintenance |
| P4 | Concept distillation (new entities from patterns) | Community (origin) | 3 | P4 | L | Knowledge synthesis |
| P5 | Knowledge compounds between sessions | Community (origin) | 2 | P3 | M | Core value proposition |

## Summary

| Phase | Features | Token Savings | Key Goal |
|-------|----------|---------------|----------|
| **Phase 0** | 40+ features | 60-80% reduction | Core LLM Wiki working with MCP |
| **Phase 1** | 25+ features | Additional 10-20% | Voice, tasks, CLI tools, source formats |
| **Phase 2** | 20+ features | Additional 5-10% | Search, citations, daemon, graph, audit |
| **Phase 3** | 10+ features | Marginal | Polish, advanced features, optimization |
| **Phase 4+** | 5+ features | N/A | Web UI, calendar integration |

**Total: ~100 planned features**