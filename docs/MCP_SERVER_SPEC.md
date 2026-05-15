# MCP Server Specification — Personal AI Knowledge OS

## Overview

The MCP server is the bridge between the local markdown wiki and any MCP-compatible AI agent (Claude Code, Claude Desktop, Cursor, Continue, etc.). It uses `@modelcontextprotocol/sdk` over stdio transport and exposes 10 tools for reading, searching, writing, and maintaining the wiki.

### Server Identity

```json
{
  "name": "knowledge-os",
  "version": "1.0.0",
  "description": "Personal AI Knowledge OS — structured markdown wiki with semantic search"
}
```

---

## Configuration (`config.yaml`)

Placed at `~/.knowledge-os/config.yaml`. Read once at startup, watched for changes at runtime (SIGHUP-style reload).

```yaml
wiki:
  root_path: /home/omarchy/wiki           # Wiki directory root
  sources_path: /home/omarchy/sources     # Raw source documents (immutable)
  index_file: meta/index.md               # Relative to root_path
  summary_file: meta/summary.md           # Relative to root_path

llm:
  provider: anthropic                     # anthropic | openai | ollama
  model: claude-sonnet-4-20250514        # provider-specific model ID
  api_key: ${ANTHROPIC_API_KEY}          # Env-var interpolation supported
  base_url: null                          # Override for proxies / ollama

# For Ollama:
# llm:
#   provider: ollama
#   model: llama3.1:8b
#   base_url: http://localhost:11434/v1
#   api_key: ollama                       # Not used but required by SDKs

vector_store:
  provider: lancedb                       # lancedb | chroma
  db_path: ~/.knowledge-os/vectors        # Where to persist the vector store
  embedding_model: all-MiniLM-L6-v2       # On-device model for embeddings
  # embedding_model: text-embedding-3-small  # API-based alternative
  batch_size: 32                          # Batch size for embedding generation

server:
  port: null                              # Not used for stdio transport
  log_level: info                         # trace | debug | info | warn | error
  log_path: ~/.knowledge-os/logs/server.log
  watch_wiki: true                        # Enable fs.watch for live changes
  watch_debounce_ms: 2000                 # Debounce before re-indexing after file change

tasks:
  enabled: true
  check_interval_minutes: 15              # How often to scan for due tasks internally
```

### Env-var interpolation

Any config value matching `${VARIABLE_NAME}` is resolved from `process.env` at parse time. Falls back to empty string if unset.

---

## Directory Structure (Expected Wiki Layout)

The MCP server expects this layout under `wiki.root_path`. On startup, it validates the structure exists (creates missing dirs with a warning).

```
<wiki.root_path>/
├── meta/
│   ├── index.md          ← Master catalog of all wiki pages
│   ├── summary.md        ← High-level user overview
│   └── log.md            ← Chronological change log
├── ideas/
│   ├── product_ideas.md
│   └── feature_ideas.md
├── projects/
│   ├── elitefolks.md
│   └── pika_forge.md
├── tasks/
│   ├── assignments.md
│   ├── deadlines.md
│   └── reminders.md
├── events/
│   ├── hackathons.md
│   └── college_events.md
├── goals/
│   ├── short_term.md
│   └── long_term.md
├── people/
│   ├── colleagues.md
│   └── mentors.md
├── notes/
│   └── general.md
└── sources/
    └── (immutable raw documents)
```

### Page Format Convention

Every `.md` file follows this schema:

```markdown
---
title: "Product Ideas"
category: ideas
tags: [saas, ai, edu]
updated: 2026-04-29T14:30:00+05:30
source_count: 3
---

## Summary

_Brief 2–3 sentence summary an LLM can read to get context quickly._

## Content

### Idea: AI College Planner
- **Added**: 2026-03-15
- **Status**: exploring
- Details: An app that takes a college curriculum and generates study plans...
- **Source**: sources/voice-memo-2026-03-15.txt

### Idea: Open Source Analytics for Indian Startups
- **Added**: 2026-04-02
- **Status**: researching
- Details: ...
- **Source**: sources/hackernews-thread.md
```

### Semantic Conventions

- **YAML frontmatter** with `title`, `category`, `tags`, `updated`, `source_count`
- **`## Summary`** section — LLM-optimized, always present, kept current
- **`## Content`** section — timestamped entries with `### Entry:` headings
- **`- **Source**:`** bullet — backlinks to raw sources directory
- **`- **Status**:`** bullet — lifecycle tag: `exploring | building | launched | archived`

---

## Tool Specifications

### 1. `get_summary`

**Purpose:** Instantly bootstrap any AI agent with user context — who they are, what they're working on, active projects, current goals.

```
Input:  (none)
Output: string (markdown content of meta/summary.md)
```

| Aspect | Detail |
|---|---|
| Read path | `<wiki.root_path>/meta/summary.md` |
| File missing | Return `"No summary found. Run wiki setup to create one."` |
| Caching | File contents cached in memory with 60s TTL (configurable). Bust on file watch event. |
| Performance | O(1) — single file read, <1ms |

**Output shape:**

```json
{
  "content": [
    { "type": "text", "text": "# Atul Chahar — Overview\n\n..." }
  ]
}
```

---

