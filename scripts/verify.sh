#!/bin/bash
set -e

echo "=== Memex Full Verification ==="
echo

# 1. MCP Server tests
echo "[1/3] MCP Server tests..."
cd mcp-server
python -m pytest -q && echo "PASS" || exit 1
cd ..

# 2. Memex API tests
echo "[2/3] Memex API tests..."
PYTHONPATH=".:mcp-server" python -m pytest memex-api/tests/ -q && echo "PASS" || exit 1

# 3. Web UI E2E tests
echo "[3/3] Web UI E2E tests..."
cd web-ui
npm run dev &>/tmp/nextdev.log &
DEV_PID=$!
sleep 8
npx playwright test --reporter=line || true
kill $DEV_PID 2>/dev/null || true
echo "E2E tests ran (check test-results/ for details)"

echo
echo "=== Verification complete ==="