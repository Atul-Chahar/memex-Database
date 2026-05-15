# Contributing to Memex

Thank you for your interest in contributing to Memex. This document covers how to work with the codebase, submit changes, and what we expect from contributors.

## Codebase Overview

```
memex/
├── wiki/               # The actual wiki — markdown files (don't modify _raw-sources/)
├── mcp-server/        # MCP server (11 tools, semantic search, knowledge graph)
├── memex-api/         # FastAPI REST API (10 route groups)
│   ├── routers/        # API route handlers
│   ├── middleware/     # Auth + rate limiting
│   └── main.py         # FastAPI app
├── web-ui/            # Next.js 16 web UI
│   ├── src/app/       # Next.js App Router pages
│   └── src/lib/       # API client + types
└── docker-compose.yml # Full stack Docker setup
```

## Development Setup

```bash
# Clone and enter
git clone https://github.com/Atul-Chahar/memex.git
cd memex

# API
cd memex-api
pip install -r requirements.txt
python main.py

# Web UI
cd web-ui
npm install
npm run dev
```

Or use Docker:

```bash
docker compose up
```

## Testing

### API Tests (pytest)

```bash
cd memex-api
pip install -r requirements.txt
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=. --cov-report=term-missing
```

### Web UI Tests (Playwright)

```bash
cd web-ui
npm install
npx playwright install chromium
npm test

# UI mode
npm run test:ui
```

## Code Style

### Python (memex-api/)

- **Format**: Black (line-length: 100)
- **Import sorting**: isort
- **Type hints**: Required on all public functions
- **Docstrings**: Google style for modules and classes

```python
def semantic_search(q: str, top_k: int = 10) -> list[dict]:
    """Run semantic search over the wiki.

    Args:
        q: Query string.
        top_k: Maximum number of results to return.

    Returns:
        List of result dicts with page_id, score, and text.

    Raises:
        ValueError: If query string is empty.
    """
    if not q:
        raise ValueError("Query string cannot be empty")
    ...
```

### TypeScript (web-ui/)

- **Format**: ESLint (Next.js config) + Prettier
- Run `npm run lint` before committing
- No `any` types — use proper generics or `unknown`

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(pages): add DELETE endpoint with trash support
fix(search): fallback to keyword when vector store unavailable
docs(readme): update architecture diagram
test(pages): add tests for validation errors
refactor(api): extract _page_from_file helper
```

## What to Contribute

### High Priority

1. **Bug fixes** — If you find a bug, fix it and add a test.
2. **Test coverage** — Expand test coverage for untested paths.
3. **Documentation** — Missing docs, unclear comments, typo fixes.
4. **MCP tools** — Additional MCP tool implementations.

### Medium Priority

5. **Performance** — Query optimization, caching, async improvements.
6. **Error handling** — Better error messages, edge case coverage.
7. **Docker polish** — Multi-stage builds, smaller images, better health checks.

### Lower Priority (but welcome)

8. **New features** — Open an issue first to discuss before building.
9. **UI improvements** — Better UX, new pages, visual polish.
10. **Platform support** — Windows, additional Linux distros, mobile.

## Before Submitting

- [ ] All tests pass (`pytest tests/` and `npm test`)
- [ ] `npm run lint` passes in web-ui
- [ ] No new `console.log` statements in production code
- [ ] New endpoints have corresponding tests
- [ ] Configuration and secrets documented (no hardcoding)
- [ ] Git history is clean (no SESSION.md, planning/*, debug screenshots)

## How to Submit

1. **Fork** the repository
2. **Create a feature branch**: `git checkout -b feat/my-feature`
3. **Make your changes** — write tests, update docs
4. **Run the pre-PR check** (if available): `./scripts/pre-pr-check.sh`
5. **Commit**: `git commit -m "feat(scope): description"`
6. **Push**: `git push origin feat/my-feature`
7. **Open a Pull Request** on GitHub

## What Happens Next

- CI runs automatically (tests, lint)
- A maintainer reviews within 1-2 weeks
- Feedback or approval — respond promptly
- Your code is merged and shipped

## Good PRs

A good PR is:
- **Small** — ideally <200 lines, <400 max
- **Focused** — one change per PR
- **Tested** — new functionality covered by tests
- **Documented** — README, docstrings, or inline comments updated
- **Honest** — if there's a known limitation, say so

## Issues

- **Bug reports**: Include OS, Python/Node version, steps to reproduce, expected vs actual behavior
- **Feature requests**: Describe the problem you're solving and why it matters for Memex's goals
- **Questions**: Open a Discussion first — issues are for bugs and features

## Code of Conduct

Be respectful. Memex is a technical project. Disagreements are fine; disrespect is not.

## Personal Artifacts — Don't Include

Never commit these:

```
❌ SESSION.md, NOTES.md, TODO.md, planning/*
❌ screenshots/debug-*.png, screenshots/test-*.png
❌ test-manual.js, scratch-test.py
❌ .env, .env.local, config/local.json
❌ *.log, debug.log, core dumps
❌ node_modules/, dist/, build/
```

See `.gitignore` for the full list.

## Licensing

By contributing, you agree your code will be licensed under the MIT License.

---

*Questions? Open a GitHub Discussion.*