#!/usr/bin/env bash
# Memex Daily Digest — Generate and display what's due today
# Usage: ./daily-digest.sh [--week]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
WIKI_DIR="$PROJECT_ROOT/wiki"
DIGEST_FILE="$WIKI_DIR/meta/daily-digest.md"

FLAGS=""
if [ "${1:-}" = "--week" ]; then
    FLAGS="--weekly-digest"
    DIGEST_FILE="$WIKI_DIR/meta/weekly-digest.md"
fi

# Run the task extractor
cd "$PROJECT_ROOT/mcp-server"
python3 -c "
import sys
sys.path.insert(0, 'src')
from memex_tasks import TaskExtractor

extractor = TaskExtractor('$WIKI_DIR')
if '$FLAGS' == '--weekly-digest':
    print(extractor.format_weekly_digest())
else:
    print(extractor.format_daily_digest())
"

# Save digest to wiki
echo ""
echo "💾 Digest saved to $DIGEST_FILE"