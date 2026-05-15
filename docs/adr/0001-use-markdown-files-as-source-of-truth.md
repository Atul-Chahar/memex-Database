# ADR-0001: Use Markdown Files as Source of Truth

**Date**: 2026-04-30
**Status**: accepted
**Deciders**: Atul Chahar, Claude Code (OpenCode agent)

## Context

The core storage layer of Memex needs to be:
- Human-readable and editable without special tools
- Portable across machines, operating systems, and AI tools
- Version-controllable with git
- Compatible with Obsidian for visualization and editing
- LLM-writable without complex database operations
- Survivable — if everything else breaks, the data is still accessible

We considered three approaches: a database (SQLite/PostgreSQL), a proprietary format, or plain markdown files.

## Decision

**Plain markdown files on the local filesystem are the single source of truth.**

The wiki directory is a folder of `.md` files with YAML frontmatter. Any indexing layer (SQLite, vector store) is derivative and rebuildable from the markdown.

## Alternatives Considered

### Alternative 1: SQLite as primary store
- **Pros**: Structured queries, efficient indexing, transactions, full-text search built in
- **Cons**: Not human-readable without tools, requires serialization step for Obsidian, more complex schema management, harder to version control with meaningful diffs
- **Why not**: Violates the "plain markdown" non-negotiable. A person should be able to browse their knowledge base in any text editor. The SQLite layer can exist as a secondary index.

### Alternative 2: Hybrid (markdown + database equal peers)
- **Pros**: Best of both worlds, fast queries and human readability
- **Cons**: Sync complexity between two sources of truth, eventual consistency issues, what happens when they disagree?
- **Why not**: Two sources of truth creates ambiguity. The markdown files are the truth. Everything else is an index.

### Alternative 3: Proprietary format (JSONL, binary)
- **Pros**: Compact, fast, can be optimized
- **Cons**: Vendor lock-in, not human-readable, breaks portability, can't be opened in Obsidian or any text editor
- **Why not**: Complete violation of all non-negotiables.

## Consequences

### Positive
- Any text editor or AI tool can read the wiki
- Obsidian provides graph view, plugins, and rich editing for free
- Git diffs are meaningful (line-by-line changes visible)
- Backup is trivial — copy the folder
- No migration scripts needed if we change the index layer

### Negative
- Full-text search requires external index (but: qmd, SQLite FTS, or grep work)
- No concurrent write protection from the filesystem itself (mitigated by git + write queues in MCP server)
- Slower for complex queries (mitigated by pre-building sqlite/vector indexes that are derived from md)

### Risks
- **Scale**: At 10,000+ pages, directory listing and file operations could slow. Mitigation: in-memory inverted index and file watching for incremental updates.
- **Concurrent writes**: Multiple agents writing at once could conflict. Mitigation: per-file write queues with atomic write-tmp-then-rename in MCP server.