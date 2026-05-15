# CLI Tools for Memex

Command-line tools to help the LLM (and the user) operate on the wiki efficiently.

## Karpathy's Recommendation: qmd

[qmd](https://github.com/tobi/qmd) is the recommended search engine for Memex at scale.
It provides:

- **Hybrid search**: BM25 (keyword) + vector (semantic) search over markdown files
- **LLM re-ranking**: Results re-ranked by LLM for relevance
- **On-device**: All processing local, no data leaves your machine
- **Dual interface**: CLI (shell out from LLM) + MCP server (native tool for LLM)
- **MIT license**: Free to use and modify

### qmd CLI Installation

```bash
# Install via npm
npm install -g @tobilu/qmd

# Or via cargo
cargo install qmd

# Index the wiki
qmd index /path/to/memex/wiki/

# Search the wiki
qmd search "attention mechanism" --limit 5
```

### qmd MCP Server Integration

```json
{
  "mcpServers": {
    "qmd": {
      "command": "qmd",
      "args": ["mcp", "--wiki-path", "/path/to/memex/wiki/"]
    }
  }
}
```

Once configured, Claude Code can call qmd search as a native MCP tool.

## Pre-qmd: Naive Search Script (Phase 1)

Before qmd is set up, a simple grep-based search script:

```bash
#!/usr/bin/env bash
# Usage: ./wiki-search.sh "query" [--in titles|content|tags]

WIKI_DIR="/path/to/memex/wiki"
QUERY="$1"
MODE="${2:---in content}"

case "$MODE" in
  --in titles)
    # Search in file names
    find "$WIKI_DIR" -name "*.md" -not -path "*/.obsidian/*" \
      -not -path "*/_raw-sources/*" -not -path "*/templates/*" \
      | grep -i "$QUERY"
    ;;
  --in tags)
    # Search in frontmatter tags
    rg -l "^tags:.*$QUERY" "$WIKI_DIR" \
      --glob "!*.obsidian/*" --glob "!_raw-sources/*" --glob "!templates/*"
    ;;
  --in content|*)
    # Full text search with line context
    rg -i "$QUERY" "$WIKI_DIR" \
      --type md \
      --glob "!*.obsidian/*" --glob "!_raw-sources/*" --glob "!templates/*" \
      --max-count 20 \
      --line-number \
      --heading \
      --color always
    ;;
esac
```

Usage:
```bash
./wiki-search.sh "EliteFolks"          # Full text search
./wiki-search.sh "meeting" --in titles  # Find pages with "meeting" in filename
./wiki-search.sh "topic:agents" --in tags # Find pages with specific tag
```

## wiki-cli — Custom Memex CLI Tools (Phase 1)

A Python-based CLI for wiki operations:

```bash
# Install
pip install memex-cli   # (future package)

# Available commands:
memex ingest <source-path>          # Ingest a source into the wiki
memex lint                          # Run health checks
memex index                         # Rebuild index.md from directory walk
memex status                        # Show wiki overview
memex skill                         # Print agent skill guide
memex log                           # Show recent activity
memex tags                          # List all tags with counts
memex orphans                       # Find orphan pages
memex contradictions                 # Find contradiction markers
```

### memex ingest

```bash
memex ingest _raw-sources/pdfs/attention-is-all-you-need.pdf
# → LLM reads the PDF → classifies → writes paper-note → updates index → cross-refs → logs

memex ingest https://example.com/article
# → Downloads URL → saves to web-clippings/ → runs ingest pipeline

memex ingest "I have an assignment due Friday for DS-Algo"
# → LLM classifies as assignment → writes to learning/college/sem-6/assignments.md
```

### memex lint

```bash
memex lint                 # Full lint: contradictions, orphans, stale, gaps
memex lint --contradictions # Only check for contradictions
memex lint --orphans        # Only find orphan pages
memex lint --stale          # Only check for stale claims (>30 days)
memex lint --gaps           # Only suggest missing pages
memex lint --links          # Only check dead links
memex lint --auto-fix       # Attempt to auto-fix discoverable issues
```

### memex index

```bash
memex index                 # Rebuild index.md from all wiki pages
memex index --category research  # Rebuild only research section of index
```

### memex status

```bash
memex status                # Wiki health overview
# Output:
#   Total pages: 156
#   Sources ingested: 23
#   Orphan pages: 4
#   Pages with contradictions: 2
#   Stale pages (>30d): 12
#   Last ingest: 2026-04-30
#   Last lint: 2026-04-29
#   Health score: 87/100
```

### memex skill

```bash
memex skill                 # Print CLAUDE.md / AGENTS.md schema for LLM agents
memex skill --concise       # Print abbreviated skill guide
```

### memex log

```bash
memex log                   # Show all log entries
memex log --last 5          # Last 5 entries
memex log --today           # Today's entries
memex log --category research # Filter by category
memex log --type new        # Filter by operation type
```

## Obsidian Git CLI Integration

```bash
# Manual commit (when auto-commit is off)
cd wiki/
git add -A
git commit -m "memex: $(date +%Y-%m-%d) manual checkpoint"
git push origin main

# Show recent wiki changes
git log --oneline --since="7 days ago"

# Roll back a bad ingest (if LLM made a mistake)
git log --oneline -5
git revert <commit-hash>
```

## Hot Cache Script (Phase 1)

The hot cache pattern from claude-obsidian:

```bash
#!/usr/bin/env bash
# Save to: scripts/hot-cache.sh
# Runs at the end of each Claude Code session
# Writes wiki/hot.md with recent context summary

echo "---" > wiki/hot.md
echo "session: $(date -Iseconds)" >> wiki/hot.md
echo "---" >> wiki/hot.md
echo "" >> wiki/hot.md
echo "# Hot Cache — $(date +%Y-%m-%d)" >> wiki/hot.md
echo "" >> wiki/hot.md

# Get recent activity
echo "## Recent Activity" >> wiki/hot.md
grep "^\[.*UTC\]" wiki/meta/log.md | tail -10 >> wiki/hot.md

echo "" >> wiki/hot.md
echo "## Current Focus" >> wiki/hot.md
# LLM appends current projects and focus areas

echo "Hot cache written to wiki/hot.md"
```

The hot cache is loaded at the start of each new session via `get_summary()`,
providing immediate cross-session context.

## Git Backend Script (Phase 2)

For `wiki` commands that use git as backend:

```bash
#!/usr/bin/env bash
# Save to: scripts/wiki-git-commit.sh
# Used by CLI tools to auto-commit changes

WIKI_DIR="/path/to/memex/wiki"
MESSAGE="$1"

cd "$WIKI_DIR"
git add -A
git commit -m "$MESSAGE"
git push origin main 2>/dev/null || echo "Push failed (offline or no remote)"
```

## qmd Search Integration Script

When qmd is installed, use it from within the LLM's context:

```bash
# The LLM can shell out to qmd for search
qmd search "EliteFolks battle feature architecture" \
  --wiki-path /path/to/memex/wiki/ \
  --limit 5 \
  --format markdown
```

Returns ranked results with file paths, titles, and snippets. The LLM reads the
top results, then drills into specific pages for full context.

## Future Tools

Ideas for CLI expansion:

- `memex graph` — Generate d3-force graph visualization HTML
- `memex export` — Export wiki to static site / PDF
- `memex diff` — Show what changed between two timestamps
- `memex merge` — Interactive merge for conflicting edits
- `memex dedup` — Find and merge duplicate pages
- `memex stats` — Detailed analytics (pages per category, tag frequencies, growth rate)