# Memex MCP Server

MCP server that exposes Memex wiki tools to any AI agent — Claude Code, Codex, Cursor, etc.

## Setup

```bash
cd mcp-server
pip install -e ".[dev]"
```

## Usage

```bash
# Run the MCP server (stdio transport)
memex-mcp

# Or directly
python src/server.py
```

## Configuration

Edit `config.yaml`:

- **wiki_path** — path to the wiki directory (relative or absolute)
- **llm_provider** — `claude`, `openai`, or `ollama`
- **llm_model** — model ID for the LLM
- **llm_api_key** — `env:ANTHROPIC_API_KEY` (reads from environment variable)
- **ollama_host** — Ollama server URL (for local LLM)
- **embeddings_model** — embedding model for future semantic search
- **log_level** — `debug`, `info`, `warning`, or `error`

## MCP Server Connection

In your AI agent's MCP configuration:

```json
{
  "mcpServers": {
    "memex": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/home/omarchy/Projects/LLM_database_DAM/mcp-server"
    }
  }
}
```

## Tools

### Read Tools

- **get_summary** — user overview + recent session context
- **get_section** — read any wiki page or directory listing
- **get_wiki_index** — full wiki index/catalog
- **list_categories** — top-level categories with page counts
- **get_today_tasks** — tasks/deadlines due today
- **get_recent_activity** — recent log entries
- **search_wiki** — full-text search across all pages

### Write Tools

- **add_entry** — timestamped content appended to category notes
- **write_page** — create or overwrite a full wiki page

### Lint Tools

- **lint_wiki** — health check: orphans, stale pages, contradictions, missing frontmatter
- **check_links** — broken/dead [[wikilinks]] across the wiki