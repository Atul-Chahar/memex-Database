# Memex Token Economics

How building an LLM Wiki reduces token consumption for Claude Code and other AI agents.

## The Problem: Token Waste in Context Gathering

### Without Memex (Current Claude Code Sessions)

A typical Claude Code coding session on EliteFolks:

| Operation | Files Read | Est. Tokens Each | Total Tokens |
|-----------|------------|-------------------|--------------|
| Project context | README.md, package.json, 5 config files | ~500 | 3,500 |
| Code architecture | 8-15 source files | ~800-2,000 | 15,000 |
| Recent changes | git log, 3-5 recent diffs | ~300-1,000 | 3,000 |
| Issue/bug context | 2-3 issue files | ~500 | 1,500 |
| User context (who am I?) | Re-explained in chat | ~500 | 500 |
| **Total context per session** | | | **~23,500 tokens** |

**For 10 Claude Code sessions per day**: ~235,000 tokens wasted on context gathering.
**Per month**: ~7 million tokens wasted.
**Re-read ratio**: Many of the same files get re-read across sessions.

### With Memex (Same Session)

| Operation | Memex Tool | Est. Tokens | vs Without |
|-----------|-----------|-------------|------------|
| User context | `get_summary()` | ~800 | 60% more context, pre-compiled |
| Project context | `get_section("projects/elitefolks")` | ~1,200 | Replaces 15,000 tokens of raw reads |
| Code architecture notes | `get_section("projects/elitefolks/architecture")` | ~500 | Pre-summarized, not re-derived |
| Recent activity | `get_recent_activity(7)` | ~300 | Structured log, not raw git output |
| Issue context | `search_wiki("battle feature bug")` | ~600 | Only relevant sections returned |
| Today's tasks | `get_today_tasks()` | ~400 | Pre-extracted, not scanned from files |
| **Total context per session** | | **~3,800 tokens** | **84% reduction** |

**For 10 Claude Code sessions per day**: ~38,000 tokens → saving ~197,000 tokens/day.
**Per month**: ~1.1 million tokens vs 7 million → saving ~5.9 million tokens/month.

## The "Compile Once, Query Many" Advantage

This is the fundamental token economics insight behind the LLM Wiki pattern:

```
RAG Model (rediscover every time):
  Session 1: Read 10 files (10,000 tokens) → Find answer (5,000 tokens) = 15,000
  Session 2: Read 10 files (10,000 tokens) → Find answer (5,000 tokens) = 15,000
  Session 3: Read 10 files (10,000 tokens) → Find answer (5,000 tokens) = 15,000
  Total: 45,000 tokens for 3 sessions

LLM Wiki Model (compile once, query many):
  Session 0: Read 10 sources → Write wiki (20,000 tokens) = 20,000 ← ONE TIME COST
  Session 1: Read summary (800 tokens) → Query (5,000 tokens) = 5,800
  Session 2: Read summary (800 tokens) → Query (5,000 tokens) = 5,800
  Session 3: Read summary (800 tokens) → Query (5,000 tokens) = 5,800
  Total: 37,400 tokens for 4 sessions (break-even at session 3, saving from session 4 onward)
```

**At 50 sources**: RAG costs balloon linearly (read N files × M sessions). LLM Wiki costs stay flat.
**At 100 sessions**: LLM Wiki has saved 1-2 million tokens vs raw RAG.

## The Hot Cache Amplifier

The `wiki/hot.md` pattern from claude-obsidian adds another layer:

```
End of Session N:
  LLM writes wiki/hot.md with:
  - What was discussed
  - Key decisions made
  - Files touched
  - What's pending for next session
  
Start of Session N+1:
  Claude Code calls get_summary() which includes hot.md
  Token cost: ~500 tokens for complete session context handoff
  Without hot cache: ~5,000+ tokens to re-establish context
  Saving: ~4,500 tokens per session transition
```

## Pre-Structured Knowledge Beats Raw Text

Raw file reading vs structured wiki summary for the same project:

```
Raw Codebase (what Claude Code reads today):
  src/services/battle-engine.ts      → 2,500 tokens (implementation details)
  src/models/battle.ts               → 1,800 tokens (type definitions)
  src/hooks/useBattle.ts             → 900 tokens (React hook)
  src/components/BattleUI.tsx        → 3,200 tokens (UI component)
  README.md                          → 400 tokens (project overview)
  package.json                       → 600 tokens (dependencies)
  tsconfig.json                      → 300 tokens (build config)
  docs/architecture.md               → 1,500 tokens (design decisions)
  Total: ~11,200 tokens

Structured Wiki (what Memex provides):
  elitefolks.md → "Battle feature" section:
    - Overview (2 paragraphs)
    - Architecture decisions (bulleted)
    - Key files (linked, with 1-line summaries)
    - Current status
    - Known issues
    - Related features
  Total: ~800 tokens ← Same information density, 93% fewer tokens
```

