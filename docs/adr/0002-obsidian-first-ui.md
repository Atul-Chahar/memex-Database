# ADR-0002: Obsidian-first UI with Future Web UI

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

Memex needs a user interface for browsing, editing, and visualizing the wiki.
Options ranged from building a custom web UI from scratch to using Obsidian as
the primary interface with a custom web UI planned for a future phase.

The key question: invest in building a UI now, or use the best existing tool
(Obsidian) and focus development on the AI/MCP layer?

## Decision

**Use Obsidian as the primary wiki UI for all phases up to Phase 4.**
Build a custom Next.js web interface in Phase 4+ as a "beautiful, aesthetic"
complement — not a replacement.

## Alternatives Considered

### Alternative 1: Build custom Next.js UI from Phase 0
- **Pros**: Full control, integrated voice recording, custom UX
- **Cons**: 3-6 months of frontend development before the wiki works at all, diverting focus from the core AI/MCP layer
- **Why not**: The AI/MCP layer is the differentiator. Obsidian provides everything needed for Phase 0-3 for free. Building a web UI first would delay the core value proposition by months.

### Alternative 2: Obsidian only, no web UI
- **Pros**: Simpler, no frontend to maintain
- **Cons**: No custom voice recording UI, no integrated web experience, fewer customization options
- **Why not**: A custom web UI provides better voice integration and a more aesthetic experience. It's worth building eventually, just not now.

## Consequences

### Positive
- Phase 0-3 can focus entirely on the AI/MCP layer
- Obsidian provides graph view, Dataview queries, git integration, and plugins for free
- Wiki is immediately usable and browsable from day one
- Obsidian Web Clipper provides instant source ingestion
- Obsidian Git provides automatic version control

### Negative
- Requires Obsidian to be installed for full functionality
- Voice recording UI must be a separate component (Obsidian plugin or standalone)
- Custom web UI is a significant future investment

### Risks
- **Obsidian dependency**: If Obsidian changes or is discontinued, the UI must be rebuilt. Mitigation: wiki files are plain markdown, portable to any tool.
- **Voice integration complexity**: Voice recording as a plugin adds complexity vs web-native recording. Mitigation: standalone voice capture tool that feeds into MCP, separate from Obsidian.