#!/usr/bin/env bash
# View recent wiki activity from log.md
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIKI_DIR="$SCRIPT_DIR/../wiki"
LOG_FILE="$WIKI_DIR/meta/log.md"
LAST="${1:-10}"

if [ ! -f "$LOG_FILE" ]; then
    echo "No log.md found at $LOG_FILE"
    exit 1
fi

grep "^\[.*UTC\]" "$LOG_FILE" | tail -"$LAST"