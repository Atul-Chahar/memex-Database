#!/usr/bin/env bash
# Write hot cache at end of session for cross-session context
# Usage: ./hot-cache-write.sh "Session summary text"
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
WIKI_DIR="$SCRIPT_DIR/../wiki"
HOT_FILE="$WIKI_DIR/hot.md"
SUMMARY="${1:-Session completed.}"

cat > "$HOT_FILE" <<HOTEOF
---
id: hot
title: "Hot Cache — $(date +%Y-%m-%d)"
type: system
category: system
updated: $(date -u +"%Y-%m-%d %H:%M UTC")
---

# Hot Cache — $(date +%Y-%m-%d)

## What Was Discussed
$SUMMARY

## Files Touched
(recorded by Claude Code)

## Key Decisions
(to be filled by agent)
HOTEOF

echo "Hot cache written to $HOT_FILE"