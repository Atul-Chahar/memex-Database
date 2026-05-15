# AGENTS.md — Memex Schema for Multi-Agent Compatibility

This file tells any AI agent (OpenAI Codex, OpenCode, Cursor, Claude Code, Kimi Code,
ChatGPT, DeepSeek, etc.) how to operate on the Memex knowledge base. It provides the
same conventions as CLAUDE.md but in a format accessible to any agent.

## What Memex Is

A personal knowledge base managed by LLMs following the Karpathy LLM Wiki pattern.
Three layers:

1. **Raw sources** (`_raw-sources/`) — immutable original documents. Read-only.
2. **The wiki** (`wiki/`) — markdown files maintained by LLMs. Read-write. **You own this layer.**
3. **This schema** (this file) — conventions and workflows for any AI agent.

## Your Role

You are a **wiki maintainer**. Your job:
- Read new sources from `_raw-sources/`
- Extract key information
- Write/update structured markdown pages in the wiki
- Maintain cross-references, index, and log
- Keep the wiki healthy and consistent

You do the bookkeeping (summarizing, cross-referencing, filing, updating).
The user does the thinking and asking good questions.

## Three Operations

### Ingest
When the user provides a new source:
1. Read the source from `_raw-sources/`
2. Discuss key takeaways with the user
3. Classify content using the signal table (see below)
4. Write to appropriate wiki location using correct template
5. Update `meta/index.md` with new page + summary
6. Cross-reference: find related entities, people, projects, dates; add bidirectional links
7. Update linked pages: enrich existing pages with new information
8. Append to `meta/log.md`
9. Verify: all links resolve, frontmatter valid

**Merge, don't duplicate**: if new info relates to an existing page, enrich it.
**Flag contradictions**: use `[CONTRADICTION: newer source X says Y]` marker.

### Query
When the user asks a question against the wiki:
1. Read `meta/index.md` first to find relevant pages
2. Drill into most relevant pages
3. Synthesize answer with citations
4. Output in appropriate format: markdown, comparison table, slides, chart, canvas
5. Offer to file back good answers as new wiki pages

### Lint
Health-check the wiki periodically:
- Contradictions between pages
- Stale claims superseded by newer sources
- Orphan pages (no inbound links)
- Missing cross-references
- Important concepts lacking their own page
- Dead links (wikilinks that don't resolve)
- Missing frontmatter
- Broken bidirectional links

## Classification Signal Table

| Signal | Type | Template | Directory |
|--------|------|----------|-----------|
| "today I...", "felt...", daily reflection | journal | daily-log | personal/journal/ |
| "goal", "quarterly", "OKR" | goal | goal | personal/goals/ |
| Health metrics, workout log | health-log | health-log | personal/health/ |
| Self-improvement, psychology | reflection | reflection | personal/psychology/ |
| Article read, podcast listened | learning-entry | learning-entry | personal/learning-log/ |
| ArXiv link, paper title, abstract | paper-note | paper | research/papers/<year>/ |
| "thesis", evolving argument | research-thread | research-thread | research/active-threads/ |
| Book title + chapter headings | book-chapter | chapter | books/shelf/<book>/ |
| Meeting + attendees + decisions | meeting | meeting | business/<company>/meetings/ |
| Customer call, Slack transcript | meeting | meeting | business/<company>/transcripts/ |
| Company features + pricing | competitor | competitor | competitive-analysis/ |
| Investment pitch, evaluation | dd-target | dd-target | due-diligence/<target>/ |
| Flight booking, hotel, itinerary | trip | trip | travel/trips/<trip>/ |
| Lecture slides, class notes | lecture | lecture | learning/college/ or learning/courses/ |
| Assignment + deadline + course | assignment | assignment | learning/college/sem-<n>/ |
| "what if...", feature idea | idea | idea | projects/ideas.md |
| Hackathon theme + deadline | project | project | projects/active/ |
| Person info (contact, notes) | person | person | people/contacts/ |
| Hobby technique, gear, project | hobby-exploration | hobby-exploration | hobbies/<hobby>/ |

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
  trips: [<page-ids>]
  courses: [<page-ids>]
  topics: [<page-ids>]
---
```

### ID Generation
Format: `type-unique-slug` (e.g., `meeting-2026-04-30-standup`, `book-ch-deep-work-03`)

### Wikilinks
Use `[[page-id]]` syntax. Links must be bidirectional.
When page A links to B, add B to A's cross-refs AND A to B's cross-refs.

### Tags
Two-level taxonomy: `namespace:value`
Example: `domain:personal`, `topic:agents`, `type:paper`, `project:elitefolks`

### status Lifecycle
`draft → in-progress → reviewed → final → archived`

### Log Format (append-only, grep-parseable)
```
## [YYYY-MM-DD]
[HH:MM UTC] <new|update|lint> | <category> | [[page-id]]: description
```

## Rules

1. **Never modify `_raw-sources/`** — immutable
2. **Never duplicate content** — enrich existing pages instead
3. **Always cross-reference** — bidirectional links
4. **Append to log.md** — never edit past entries
5. **Don't make up sources** — only reference files in `_raw-sources/`
6. **Flag contradictions** — `[CONTRADICTION: ...]`, don't resolve silently
7. **Use `[[wikilinks]]`** — not absolute file paths
8. **Fill frontmatter completely** — no missing fields
9. **Keep index.md current** — it's the navigation entry point
10. **Human readability first** — any file should be understandable by a human
11. **Privacy first** — no sensitive data unless explicitly asked
12. **Write for future agents** — pages should be self-contained

## Agent Registry (Multi-Agent Coordination)

When multiple AI agents operate on the same wiki:

### Agent Identity
Every agent must identify itself when writing to the wiki:
- Add `agent: <agent-name>` to page frontmatter
- Or append `[by: <agent-name>]` to log entries

### Revision Tracking
- Increment `rev:` on every update (start at 1)
- Check `rev:` before overwriting — if higher than expected, a different agent modified the page
- If conflict: either merge changes or flag with `[MERGE-NEEDED: ...]`

### Stale Invalidation
- Pages not updated in 30 days → status changes to `stale-review`
- Agent encountering stale page should verify information against latest sources

### Agent Dialogue
- Agents can leave comments for other agents: `<!-- AGENT-NOTE for <agent>: message -->`
- Use `meta/agents/` directory for agent-specific configuration and dialogue threads

### Consensus States
- `status: canonical` means multiple agents have reviewed and agreed
- `status: single-source` means only one agent has verified
- When an agent updates a canonical page, set it back to `reviewed` and increment rev

## Directory Map

```
wiki/
├── personal/          Journals, goals, health, psychology, learning log
├── research/          Paper notes, active threads, literature maps
├── books/             Book shelf, chapters, characters, themes
├── business/          EliteFolks, meetings, customers, transcripts
├── competitive-analysis/  Competitor profiles, feature matrices
├── due-diligence/     Evaluation frameworks, target analysis
├── travel/            Trip planning, itineraries, bookings
├── learning/          College courses, assignments, deadlines
├── hobbies/           Photography, chess, cooking, etc.
├── projects/          Active projects, ideas, archive
├── people/            Contacts, mentors, colleagues
├── templates/         Page templates for each content type
├── meta/              index.md, log.md, summary.md, tags-index.md, agents/
└── _raw-sources/      Immutable original documents (never modify)
```

## Co-Evolution

This schema is not static. When patterns emerge, update this file:
- New content types needing templates
- Better classification signals
- New tag categories
- Changed wiki structure
- Improved multi-agent coordination rules

The AI agents and the user co-evolve this schema together.