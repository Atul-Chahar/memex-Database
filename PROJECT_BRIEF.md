# Project Brief: Memex — Personal AI Knowledge OS

A self-owned, privacy-first, voice-first knowledge management system that implements
[Andrej Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
and extends it with AI-aware tooling for power users.

## Who This Is For

**Atul Chahar** — CS undergraduate, Founder & CEO of EliteFolks, active open-source
contributor, and hackathon builder. He juggles startup work, college assignments,
open-source contributions, hackathon events, project ideas, and personal goals
all at once.

## What Memex Is

A **Personal AI Knowledge OS** — a personal data layer for the AI era. It:

1. Captures everything (ideas, tasks, assignments, reminders, projects) via voice
   memos or text
2. Automatically organizes and stores everything in a structured, compounding
   markdown wiki following the Karpathy LLM Wiki pattern
3. Exposes that wiki to any LLM or AI agent via MCP — Claude, ChatGPT, Cursor,
   local LLMs, Claude Code
4. Dramatically reduces token usage for AI coding agents by providing
   pre-compiled context instead of raw file reads
5. Is fully owned by the user — plain markdown files, no vendor lock-in

> **Vanavnevar Bush's Memex (1945)**: A personal, curated knowledge store with
> associative trails between documents. The LLM handles the maintenance Bush
> couldn't solve.

## Core Problems Solved

| Problem | Without Memex | With Memex |
|---------|---------------|------------|
| **Context loss across AI tools** | Re-explain yourself to every AI | One `get_summary()` tells any AI everything |
| **Shallow AI memory** | Small conversation snippets | Deep, structured, compounding knowledge |
| **Scattered brain dumps** | Ideas lost in random files/apps | Everything filed, tagged, cross-referenced |
| **No data ownership** | Each AI vendor owns your data | Your markdown files, your machine |
| **Token waste in coding sessions** | Claude Code reads 20-50 files per session | One `get_section()` replaces 10+ reads |
| **Knowledge degradation** | LLMs re-derive context each time | Knowledge compiled once, kept current |

## Architecture (Three Layers)

Inspired directly by Karpathy's LLM Wiki:

```
┌─────────────────────────────────────────────┐
│  1. RAW SOURCES (_raw-sources/)             │
│     Immutable originals: PDFs, audio,        │
│     web clippings, Slack exports, images     │
│     The LLM reads from but never modifies    │
├─────────────────────────────────────────────┤
│  2. THE WIKI (wiki/)                        │
│     LLM-generated markdown: summaries,       │
│     entity pages, concept pages,             │
│     comparisons, synthesis                   │
│     The LLM owns this layer entirely         │
├─────────────────────────────────────────────┤
│  3. THE SCHEMA (CLAUDE.md, AGENTS.md)        │
│     Conventions, workflows, page formats,    │
│     directory structure rules                │
│     Makes the LLM a disciplined maintainer   │
└─────────────────────────────────────────────┘
```

## Complete Feature List

### A. Karpathy LLM Wiki Pattern (Core)

| Feature | Status | Phase |
|---------|--------|-------|
| Structured markdown wiki | Planned | 0 |
| Three operations: Ingest, Query, Lint | Planned | 0 |
| index.md — content-oriented catalog | Planned | 0 |
| log.md — chronological append-only record | Planned | 0 |
| Schema document (CLAUDE.md / AGENTS.md) | Planned | 0 |
| Source ingest → discuss → summarize → update index → cross-ref → log | Planned | 0 |
| Query with citations, file back good answers | Planned | 0 |
| Lint: contradictions, stale claims, orphans, missing cross-refs | Planned | 0 |
| Batch ingest (many sources at once) | Planned | 1 |
| Web Clipper → _raw-sources pipeline | Planned | 1 |

### B. Wiki Structure & Templates

| Feature | Status | Phase |
|---------|--------|-------|
| Full directory tree for all 9 use cases | Planned | 0 |
| YAML frontmatter on all pages (tags, dates, status, cross-refs) | Planned | 0 |
| Page templates for each content type | Planned | 0 |
| Tags taxonomy (domain:, topic:, type:, project:, etc.) | Planned | 0 |
| Wikilink syntax (Obsidian-compatible) | Planned | 0 |
| Cross-reference graph (bidirectional backlinks) | Planned | 0 |
| `status` lifecycle: draft → in-progress → reviewed → final → archived | Planned | 0 |
| Personal use case (journal, goals, health, psychology, learning log) | Planned | 0 |
| Research use case (active threads, paper notes, literature map, thesis) | Planned | 0 |
| Book reading use case (chapters, characters, themes, plot threads) | Planned | 0 |
| Business/team use case (meetings, transcripts, customers, Slack) | Planned | 0 |
| Competitive analysis use case (profiles, feature matrices) | Planned | 0 |
| Due diligence use case (frameworks, target analysis) | Planned | 0 |
| Trip planning use case (itineraries, bookings, notes) | Planned | 0 |
| Course notes use case (lectures, assignments, deadlines) | Planned | 0 |
| Hobby deep-dives use case (techniques, gear, projects) | Planned | 0 |
| Atul-specific: EliteFolks startup workspace | Planned | 0 |
| Atul-specific: College assignments & deadlines | Planned | 0 |
| Atul-specific: Open-source contribution tracker | Planned | 0 |
| Atul-specific: Hackathon events & projects | Planned | 0 |

### C. AI Organizer Agent

| Feature | Status | Phase |
|---------|--------|-------|
| Intent classification: Is this a task? An idea? An event? A note? | Planned | 0 |
| Content → correct wiki location routing | Planned | 0 |
| Merge and update existing entries (no duplicates) | Planned | 0 |
| Auto-tag extraction from content | Planned | 0 |
| Cross-reference scanning and bidirectional link updates | Planned | 0 |
| Deterministic code for structure, LLM for content judgments | Planned | 0 |
| Human edit protection (markers / git conventions) | Planned | 1 |
| Multi-agent coordination (agent registry, rev: tracking) | Planned | 2

### D. Source-to-Claim Citation System

| Feature | Status | Phase |
|---------|--------|-------|
| Every claim requires `[[sources/]]` link | Planned | 2 |
| Source link must resolve to ingested source file | Planned | 2 |
| Span anchors (#p7, #para3) to exact source position | Planned | 2 |
| Bidirectional backlinks from source to wiki pages | Planned | 2 |
| Validator rejects confabulated (hallucinated) source references | Planned | 2 |

### E. Output Format Diversity

| Feature | Status | Phase |
|---------|--------|-------|
| Markdown pages (standard) | Planned | 0 |
| Comparison tables | Planned | 1 |
| Slide decks via Marp (Obsidian plugin) | Planned | 1 |
| Charts via matplotlib/plotly | Planned | 1 |
| Canvas / visualizations | Planned | 2 |
| File back good answers as new wiki pages | Planned | 0 |

### F. CLI Tools

| Feature | Status | Phase |
|---------|--------|-------|
| Search engine — hybrid BM25 + vector + LLM re-ranking (qmd) | Planned | 2 |
| `wiki search <query>` CLI command | Planned | 2 |
| `wiki ingest <source-path>` CLI command | Planned | 1 |
| `wiki lint` CLI command | Planned | 1 |
| `wiki index` — rebuild index.md from directory walk | Planned | 1 |
| `wiki status` — wiki health overview | Planned | 1 |
| `wiki skill` — print agent skill guide | Planned | 1 |
| Git backend — auto-commit and push to remote | Planned | 1 |
| Interactive graph visualization (d3-force or Obsidian graph) | Planned | 2 |
| Naive search script (vibe-coded, pre-qmd) | Planned | 1 |

### G. Obsidian Integration (Tips & Tricks)

| Feature | Status | Phase |
|---------|--------|-------|
| Obsidian Web Clipper → _raw-sources/ | Setup | 0 |
| Download images locally (Hotkey: Ctrl+Shift+D) | Setup | 0 |
| Attachment folder: `_raw-sources/assets/` | Setup | 0 |
| Graph view — see shape of wiki, hubs, orphans | Setup | 0 |
| Marp plugin for slide deck generation | Setup | 1 |
| Dataview plugin — dynamic tables/lists from frontmatter | Setup | 1 |
| Obsidian Git plugin — auto-commit every 15 min | Setup | 1 |
| Templater plugin — auto-fill templates | Setup | 1 |
| Local REST API plugin (port 27124) — backend integration | Setup | 2 |

### H. MCP Server (Universal AI Access)

| Feature | Status | Phase |
|---------|--------|-------|
| get_summary() — returns meta/summary.md | Planned | 0 |
| get_section(section_name) — returns specific wiki section | Planned | 0 |
| get_wiki_index() — returns master index | Planned | 0 |
| search_wiki(query) — semantic search with vector + keyword | Planned | 2 |
| get_today_tasks() — tasks/reminders due today | Planned | 1 |
| add_entry(content, category) — add via organizer agent | Planned | 0 |
| get_recent_activity(days) — recent changes | Planned | 1 |
| list_categories() — available wiki sections | Planned | 0 |
| add_source(content, type) — add raw source | Planned | 1 |
| lint_wiki() — structural health checks + optional LLM analysis | Planned | 1 |
| get_context(topic) — page + full graph neighborhood | Planned | 2 |
| get_graph(query) — knowledge graph subgraph | Planned | 3 |
| Works with Claude Code, Claude Desktop, Cursor, ChatGPT, Kimi | Planned | 0 |
| In-memory inverted token index for O(1) search at scale | Planned | 3 |
| Hot cache pattern (wiki/hot.md updated at session end) | Planned | 1 |

### I. Voice Capture

| Feature | Status | Phase |
|---------|--------|-------|
| Voice recording UI (Obsidian plugin or standalone) | Planned | 1 |
| Local Whisper transcription (whisper.cpp / faster-whisper) | Planned | 1 |
| Optional OpenAI Whisper API (for higher accuracy) | Planned | 1 |
| Pipeline: audio → Whisper → text → MCP add_entry → wiki | Planned | 1 |
| Push-to-talk mode | Planned | 1 |
| Voice-to-wiki under 5 seconds (privacy-preserving) | Planned | 1 |
| Speaker diarization (identify who said what) | Planned | 2 |

### H. Text Input (Fallback)

| Feature | Status | Phase |
|---------|--------|-------|
| Quick capture text input (always visible) | Planned | 0 |
| Same pipeline as voice (text → classify → wiki) | Planned | 0 |
| Support for pasting URLs, quotes, raw notes | Planned | 0 |

### J. Task & Reminder Engine

| Feature | Status | Phase |
|---------|--------|-------|
| Deadline extraction from entries ("due Friday", "assignment due May 2") | Planned | 1 |
| Reminder creation on task storage | Planned | 1 |
| Daily digest: summary of what's due today | Planned | 1 |
| Query interface: "what do I have to do today?" | Planned | 1 |
| node-cron / Python scheduler for timed digests | Planned | 1 |
| Calendar integration (optional) | Planned | 3 |

### K. Privacy & Ownership

| Feature | Status | Phase |
|---------|--------|-------|
| All wiki files on local machine | By design | 0 |
| Plain markdown files — human-readable, portable | By design | 0 |
| Git-tracked — version history, backup, portability | By design | 0 |
| No data sent to company servers unless cloud API configured | By design | 0 |
| Optional cloud LLM (Claude API, OpenAI API) | Planned | 0 |
| Optional local LLM (Ollama, LM Studio, llama.cpp) | Planned | 2 |
| On-device embeddings for search (all-MiniLM-L6-v2 or sqlite-vec) | Planned | 2 |
| Local Whisper for transcription | Planned | 1 |
| Zero telemetry | By design | 0 |
| Audit trail — append-only record with cost tracking | Planned | 2 |

### L. Multi-LLM Support

| Feature | Status | Phase |
|---------|--------|-------|
| Claude API (primary, for organizer agent) | Planned | 0 |
| Ollama integration (local models) | Planned | 2 |
| OpenAI API (optional) | Planned | 2 |
| Different models for different operations (Haiku for lint, Sonnet for synthesis) | Planned | 3 |
| Config file for provider, model, API keys | Planned | 0 |
| Hot-swap between providers without code changes | Planned | 3 |

### M. Quality & Audit

| Feature | Status | Phase |
|---------|--------|-------|
| Quality gate before wiki entry (optional filter) | Planned | 3 |
| Audit trail: what was ingested, what changed, token costs, timestamps | Planned | 2 |
| Component validation: citations, links, frontmatter | Planned | 1 |
| Wiki health score | Planned | 2 |
| `rev:` version tracking on pages | Planned | 1 |

### N. Source Format Support

| Feature | Status | Phase |
|---------|--------|-------|
| Plain text / markdown | Planned | 0 |
| PDF documents | Planned | 1 |
| DOCX (Word) | Planned | 2 |
| PPTX (PowerPoint) | Planned | 2 |
| XLSX (Excel) | Planned | 3 |
| Images (via Claude Vision / OCR) | Planned | 2 |
| Web URLs (fetch → markdown) | Planned | 1 |
| YouTube transcripts | Planned | 2 |
| Podcast audio (transcribe → text) | Planned | 2 |
| Slack exports | Planned | 2 |
| Componentized skill folders for formats | Planned | 3 |

### O. Background Processing

| Feature | Status | Phase |
|---------|--------|-------|
| Entity extraction on session end | Planned | 2 |
| Dedup detection between sessions | Planned | 2 |
| Contradiction detection on idle/daily triggers | Planned | 3 |
| Concept distillation (new entities from patterns) | Planned | 3 |
| Knowledge compounds between sessions, not just during | Planned | 2 |

## All Supported Use Cases

| Use Case | Wiki Directory | Templates |
|----------|---------------|-----------|
| Personal journal | `wiki/personal/journal/` | daily-log |
| Goals & OKRs | `wiki/personal/goals/` | goal |
| Health tracking | `wiki/personal/health/` | health-log |
| Psychology / self-improvement | `wiki/personal/psychology/` | reflection |
| Learning log (articles, podcasts) | `wiki/personal/learning-log/` | learning-entry |
| Research (papers, thesis) | `wiki/research/` | paper, research-thread |
| Reading a book | `wiki/books/shelf/<book>/` | book, chapter |
| Business / startup | `wiki/business/elitefolks/` | meeting, customer, transcript |
| Competitive analysis | `wiki/competitive-analysis/` | competitor |
| Due diligence | `wiki/due-diligence/` | dd-target |
| Trip planning | `wiki/travel/trips/<trip>/` | trip |
| Course notes | `wiki/learning/college/` | lecture, assignment |
| Hobby deep-dives | `wiki/hobbies/<hobby>/` | hobby-exploration |
| Projects & ideas | `wiki/projects/` | project, idea |
| People / contacts | `wiki/people/` | person |

## Tech Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Wiki UI | Obsidian | Best-in-class markdown wiki, graph view, plugins |
| Wiki storage | Plain markdown files (git-tracked) | Portable, human-readable, no lock-in |
| MCP Server | Python (FastMCP 3.0) | Rich AI/ML ecosystem, FastEmbed, async |
| AI Organizer | Claude API (claude-sonnet-4) — primary | Best at structured content organization |
| Voice transcription | whisper.cpp (local) | Privacy-first, offline capable |
| Semantic search | LanceDB or sqlite-vec (embedded) | On-device, no server required |
| CLI tools | Node.js / Python | qmd for search, custom scripts |
| Local LLM | Ollama | Configurable fallback for cloud API |
| Task engine | Python scheduler / node-cron | Daily digests, deadline extraction |
| Future web UI | Next.js + React + Tailwind (Phase 4+) | Beautiful aesthetic, latest tech |

## Non-Negotiables

1. **Privacy first** — nothing leaves the machine by default
2. **Plain markdown** — wiki must always be human-readable and portable
3. **No vendor lock-in** — must work with any LLM via MCP
4. **Fast capture** — voice-to-wiki under 5 seconds
5. **MCP compatibility** — must work as MCP server for any agent
6. **Git versioned** — every change tracked, every file portable
7. **Obsidian-compatible** — wikilinks, frontmatter, graph view compatible
8. **Token efficient** — pre-compiled context replaces raw file reads

## What Success Looks Like

Atul opens Claude Code. Without typing a single word of context, Claude Code
already knows — through Memex's MCP server — what projects he's working on,
what ideas are pending, what tasks are due today, and the full history of
decisions on each project. He says "work on the EliteFolks battle feature"
and Claude Code already has everything it needs. Token waste is down 60-80%.
Context never has to be re-explained.

**That is the goal.**