### 2. `get_section`

**Purpose:** Retrieve a specific wiki page or directory listing by path.

```
Input:
  section_name: string  — e.g. "projects/elitefolks" or "ideas"
  
Output: string (markdown content or directory listing)
```

| Aspect | Detail |
|---|---|
| Path resolution | Resolve `section_name` relative to `<wiki.root_path>` |
| `.md` suffix optional | `"projects/elitefolks"` resolves to `projects/elitefolks.md` if `.md` missing |
| Directory listing | If `section_name` resolves to a directory, return a formatted listing of all `.md` files with their title (extracted from frontmatter) and one-line summary |
| File not found | Return `"Section 'X' not found. Available: ..."` with `list_categories()` output |
| Traversal guard | Reject paths with `..` — return error |
| Caching | File contents cached with TTL, invalidated by file watcher |
| Performance | O(1) file read for single file; O(n) readdir + frontmatter parse for directories |

**Output shape (single file):**

```json
{
  "content": [
    {
      "type": "text",
      "text": "---\ntitle: \"EliteFolks\"\ncategory: projects\n...\n---\n\n## Summary\n..."
    }
  ]
}
```

**Output shape (directory listing):**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Section: projects\n\n## elitefolks.md\n**Title:** EliteFolks\n**Summary:** Gaming social platform for Indian college students...\n**Updated:** 2026-04-28\n**Tags:** gaming, social, flutter\n\n---\n\n## pika_forge.md\n**Title:** PIKA-FORGE\n..."
    }
  ]
}
```

---

### 3. `search_wiki`

**Purpose:** Semantic search over all wiki pages with source citations. Combines vector similarity with keyword fallback.

```
Input:
  query: string            — Natural language search query
  top_k: number (default 5) — Number of results to return
  include_sources: boolean (default false) — Include raw sources in search

Output: array of search result objects with citations
```

| Aspect | Detail |
|---|---|
| Indexing | On startup and on file change: chunk all `.md` files by `##` section, generate embeddings, store in LanceDB |
| Chunking | Split by `## ` heading. Each chunk inherits page-level frontmatter. Chunk ID = `{filepath}#{heading}`. Max chunk size 2000 chars (hard split if exceeded). |
| Embedding | Use `all-MiniLM-L6-v2` via `@xenova/transformers` (runs on-device, no API call). If API-based embedding configured, use that instead. |
| Query flow | 1. Generate embedding for query. 2. ANN search in LanceDB. 3. Return top_k chunks with metadata. 4. If `include_sources`, also search raw sources with same query. |
| Hybrid fallback | If vector store is unavailable (corrupt, not yet built), fall back to BM25 keyword search via `flexsearch` on frontmatter + content. Flag results with `method: "keyword-fallback"`. |
| Cold start | If no index exists, return `"Search index not yet built. Call get_wiki_index() to trigger indexing, or wait for auto-index on next file change."` |
| Citations | Each result includes `file`, `heading`, `snippet` (300 chars around best match), and `updated` date |
| Performance | Embedding generation: ~50ms on CPU for query. LanceDB search: <5ms for 10k vectors. Total: <100ms cold, <20ms warm. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "## Search Results for \"GPU support PIKA-FORGE\" (3 results)\n\n### 1. PIKA-FORGE — GPU Acceleration Plans\n**File:** projects/pika_forge.md  |  **Updated:** 2026-04-28\n**Relevance:** 0.94\n\n> ...adding GPU support via CUDA kernels for the ML inference pipeline. Planning to use torch.compile for JIT optimization...\n\n---\n\n### 2. Feature Ideas — Performance Improvements\n**File:** ideas/feature_ideas.md  |  **Updated:** 2026-04-20\n**Relevance:** 0.78\n...\n\n---\n\n_Method: vector-search | Index: 142 chunks across 23 pages_"
    }
  ]
}
```

**Note:** For structured programmatic use, the search tool can also return `structuredContent` with a JSON array:

```json
{
  "structuredContent": {
    "results": [
      {
        "rank": 1,
        "score": 0.94,
        "file": "projects/pika_forge.md",
        "heading": "GPU Acceleration Plans",
        "snippet": "...adding GPU support via CUDA kernels...",
        "updated": "2026-04-28T10:15:00+05:30",
        "tags": ["ml", "gpu", "infrastructure"]
      }
    ],
    "method": "vector-search",
    "index_stats": { "total_chunks": 142, "total_pages": 23 }
  }
}
```

---

### 4. `get_today_tasks`

**Purpose:** Return all tasks, reminders, and deadlines due today — extracted from task files and any page with dated entries.

```
Input:
  date: string (optional) — ISO date "YYYY-MM-DD", defaults to today

