# ADR-0005: Phase 0 MVP — Core Wiki Engine First

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

Memex has ~100 planned features across 5+ phases. The question was where to start.
Options: build the full vision incrementally, or build the pure Karpathy LLM Wiki
pattern first, then layer on Atul's custom features.

## Decision

**Phase 0 builds the pure Karpathy LLM Wiki pattern first.** No voice capture,
no task engine, no custom web UI. Just the three core operations (ingest, query,
lint), the schema (CLAUDE.md/AGENTS.md), index.md, log.md, and the full wiki
directory structure with templates.

Once this is working, Phase 1+ layers on voice capture, MCP server, task engine,
and all custom features on a solid foundation.

## Rationale

1. **Karpathy's pattern is the foundation** — everything else builds on it
2. **Validate the pattern first** — if ingest/query/lint doesn't work, voice capture doesn't matter
3. **Avoid building on shaky ground** — custom features built on an untested wiki engine will need refactoring
4. **Community validation** — thousands of developers have validated this exact pattern
5. **Fastest path to value** — Phase 0 delivers the core value proposition (structured, queryable knowledge) in ~6-8 sessions

## Consequences

### Positive
- Clear, validated foundation before adding complexity
- Token savings begin immediately (Phase 0 alone provides 60-80% context reduction)
- Each subsequent phase adds a self-contained feature layer
- Easy to test and verify each phase independently

### Negative
- Voice capture and task engine are delayed to Phase 1
- The system won't feel "complete" until Phase 1+

### Risks
- **Scope creep during Phase 0**: Temptation to add features while building the core. Mitigation: strict Phase 0 boundary — only features from Karpathy's original gist.