#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIKI_DIR="$SCRIPT_DIR/../wiki"

echo "=== Memex Wiki Status ==="
echo ""

TOTAL=$(find "$WIKI_DIR" -name "*.md" -not -path "*/.obsidian/*" -not -path "*/templates/*" | wc -l)
echo "Total pages: $TOTAL"

echo ""
echo "Pages by category:"
for dir in "$WIKI_DIR"/*/; do
    name=$(basename "$dir")
    if [ "$name" != ".obsidian" ] && [ "$name" != "templates" ] && [ "$name" != "meta" ] && [ "$name" != "_raw-sources" ]; then
        count=$(find "$dir" -name "*.md" 2>/dev/null | wc -l)
        echo "  $name: $count"
    fi
done

LOG_FILE="$WIKI_DIR/meta/log.md"
if [ -f "$LOG_FILE" ]; then
    echo ""
    echo "Recent activity (last 5):"
    grep "^\[.*UTC\]" "$LOG_FILE" | tail -5 | while IFS= read -r line; do
        echo "  $line"
    done
fi

echo ""
echo "Potential orphans (check with /memex-lint for accuracy):"
ORPHANS=0
for md in $(find "$WIKI_DIR" -name "*.md" -not -path "*/.obsidian/*" -not -path "*/templates/*" -not -path "*/meta/*" -not -path "*/_raw-sources/*"); do
    rel=$(echo "$md" | sed "s|$WIKI_DIR/||")
    page_id=$(basename "$md" .md)
    if ! grep -rq "\[\[$page_id\]\]" "$WIKI_DIR" --include="*.md" 2>/dev/null | grep -v "$rel" > /dev/null 2>&1; then
        ORPHANS=$((ORPHANS + 1))
        if [ $ORPHANS -le 5 ]; then
            echo "  $rel"
        fi
    fi
done
echo "  ... ($ORPHANS potential orphans, run /memex-lint for full analysis)"