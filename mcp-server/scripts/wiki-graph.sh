#!/bin/bash
# wiki-graph.sh — Knowledge graph analytics from the CLI
#
# Usage:
#   wiki-graph.sh pagerank [N]       Show top N entities by centrality (default 10)
#   wiki-graph.sh connected          Show connected components
#   wiki-graph.sh dead-ends          Show orphaned entities
#   wiki-graph.sh neighbors <name>   Show entity's connections
#   wiki-graph.sh cluster [N]        Show clusters (default min_size 3)
#   wiki-graph.sh keyword <term>     Fast keyword search
#   wiki-graph.sh referenced [N]     Most referenced entities (default 10)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MCP_DIR="$(dirname "$SCRIPT_DIR")"
PYTHON_PATH=""

if [ -f "$MCP_DIR/.venv/bin/python" ]; then
    PYTHON_PATH="$MCP_DIR/.venv/bin/python"
else
    PYTHON_PATH="python3"
fi

COMMAND="${1:-}"
shift || true

case "$COMMAND" in
    pagerank)
        LIMIT="${1:-10}"
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
from wiki import Wiki
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.pagerank(top_n=int('$LIMIT'))
print(json.dumps(results, indent=2))
"
        ;;
    connected)
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.connected_components()
print(json.dumps(results, indent=2))
"
        ;;
    dead-ends)
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.dead_ends()
print(json.dumps(results, indent=2))
"
        ;;
    neighbors)
        ENTITY="$1"
        DEPTH="${2:-1}"
        if [ -z "$ENTITY" ]; then
            echo "Usage: wiki-graph.sh neighbors <entity> [depth]" >&2
            exit 1
        fi
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.get_entity_neighborhood('$ENTITY', depth=int('$DEPTH'))
print(json.dumps(results, indent=2))
"
        ;;
    cluster)
        MIN_SIZE="${1:-3}"
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.clusters(min_size=int('$MIN_SIZE'))
print(json.dumps(results, indent=2))
"
        ;;
    keyword)
        TERM="$1"
        LIMIT="${2:-10}"
        if [ -z "$TERM" ]; then
            echo "Usage: wiki-graph.sh keyword <term> [limit]" >&2
            exit 1
        fi
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from token_index import TokenIndex
import json

wiki_path = '$MCP_DIR/../wiki'
ti = TokenIndex(wiki_path)
ti.build_from_wiki()
results = ti.search('$TERM', max_results=int('$LIMIT'))
print(json.dumps(results, indent=2))
"
        ;;
    referenced)
        LIMIT="${1:-10}"
        $PYTHON_PATH -c "
import sys
sys.path.insert(0, '$MCP_DIR/src')
from graph_analytics import GraphAnalytics
import json

wiki_path = '$MCP_DIR/../wiki'
ga = GraphAnalytics(wiki_path)
ga.build()
results = ga.most_referenced(top_n=int('$LIMIT'))
print(json.dumps(results, indent=2))
"
        ;;
    -h|--help|help)
        cat <<EOF
wiki-graph.sh — Knowledge graph analytics CLI

Usage:
  wiki-graph.sh pagerank [N]       Show top N entities by centrality (default 10)
  wiki-graph.sh connected          Show connected components
  wiki-graph.sh dead-ends          Show orphaned entities
  wiki-graph.sh neighbors <name>   Show entity's connections
  wiki-graph.sh cluster [N]        Show clusters (default min_size 3)
  wiki-graph.sh keyword <term>     Fast keyword search
  wiki-graph.sh referenced [N]     Most referenced entities (default 10)
  wiki-graph.sh help               Show this help
EOF
        ;;
    *)
        echo "Unknown command: $COMMAND" >&2
        echo "Run 'wiki-graph.sh help' for usage" >&2
        exit 1
        ;;
esac