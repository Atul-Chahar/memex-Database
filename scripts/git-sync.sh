#!/usr/bin/env bash
# Auto-commit wiki changes to git
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIKI_DIR="$SCRIPT_DIR/.."

cd "$WIKI_DIR"

if [ -z "$(git status --porcelain)" ]; then
    echo "No changes to commit."
    exit 0
fi

git add -A
git commit -m "memex: auto-commit $(date +%Y-%m-%d_%H:%M:%S)"
echo "✅ Changes committed."