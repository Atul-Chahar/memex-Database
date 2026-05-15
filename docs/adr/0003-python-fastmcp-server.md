# ADR-0003: Python FastMCP for MCP Server

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

The MCP server is the universal access layer that exposes the wiki to any
MCP-compatible AI (Claude Desktop, Claude Code, Cursor, ChatGPT, etc.).
We needed to choose a language and framework.

## Decision

**Use Python with FastMCP 3.0 for the MCP server.**

## Alternatives Considered

### Alternative 1: TypeScript/Node.js with MCP SDK
- **Pros**: Matches frontend stack (Next.js), shared language for full stack, npm ecosystem
- **Cons**: Less mature AI/ML ecosystem, fewer knowledge management reference implementations
- **Why not**: The AI/ML ecosystem in Python (FastEmbed, whisper.cpp bindings, LanceDB, vector search libraries) is significantly richer. Basic Memory's reference implementation is in Python.

### Alternative 2: Go (single binary)
- **Pros**: Single binary deployment, fast startup, low memory
- **Cons**: Smaller AI ecosystem, more verbose for data processing, fewer LLM integration libraries
- **Why not**: The Python AI ecosystem advantage outweighs Go's deployment simplicity. For personal use, a Python process is not a deployment concern.

## Consequences

### Positive
- Rich AI/ML ecosystem: FastEmbed for embeddings, LanceDB for vectors, PyPDF for PDFs
- Basic Memory (2.9k stars) reference implementation to learn from
- Async support through FastMCP 3.0
- Observed pattern in most LLM Wiki implementations (Synthadoc, claude-obsidian, WeKnora, etc.)

### Negative
- Requires Python 3.12+
- Slightly heavier than Go binary
- Dependency management more complex than Go's single binary

### Risks
- **Python version**: Must target Python 3.12+ for latest FastMCP features. Mitigation: document in requirements.