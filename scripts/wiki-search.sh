#!/usr/bin/env bash
# Memex wiki search — grep-based, pre-qmd Phase 1 tool
# Usage: ./wiki-search.sh "query" [--in titles|content|tags]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIKI_DIR="$(cd "$SCRIPT_DIR/../wiki" && pwd)"
QUERY="${1:-}"
MODE="${2:---in content}"

if [ -z "$QUERY" ]; then
    echo "Usage: wiki-search.sh <query> [--in titles|content|tags]"
    echo "  --in titles   Search in file names"
    echo "  --in content  Full text search (default)"
    echo "  --in tags     Search in frontmatter tags"
    exit 1
fi

# Handle mode argument properly
if [ "$MODE" = "--in" ] && [ -n "${3:-}" ]; then
    MODE="$MODE $3"
fi

# Extract just the mode part for case statement
MODE_TYPE="${MODE%% *}"

case "$MODE_TYPE" in
    titles)
        find "$WIKI_DIR" -name "*.md" \
            -not -path "*/.obsidian/*" \
            -not -path "*/_raw-sources/*" \
            -not -path "*/templates/*" \
            | grep -i "$QUERY" \
            | sed "s|$WIKI_DIR/||"
        ;;
    tags)
        if command -v rg &> /dev/null; then
            rg -l "^tags:.*$QUERY" "$WIKI_DIR" \
                --glob '!*.obsidian/*' --glob '!_raw-sources/*' --glob '!templates/*' \
                | sed "s|$WIKI_DIR/||"
        else
            grep -rl "^tags:.*$QUERY" "$WIKI_DIR" \
                --include="*.md" \
                | grep -v ".obsidian" | grep -v "_raw-sources" | grep -v "templates" \
                | sed "s|$WIKI_DIR/||"
        fi
        ;;
    content|*)
        if command -v rg &> /dev/null; then
            rg -i "$QUERY" "$WIKI_DIR" \
                --type md \
                --glob '!*.obsidian/*' --glob '!_raw-sources/*' --glob '!templates/*' \
                --max-count 20 --line-number --heading --color always \
                || echo "No results found for '$QUERY'"
        else
            grep -rni "$QUERY" "$WIKI_DIR" \
                --include="*.md" \
                | grep -v ".obsidian" | grep -v "_raw-sources" | grep -v "templates" \
                | head -20 \
                || echo "No results found for '$QUERY'"
        fi
        ;;
esac