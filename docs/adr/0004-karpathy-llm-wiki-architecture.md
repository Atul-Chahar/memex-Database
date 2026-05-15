# ADR-0004: Adopt Karpathy's Three-Layer Architecture

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

Memex needs a clear, proven architecture for how knowledge flows from raw sources
into a structured, queryable wiki. Andrej Karpathy's LLM Wiki pattern provides
exactly this, with three distinct layers that have clear boundaries and responsibilities.

Thousands of developers have validated this pattern through implementations (Synthadoc,
WeKnora, Beever Atlas, TheKnowledge, OmegaWiki, Link, and others). The architecture
has demonstrated scalability from personal wikis to team knowledge bases.

## Decision

**Adopt Karpathy's three-layer architecture:**

1. **Raw sources** (`_raw-sources/`) — immutable original documents. The LLM reads from them but never modifies them.
2. **The wiki** (`wiki/`) — LLM-generated and maintained markdown files. The LLM creates pages, updates them, maintains cross-references.
3. **The schema** (`CLAUDE.md`, `AGENTS.md`) — conventions, templates, and workflows that make the LLM a disciplined wiki maintainer.

The key insight is that the wiki is a *living, compounding artifact* — knowledge is compiled once and kept current, not re-derived on every query.

## Alternatives Considered

### Alternative 1: Pure RAG (no wiki layer)
- **Pros**: Simpler to implement, no maintenance overhead, works with any document format
- **Cons**: No knowledge accumulation, LLM re-derives everything on every query, no cross-references, no synthesis, no contradiction detection
- **Why not**: RAG is what we're replacing. The whole point of Memex is persistent knowledge that compounds.

### Alternative 2: Two-layer (sources → wiki, no separate schema)
- **Pros**: Simpler mental model
- **Cons**: Schema is implied/embedded, hard to evolve conventions, LLM becomes inconsistent without explicit rules
- **Why not**: The schema layer is what upgrades an LLM from "generic chatbot" to "disciplined wiki maintainer." Without it, quality degrades over time.

### Alternative 3: Four-layer (sources → knowledge graph → wiki → schema)
- **Pros**: Explicit knowledge graph as a separate layer
- **Cons**: Adds complexity for personal use, knowledge graph can be derived from wiki links and frontmatter
- **Why not**: For personal use, wikilinks + frontmatter cross-refs provide sufficient graph functionality. A separate graph layer is optimization, not architecture. We'll add it as a Phase 2 enhancement, not as a foundational layer.

## Consequences

### Positive
- Proven pattern with community validation
- Clear separation of concerns: what's immutable vs what LLM owns vs what guides the LLM
- Schema co-evolution means the system improves over time
- Compatible with all existing LLM Wiki tools and implementations

### Negative
- Requires discipline: the LLM must follow schema rules consistently
- Schema must be maintained (co-evolved) — it's a living document
- More initial setup than just dumping files into RAG

### Risks
- **Schema drift**: If CLAUDE.md isn't updated as conventions evolve, the LLM will make inconsistent decisions. Mitigation: periodic lint includes schema health check.
- **Multi-agent conflicts**: Different agents might interpret the schema differently. Mitigation: AGENTS.md uses explicit rules with examples.