The wiki pre-compiles information: it strips out implementation noise (boilerplate,
imports, type definitions, repetitive patterns) and keeps only the semantic content
that an LLM actually needs to understand context.

## Token Cost of Building the Wiki (One-Time)

Building the wiki isn't free. Here's the estimated one-time cost:

| Operation | Est. Tokens | Frequency |
|-----------|-------------|-----------|
| Ingest a source (read + summarize + file + cross-ref + log) | 5,000-15,000 | Per new source |
| Query (search + read relevant pages + synthesize) | 2,000-5,000 | Per question |
| Lint (scan all pages + identify issues) | 5,000-10,000 | Weekly |
| Daily digest generation | 500-1,000 | Daily |

**Initial wiki build (50 sources)**: ~250,000-750,000 tokens to build the wiki.
**These 750K tokens save 5.9M tokens per month on context gathering alone.**

## The Memory Analogy

Think of it like human memory:

- **RAG = Short-term memory**: You re-derive everything from scratch each time. Fragile, expensive.
- **LLM Wiki = Long-term memory**: You've already consolidated, cross-referenced, and made sense of it. A quick reminder is all you need.
- **Hot Cache = Working memory**: The last thing you were thinking about, fresh and immediately accessible.

## Practical Example: Claude Code Session

### Before Memex

```
User: "Continue working on the EliteFolks battle feature"

Claude Code thinks:
  "I don't know what EliteFolks is, what the battle feature does, what
   was implemented, what issues exist, or what Atul was last working on."
  
Claude Code does:
  1. Reads README.md (400 tokens)
  2. Reads package.json (600 tokens)
  3. Reads src/services/battle-engine.ts (2,500 tokens)
  4. Reads src/models/battle.ts (1,800 tokens)
  5. Reads src/components/BattleUI.tsx (3,200 tokens)
  6. Reads git log (800 tokens)
  7. Reads recent diffs (2,000 tokens)
  8. Reads docs/architecture.md (1,500 tokens)
  Total context: ~12,800 tokens of re-reading
  Time to productive work: ~3-5 minutes of context gathering
```

### After Memex

```
User: "Continue working on the EliteFolks battle feature"

Claude Code does:
  1. get_summary() → 800 tokens
     "Atul Chahar, CS undergrad, Founder & CEO of EliteFolks. Currently
      working on: 1) EliteFolks battle feature (P0), 2) PIKA-FORGE GPU
      support (P2). Today: sprint planning, DS-Algo assignment due."

  2. get_section("projects/elitefolks/battle") → 600 tokens
     "Battle feature: Turn-based battle system for EliteFolks. Current
      status: MVP complete, unit tests passing. Architecture: ..."

  3. get_recent_activity(3) → 200 tokens
     "[2026-04-29] update: Fixed battle engine HP calculation bug
      [2026-04-29] new: Added unit tests for crit damage
      [2026-04-28] update: Refactored BattleUI component"

  Total context: ~1,600 tokens, 87.5% reduction
  Time to productive work: ~10 seconds
  Plus: Claude Code now knows about Atul's college deadline and can
         proactively remind him to finish it.
```

## Economic Incentive

At Claude Sonnet API pricing (~$3/M input tokens, ~$15/M output tokens):

| | Without Memex | With Memex | Savings |
|---|--------------|------------|---------|
| Per session | ~$0.07 (input) | ~$0.01 (input) | ~$0.06 |
| Per day (10 sessions) | ~$0.70 | ~$0.11 | ~$0.59 |
| Per month (300 sessions) | ~$21.00 | ~$3.42 | ~$17.58 |
| Per year | ~$252 | ~$41 | ~$211 |

For Claude Code (which uses Claude but is a product, not API-priced), the main
benefit is time saved: 3-5 minutes per session × 10 sessions/day = ~40 minutes/day
saved on context gathering alone.

## Key Insight

The token savings aren't the PRIMARY benefit — they're a nice side effect.
The primary benefit is that **the LLM actually knows what's going on** without
you having to explain it. The token savings just make it economically rational
to build and maintain the wiki.