Output: string (formatted task list)
```

| Aspect | Detail |
|---|---|
| Source files | `<wiki.root_path>/tasks/*.md` + scan all pages for `- **Deadline**: YYYY-MM-DD` or `- **Due**: YYYY-MM-DD` patterns |
| Scanning | Parser looks for: (1) Entries under `## Today` or `## <DayOfWeek>` headings. (2) Any bullet with `Deadline:`, `Due:`, `Due Date:` followed by ISO date matching query date. (3) Frontmatter `due: YYYY-MM-DD` |
| Date matching | Match exact date. Also match entries with no date that are within today's heading section. |
| Empty result | Return `"No tasks due today."` |
| Caching | Task parse results cached for 5 minutes. |
| Performance | Scans ~5 task files + regex over all pages. <50ms for 50 pages. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Tasks Due: 2026-04-29\n\n## Assignments\n- **CS-401: Compiler Design Assignment 3** — Due: 2026-04-29 — File: tasks/assignments.md\n  - Implement LL(1) parser for subset of C\n  - _Source: voice-memo-2026-04-25_\n\n## Deadlines\n- **Hackathon Registration: HackIndia** — Due: 2026-04-29 — File: tasks/deadlines.md\n\n## Reminders\n- **Review EliteFolks PR #142** — File: projects/elitefolks.md\n  - Status: pending review\n\n---\n_3 tasks found | Source: tasks/*.md, projects/*.md_"
    }
  ]
}
```

---

### 5. `add_entry`

**Purpose:** Submit new content to the wiki. The MCP server calls the LLM organizer agent to classify intent, determine the right target file, and write/merge the content.

```
Input:
  content: string          — The raw content to add (text, voice transcript, etc.)
  category: string (optional) — Hint for category: "idea" | "task" | "event" | "project" | "note" | "goal" | "person" | null for auto-detect

Output: string (confirmation with where the entry was stored)
```

| Aspect | Detail |
|---|---|
| Processing flow | 1. Receive content. 2. If `category` provided, use as strong hint, skip LLM classification for category. 3. Call LLM organizer (configured provider) with prompt: "Classify this input. What category? Which file? Is this new or merge into existing? Write the markdown entry." 4. LLM returns: target file path, new content block (with timestamp, tags, summary update). 5. Write to target file (append new entry or merge into existing). 6. Update `meta/index.md` if new page created. 7. Append to `meta/log.md`. 8. Return confirmation. |
| LLM prompt | System prompt includes: (a) Full wiki schema with all categories and files. (b) Current `meta/index.md` for context. (c) Instructions: "Always merge into existing pages. Never create duplicates. Add timestamp. Update frontmatter `updated`. Add source backlink." |
| Write safety | Always read the target file fresh before writing (no cached writes). Use atomic write: write to `{filename}.tmp`, then `fs.rename()` to target. |
| LLM unavailable | If LLM API is unreachable, store content in `inbox/unprocessed.md` with timestamp and return `"LLM unavailable. Content saved to inbox/unprocessed.md for later processing."` |
| Category hint | If `category` is provided and valid, skip category classification but still use LLM for content formatting and merge logic. |
| Performance | LLM API call: 1–3s. File write: <5ms. Total: 1–3s. |
| Concurrency | Use write queue — serialize all writes to the same file to avoid race conditions. Queue per-file. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "## Entry Added\n\n**Content:** \"Professor gave us Compiler Design assignment 3, due Friday. Need to implement LL(1) parser.\"\n**Category:** tasks\n**Stored in:** tasks/assignments.md\n**Action:** Appended new entry\n**Summary updated:** Yes\n**Log entry:** 2026-04-29T14:30:00+05:30 | add_entry | tasks/assignments.md\n\n---\n_Use get_section(\"tasks/assignments\") to review._"
    }
  ]
}
```

---

### 6. `get_wiki_index`

**Purpose:** Return the master index of every page in the wiki — a catalog optimized for LLM navigation. On large wikis, this is what the agent reads first before drilling into specific pages.

```
Input:
  refresh: boolean (default false) — Force re-read from disk instead of cache

Output: string (formatted index of all wiki pages)
```

| Aspect | Detail |
|---|---|
| Primary source | `<wiki.root_path>/meta/index.md` — the canonical index maintained by the organizer agent |
| Fallback (stale/incomplete index) | If `index.md` doesn't exist or has no entries, walk the wiki directory and generate a live listing of all `.md` files with frontmatter titles and summaries |
| Format | Each page: `**[Title]** (filepath) | Updated: date | Tags: [...] | Sources: N | Summary: one-liner` |
| Caching | Full index cached in memory for 60s. `refresh=true` bypasses. Cache busted by file watcher on any `.md` change in wiki. |
| Performance | Cached: O(1) <1ms. Refresh: O(n) file reads, ~10ms for 50 pages. |
| LLM optimization | The output is specifically designed for an LLM to parse quickly — consistent format, predictable structure, one line per page. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Wiki Index — 23 pages across 9 categories\n\n## Meta\n| Page | Updated | Summary |\n|---|---|---|\n| [index.md](meta/index.md) | 2026-04-29 | This index |\n| [summary.md](meta/summary.md) | 2026-04-28 | User overview and active projects |\n| [log.md](meta/log.md) | 2026-04-29 | Chronological activity log |\n\n## Projects\n| Page | Updated | Tags | Summary |\n|---|---|---|---|\n| [elitefolks](projects/elitefolks.md) | 2026-04-28 | gaming, social, flutter | Gaming social platform... |\n| [pika_forge](projects/pika_forge.md) | 2026-04-28 | ml, oss, python | ML library... |\n\n## Ideas\n...\n\n---\n_23 pages | Last indexed: 2026-04-29T14:30:00+05:30 | Auto-refreshes on wiki changes_"
    }
  ]
}
```

---

### 7. `get_recent_activity`

**Purpose:** Return recent wiki changes and entries — useful for agents to understand what's been happening without reading the full log.

```
Input:
  days: number (default 7) — How many days back to look

Output: string (formatted recent activity)
```

| Aspect | Detail |
|---|---|
| Source 1 — Log file | Parse `meta/log.md` for entries within the date range. Each entry has format: `## [YYYY-MM-DD HH:MM] type | Description` |
| Source 2 — Frontmatter | Scan all wiki pages for `updated` in frontmatter within the date range. Pages modified recently but possibly without corresponding log entries. |
| Format | Chronological, grouped by day → entries with type (ingest / add_entry / lint / manual), description, affected files |
| Empty window | Return `"No activity in the last N days."` |
| Caching | 5-minute cache |
| Performance | O(n) log parse + frontmatter scan. <20ms for 50 pages and moderate log. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Recent Activity (last 7 days)\n\n## 2026-04-29\n- **[add_entry]** Added Compiler Design assignment to tasks/assignments.md — 14:30\n- **[manual]** Updated EliteFolks project status — 10:15\n\n## 2026-04-28\n- **[ingest]** Processed article: \"Scaling Flutter Apps\" → projects/elitefolks.md, notes/general.md — 22:00\n- **[add_entry]** Added product idea: AI College Planner → ideas/product_ideas.md — 18:30\n- **[lint]** Health check: found 1 stale claim, 2 missing cross-references — 09:00\n\n## 2026-04-27\n- **[ingest]** Processed voice memo → projects/pika_forge.md, tasks/reminders.md — 20:15\n\n---\n_8 entries across 3 days | Source: meta/log.md_"
    }
  ]
}
```

---

### 8. `list_categories`

**Purpose:** Return available wiki categories/sections with metadata — what the wiki contains and how to navigate it.

```
Input:  (none)
Output: string (formatted category tree)
```

| Aspect | Detail |
|---|---|
| Source | Walk `<wiki.root_path>` directory tree (excluding `meta/` and `sources/`). |
| Metadata per category | Directory name, count of `.md` files, list of files with titles |
| Format | Indented tree with file counts. Each `.md` file annotated with title (from frontmatter) and last-updated date. |
| Caching | Cached for 5 minutes or until file watcher detects structural change (new dir, new file). |
| Performance | O(n) readdir tree walk. <5ms for typical wiki. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Wiki Categories\n\n```\nwiki/\n├── ideas/ (2 files)\n│   ├── product_ideas.md      \"Product Ideas\"      2026-04-28\n│   └── feature_ideas.md      \"Feature Ideas\"      2026-04-20\n├── projects/ (2 files)\n│   ├── elitefolks.md         \"EliteFolks\"         2026-04-28\n│   └── pika_forge.md         \"PIKA-FORGE\"         2026-04-28\n├── tasks/ (3 files)\n│   ├── assignments.md        \"Assignments\"        2026-04-29\n│   ├── deadlines.md          \"Deadlines\"          2026-04-28\n│   └── reminders.md          \"Reminders\"          2026-04-27\n├── events/ (2 files)\n│   ├── hackathons.md         \"Hackathons\"         2026-04-25\n│   └── college_events.md     \"College Events\"     2026-04-20\n├── goals/ (2 files)\n│   ├── short_term.md         \"Short-Term Goals\"   2026-04-28\n│   └── long_term.md          \"Long-Term Goals\"    2026-04-15\n├── people/ (2 files)\n│   ├── colleagues.md         \"Colleagues\"         2026-04-10\n│   └── mentors.md            \"Mentors\"            2026-04-05\n└── notes/ (1 file)\n    └── general.md            \"General Notes\"      2026-04-29\n\n9 categories | 14 files\n```"
    }
  ]
}
```

---

### 9. `add_source`

**Purpose:** Add a raw source document to the immutable sources directory for later processing by the LLM organizer. The source itself is archived; the organizer agent reads it to extract knowledge into the wiki.

```
Input:
  content: string            — Source document content (article, transcript, paper excerpt)
  category: string (optional) — Source category: "article" | "paper" | "transcript" | "document" | "other"

Output: string (confirmation with source ID and file path)
```

| Aspect | Detail |
|---|---|
| Storage location | `<wiki.sources_path>` (configured separately from wiki), organized by date: `sources/{YYYY-MM-DD}/` |
| File naming | `{category}-{timestamp}-{content_hash}.md`. Content hash is first 8 chars of SHA-256 of content for deduplication. |
| Deduplication | Before writing, compute SHA-256 of content. Check if any existing source file has same hash (store hash index in memory + persistent `sources/.hashes.json`). If duplicate, return message with existing source path. |
| Processing | Source is stored but **not** automatically processed into the wiki. Returns a note: "Source saved. Call add_entry with a summary or use the organizer to process this source into the wiki." |
| Immutability | Sources are write-once. The tool appends a `## Metadata` footer with timestamp and source ID but never modifies the original content body. |
| Performance | File write <5ms + SHA-256 computation. Total <10ms. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "## Source Added\n\n**Source ID:** src-2026-04-29-article-scaling-flutter\n**Stored at:** sources/2026-04-29/article-1714300000-a3f2b8c1.md\n**Category:** article\n**Content hash:** a3f2b8c1e9d4...\n**Content length:** 4,200 chars\n\n---\n_This source is archived but not yet processed into the wiki. The AI organizer agent will read it and integrate key information into relevant wiki pages (projects, ideas, notes, etc.)._\n\n_To trigger processing, call add_entry() with a summary of what you want extracted, or process manually._"
    }
  ]
}
```

**Note on deduplication:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "## Source Already Exists\n\nThis content (hash: a3f2b8c1) was previously saved as `sources/2026-04-28/article-1714250000-a3f2b8c1.md`.\n_Skipping duplicate. Use get_section() to retrieve the existing source._"
    }
  ]
}
```

---

### 10. `lint_wiki`

**Purpose:** Run a health check on the entire wiki. Calls the configured LLM to analyze the wiki and flag issues: contradictions between pages, stale claims that newer sources supersede, orphan pages with no inbound links, missing cross-references, and data gaps.

```
Input:
  focus: string (optional) — "all" | "contradictions" | "stale" | "orphans" | "cross-references" | "missing-concepts"

Output: string (formatted lint report)
```

| Aspect | Detail |
|---|---|
| Pre-checks (no LLM) | 1. Check frontmatter validity on all pages. 2. Check for broken wiki links (`[text](page.md)` where file doesn't exist). 3. Check for orphan pages (no inbound links from other pages). 4. Check for stale pages (frontmatter `updated` older than 90 days). 5. Check `meta/index.md` for missing entries. Report these immediately. |
| LLM-powered checks | If `focus` includes analysis beyond structural checks: load relevant pages into LLM context, ask to identify: (a) Contradictions between claims on different pages. (b) Stale claims that newer entries supersede. (c) Missing cross-references (mentions on one page that should link to another). (d) Important concepts without dedicated pages. The LLM returns a structured report. |
| Report format | Severity: `error` | `warning` | `info`. Each issue includes: description, affected files, suggestion. |
| Auto-fix flag | (future) `auto_fix: boolean` to automatically resolve trivial issues (update index, fix broken links). |
| LLM unavailable | If LLM is unreachable, return only structural checks with note: "LLM unavailable. Only structural checks performed." |
| Performance | Structural checks: O(n) file reads, <100ms for 50 pages. LLM checks: API call, 3–10s depending on model and wiki size. |

**Output shape:**

```json
{
  "content": [
    {
      "type": "text",
      "text": "# Wiki Health Report — 2026-04-29\n\n## Summary\n- **Pages scanned:** 23\n- **Errors:** 2\n- **Warnings:** 4\n- **Info:** 3\n\n---\n\n## Errors\n\n### Broken cross-reference\n- **Page:** projects/elitefolks.md, Line 45\n- **Issue:** Link to `projects/chat-feature.md` but this file does not exist.\n- **Fix:** Create the linked page or remove the broken link.\n\n### Missing frontmatter\n- **Page:** notes/general.md\n- **Issue:** No YAML frontmatter. Every page must have `title`, `category`, `updated`.\n- **Fix:** Add frontmatter with appropriate metadata.\n\n---\n\n## Warnings\n\n### Stale page (90+ days without update)\n- **Page:** people/mentors.md — Last updated: 2026-01-15\n- **Issue:** May contain outdated information. Consider review.\n- **Suggestion:** Review mentors list or mark as archived.\n\n### Orphan page (no inbound links)\n- **Page:** ideas/discarded_ideas.md\n- **Issue:** No other page links here. Is it still relevant?\n- **Suggestion:** Either link from ideas/product_ideas.md or archive.\n\n### Contradiction detected (LLM)\n- **Page A:** projects/pika_forge.md — \"Targeting PyTorch-only support\"\n- **Page B:** ideas/feature_ideas.md — \"PIKA-FORGE should support JAX and TensorFlow\"\n- **Issue:** These claims are in tension. Which direction is current?\n- **Fix:** Reconcile on the PIKA-FORGE page or mark one as superseded.\n\n### Missing cross-reference (LLM)\n- **Page:** projects/elitefolks.md — Mentions \"battle pass feature\" but no link\n- **Suggestion:** Create or link to the battle pass details.\n\n---\n\n## Info\n\n- **Index coverage:** 23/23 pages in index — fully covered.\n- **Frontmatter health:** 22/23 pages have valid frontmatter.\n- **Concept gaps:** \"CI/CD pipeline\" mentioned across 3 pages but has no dedicated page. Consider creating one.\n---\n_Structural check: 45ms | LLM analysis: claude-sonnet-4, 3.2s | Total: 3.2s_"
    }
  ]
}
```

---

## MCP Server Lifecycle

### 1. Startup Sequence

```
STARTUP
│
├── 1. Load config.yaml
│   ├── Resolve env-var placeholders
│   ├── Validate required fields (wiki.root_path, llm.provider)
│   ├── Expand ~ paths to absolute
│   └── If config missing: create default at ~/.knowledge-os/config.yaml, exit with instructions
│
├── 2. Validate wiki directory
│   ├── Check wiki.root_path exists (if not: create it, warn)
│   ├── Create expected subdirectories if missing:
│   │   meta/ ideas/ projects/ tasks/ events/ goals/ people/ notes/
│   ├── Check for meta/summary.md — if missing, create template
│   ├── Check for meta/index.md — if missing, create placeholder
│   └── Check for meta/log.md — if missing, create empty
│
├── 3. Initialize vector store
│   ├── Open/create LanceDB at vector_store.db_path
│   ├── Create table: wiki_chunks {id: string, file: string, heading: string, content: string, embedding: float32[384], updated: string}
│   ├── Check if index is current: compare file mtimes vs last_indexed timestamp
│   ├── If stale or empty: trigger full re-index (async, non-blocking)
│   │   ├── Walk all .md files
│   │   ├── Chunk by ## heading
│   │   ├── Batch-embed with configured model
│   │   └── Insert into LanceDB
│   └── Log: "Vector index ready. N chunks across M pages."
│
├── 4. Initialize cache layer
│   ├── summary_cache: { content, expires_at }
│   ├── index_cache: { content, expires_at }
│   ├── file_cache: Map<filepath, { content, expires_at }>
│   ├── frontmatter_cache: Map<filepath, { frontmatter, expires_at }>
│   └── Log: "Cache layer initialized."
│
├── 5. Initialize LLM client
│   ├── If anthropic: new Anthropic({ apiKey })
│   ├── If openai: new OpenAI({ apiKey })
│   ├── If ollama: new OpenAI({ baseUrl: "http://localhost:11434/v1", apiKey: "ollama" })
│   └── Warm-up ping (optional, configurable): send minimal request to verify connectivity
│       ├── Success: log "LLM connected: provider/model"
│       └── Failure: log "LLM unavailable. add_entry() and lint_wiki() LLM features will use fallback."
│
├── 6. Initialize file watcher (if watch_wiki enabled)
│   ├── chokidar.watch(wiki.root_path, { ignoreInitial: true })
│   ├── On add/change: debounce(watch_debounce_ms) → trigger per-file:
│   │   ├── Invalidate file cache for changed file
│   │   ├── Re-read frontmatter
│   │   ├── If meta/index.md changed: invalidate index_cache
│   │   ├── If meta/summary.md changed: invalidate summary_cache
│   │   ├── Re-chunk & re-embed the changed file in vector store
│   │   └── Log: "File changed: path"
│   ├── On unlink:
│   │   ├── Remove from vector store
│   │   ├── Invalidate all caches referencing this file
│   │   └── Log: "File removed: path"
│   └── Log: "File watcher active on: wiki.root_path"
│
├── 7. Initialize write queue
│   ├── Per-file Mutex: Map<filepath, Promise<void>>
│   ├── Ensures concurrent add_entry() calls serialize writes to same file
│   └── Log: "Write queue ready."
│
├── 8. Register tools with MCP server
│   ├── server.setRequestHandler(ListToolsRequestSchema, ...)
│   └── server.setRequestHandler(CallToolRequestSchema, ...)
│
├── 9. Connect transport
│   ├── transport = new StdioServerTransport()
│   ├── await server.connect(transport)
│   └── Log: "MCP Server 'knowledge-os' v1.0.0 running on stdio."
│
└── READY — server.acceptingRequests = true
```

### 2. Runtime

```
RUNTIME LOOP
│
├── [On Tool Call] → Dispatch to handler
│   ├── Validate input (Zod schema)
│   ├── Acquire any needed file locks (via write queue)
│   ├── Execute read/write
│   ├── Update relevant caches
│   ├── Return MCP-formatted response
│   └── If error:
│       ├── Known errors (file not found, LLM unavailable): return structured error in result.content
│       └── Unknown errors: log stack trace, return generic error, do not crash
│
├── [On File Change] → Debounce → Invalidate caches → Re-index chunk → done
│
├── [On SIGHUP / config reload signal] → Re-read config.yaml → Update LLM client if provider changed → log
│
├── [Internal: Periodic task scan] (if tasks.enabled)
│   └── Every check_interval_minutes: scan for new due-today tasks, update in-memory task cache
│
└── [On Unhandled Errors]
    ├── Log to file and stderr
    ├── Do NOT crash the process (AI agents depend on persistent connection)
    ├── If error is fatal (transport broken): attempt reconnect once, then exit with code 1
    └── If error is recoverable: return error in tool result, continue serving
```

### 3. Shutdown Sequence

```
SHUTDOWN (on SIGINT, SIGTERM, or process.exit)
│
├── 1. Stop accepting new requests
│   └── server.acceptingRequests = false
│
├── 2. Drain in-flight requests
│   ├── Wait for all active tool calls to complete (max 5s timeout)
│   └── Log: "Drained N in-flight requests."
│
├── 3. Flush write queue
│   ├── Wait for all pending file writes to complete (max 3s timeout)
│   └── If writes still pending: log them, warn of potential data loss
│
├── 4. Close vector store
│   ├── LanceDB: await db.close()
│   └── Log: "Vector store closed."
│
├── 5. Close file watcher
│   ├── watcher.close()
│   └── Log: "File watcher stopped."
│
├── 6. Disconnect transport
│   ├── await server.close()
│   └── Log: "MCP transport disconnected."
│
├── 7. Final state
│   ├── Write shutdown timestamp to meta/log.md
│   ├── Log: "Knowledge OS MCP Server shut down gracefully."
│   └── process.exit(0)
│
└── If force-killed (SIGKILL): state loss is minimal
    ├── All wiki data is on disk (filesystem is the source of truth)
    ├── May lose: pending writes from write queue (<1s window), vector index may need rebuild
    └── Next startup: vector index health check catches stale state, triggers rebuild if needed
```

---

## Error Handling Strategy

### Error Categories

| Category | Example | Response |
|---|---|---|
| **Not Found** | Section doesn't exist, no tasks due | Return informational message in `result.content[0].text`. Not an error. |
| **Invalid Input** | Path traversal attempt, missing required param | Return `{ isError: true, content: [{ type: "text", text: "Error: ..." }] }` |
| **LLM Unavailable** | API down, network error, Ollama not running | Return degraded result with clear message: "LLM unavailable. Operation saved to inbox for later processing." |
| **Vector Store Corrupt** | LanceDB index broken | Rebuild index in background. In the meantime, search falls back to keyword (log: "Vector store unavailable, using keyword search fallback.") |
| **Filesystem Error** | Permission denied, disk full | Return error. Log details. Do NOT crash. |
| **Config Error** | Invalid config.yaml | Log error on startup, exit with code 2 with human-readable fix instructions. |
| **Internal Error** | Unexpected exception | Log full stack trace. Return generic `"Internal error: [request_id]. Check logs."`. Increment error counter. |

### Error Response Shape

```json
{
  "isError": true,
  "content": [
    {
      "type": "text",
      "text": "Error: Invalid section name. Path traversal detected in 'projects/../../../etc/passwd'. Section names must not contain '..'."
    }
  ]
}
```

---

## Caching Architecture

```
┌─────────────────────────────────────────────┐
│                Cache Layer                    │
│                                               │
│  summary_cache    TTL: 60s  │ Invalidated by │
│  index_cache      TTL: 60s  │ file watcher   │
│  file_cache       TTL: 30s  │ or explicit    │
│  frontmatter_cache TTL: 60s │ refresh param  │
│  category_cache   TTL: 300s │                 │
│  task_cache       TTL: 300s │                 │
│                                               │
│  Vector index:     Persistent (LanceDB)       │
│  Source hash map:  Persistent (.hashes.json)  │
└─────────────────────────────────────────────┘
```

**Cache invalidation rules:**
- File watcher detects change → invalidate `file_cache` and `frontmatter_cache` for that file
- Index file changes → invalidate `index_cache`
- Summary file changes → invalidate `summary_cache`
- Any file added/removed → invalidate `category_cache`
- Any task file changes → invalidate `task_cache`
- TTL expiry is the fallback — ensures eventual consistency even if watcher misses an event

---

## Concurrency Model

Multiple AI agents may connect simultaneously or use tools in rapid succession. The model:

1. **Reads are fully concurrent** — no locking needed. Multiple agents can read the same file simultaneously via `fs.promises.readFile`.

2. **Writes are serialized per-file** — a write queue with per-file mutex:
   ```typescript
   class WriteQueue {
     private locks = new Map<string, Promise<void>>();

     async acquire(filePath: string): Promise<() => void> {
       // Chain promises per-file — each write waits for the previous to finish
       const prev = this.locks.get(filePath) ?? Promise.resolve();
       let release: () => void;
       const next = new Promise<void>(r => { release = r; });
       this.locks.set(filePath, prev.then(() => next));
       await prev;
       return release!;
     }
   }
   ```

3. **Atomic writes** — write to `.tmp` then `fs.rename()` (rename is atomic on POSIX). Prevents partial reads.

4. **Index/lock updates** — if `add_entry()` creates a new page that must be reflected in `index.md`, the write queue acquires locks for both the target file AND `meta/index.md`.

---

## Implementation File Structure

```
mcp-server/
├── package.json
├── tsconfig.json
├── src/
│   ├── index.ts                    ← Entry point, lifecycle orchestration
│   ├── server.ts                   ← MCP server setup, tool registration
│   ├── config.ts                   ← Config loader, env-var interpolation, validation
│   ├── wiki/
│   │   ├── filesystem.ts           ← Read/write/validate wiki files
│   │   ├── parser.ts               ← Frontmatter parser, chunker, deadline extractor
│   │   ├── indexer.ts              ← Walk wiki, build/update index.md
│   │   └── watcher.ts              ← Chokidar file watcher with debounce
│   ├── search/
│   │   ├── vector-store.ts         ← LanceDB interface: create, insert, search
│   │   ├── embeddings.ts           ← Embedding generation (xenova or API)
│   │   └── keyword-fallback.ts     ← BM25/lexical fallback via flexsearch
│   ├── llm/
│   │   ├── client.ts               ← Unified LLM client (anthropic | openai | ollama)
│   │   └── organizer.ts            ← LLM organizer agent prompts & orchestration
│   ├── tools/
│   │   ├── get-summary.ts          ← Tool 1
│   │   ├── get-section.ts          ← Tool 2
│   │   ├── search-wiki.ts          ← Tool 3
│   │   ├── get-today-tasks.ts      ← Tool 4
│   │   ├── add-entry.ts            ← Tool 5
│   │   ├── get-wiki-index.ts       ← Tool 6
│   │   ├── get-recent-activity.ts  ← Tool 7
│   │   ├── list-categories.ts      ← Tool 8
│   │   ├── add-source.ts           ← Tool 9
│   │   └── lint-wiki.ts            ← Tool 10
│   ├── cache.ts                    ← TTL cache with invalidation
│   ├── write-queue.ts              ← Per-file write serialization
│   ├── logger.ts                   ← Structured logging to file + stderr
│   └── types.ts                    ← Shared TypeScript types
└── config.yaml                     ← Default config (copied to ~/.knowledge-os/)
```

---

## MCP Integration (Claude Desktop / Claude Code)

### Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "knowledge-os": {
      "command": "node",
      "args": ["/path/to/LLM_database_DAM/mcp-server/dist/index.js"],
      "env": {
        "ANTHROPIC_API_KEY": "${ANTHROPIC_API_KEY}",
        "KNOWLEDGE_OS_CONFIG": "/home/omarchy/.knowledge-os/config.yaml"
      }
    }
  }
}
```

### Claude Code (`.claude/settings.json` or `.mcp.json`)

```json
{
  "mcpServers": {
    "knowledge-os": {
      "type": "stdio",
      "command": "node",
      "args": ["dist/index.js"],
      "env": {
        "KNOWLEDGE_OS_CONFIG": "../../.knowledge-os/config.yaml",
        "ANTHROPIC_API_KEY": "${ANTHROPIC_API_KEY}"
      }
    }
  }
}
```

### Verification

Claude Desktop → Settings → Developer → MCP Servers → `knowledge-os` should show status: **Connected** with 10 tools listed.

In Claude Code, the agent will see tools prefixed `knowledge-os__get_summary`, etc., and can call them programmatically.

---

## Dependency Map

```json
{
  "dependencies": {
    "@modelcontextprotocol/sdk": "^1.0.0",
    "@anthropic-ai/sdk": "^0.30.0",
    "openai": "^4.0.0",
    "@xenova/transformers": "^2.17.0",
    "vectordb": "^0.14.0",
    "chokidar": "^3.6.0",
    "zod": "^3.23.0",
    "js-yaml": "^4.1.0",
    "gray-matter": "^4.0.3",
    "flexsearch": "^0.7.43",
    "winston": "^3.13.0",
    "date-fns": "^3.6.0",
    "crypto-js": "^4.2.0"
  },
  "devDependencies": {
    "typescript": "^5.4.0",
    "@types/node": "^20.12.0",
    "@types/js-yaml": "^4.0.0",
    "esbuild": "^0.20.0"
  }
}
```

`vectordb` is the LanceDB Node.js SDK. If Chroma is chosen instead: `chromadb`.

---

## Summary Table

| Tool | Input | Primary Operation | Max Latency | Has Side Effects | Needs LLM |
|---|---|---|---|---|---|
| `get_summary` | — | Read file | <1ms | No | No |
| `get_section` | section_name: string | Read file / readdir | <10ms | No | No |
| `search_wiki` | query: string, top_k?: number | Vector search + embed | <100ms warm | No | No (embeddings) |
| `get_today_tasks` | date?: string | Regex scan across pages | <50ms | No | No |
| `add_entry` | content: string, category?: string | LLM classify + file write | 1–3s | **Yes** (writes files) | **Yes** |
| `get_wiki_index` | refresh?: boolean | Read file / walk directory | <10ms cached | No | No |
| `get_recent_activity` | days?: number | Log parse + frontmatter scan | <20ms | No | No |
| `list_categories` | — | Directory tree walk | <5ms | No | No |
| `add_source` | content: string, category?: string | Hash + file write | <10ms | **Yes** (writes source file) | No |
| `lint_wiki` | focus?: string | Structural checks + LLM analysis | 0.1–10s | No (report only) | **Yes** (analysis) |

Two tools (`add_entry`, `lint_wiki`) depend on the configured LLM. If the LLM is unavailable, they fall back gracefully — `add_entry` saves to inbox, `lint_wiki` returns only structural checks.

---

## Privacy Guarantees

1. **Default: zero network calls.** Vector embeddings use on-device `all-MiniLM-L6-v2`. Search runs entirely locally.
2. **LLM calls only on explicit user action.** `add_entry()` and `lint_wiki()` call the configured LLM API. If provider is `ollama`, the call stays on-machine.
3. **No telemetry, no analytics, no phoning home.** The server logs only to local files.
4. **Wiki files are plain markdown.** User can inspect, back up, or version control with git at any time.
5. **API keys are never logged.** The logger redacts `api_key` and similar fields from all output.
6. **Source deduplication** prevents redundant storage but never scans content without user invocation.

---

This spec is implementation-ready. Build order: `types.ts` → `config.ts` → `logger.ts` → `cache.ts` → `write-queue.ts` → `wiki/filesystem.ts` → `wiki/parser.ts` → each tool → `search/*` → `llm/*` → `server.ts` → `index.ts`.