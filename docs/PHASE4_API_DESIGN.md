# Phase 4 REST API Design — Memex Personal Knowledge Wiki

## Status

Draft — Phase 4 implementation target.

---

## Overview

Phase 4 adds a **REST API layer** on top of the existing Python FastMCP server, enabling a Next.js + Tailwind web UI to consume all Memex capabilities programmatically. The Python MCP server (`mcp-server/src/server.py`) with its 57 tools across 13 modules remains the authoritative backend; the REST API wraps those modules as HTTP endpoints.

```
┌─────────────┐      HTTP/REST       ┌──────────────────┐      Python
│ Next.js     │ ─────────────────────▶│  REST API Server │ ─────────▶ MCP Server
│ Web UI      │◀───────────────────── │  (FastAPI)       │◀────────  57 tools
└─────────────┘      JSON             └──────────────────┘   stdio/file
                                               │
                                    ┌──────────┴──────────┐
                                    │  SQLite (vectors)   │
                                    │  File system (wiki) │
                                    └─────────────────────┘
```

### Design Principles

1. **Wrap, don't rewrite** — The REST API is a thin HTTP adapter over existing Python modules
2. **Local-first** — No cloud dependency; runs on localhost
3. **API key auth** — Simple `X-API-Key` header for local use
4. **REST semantics** — Proper HTTP methods, status codes, response envelopes
5. **Privacy-first** — No telemetry, all data stays local

---

## Authentication

### API Key Authentication

All endpoints (except `/health`) require an API key passed via header:

```
X-API-Key: memex_live_your_secret_key_here
```

**Key generation:** On first startup, generate a random 32-byte key and store in `~/.memex/api_key`. Alternatively, set `MEMEX_API_KEY` environment variable.

**Validation:** Check against stored hash (SHA-256). Never log the raw key.

### Rate Limiting

| Tier | Limit | Window | Scope |
|------|-------|--------|-------|
| Default | 120 req | 1 min | per API key |
| Write operations (`POST`, `PUT`, `PATCH`, `DELETE`) | 30 req | 1 min | per API key |
| Search operations (`/search/*`, `/semantic/*`) | 60 req | 1 min | per API key |

Rate limit headers returned on every response:

```
X-RateLimit-Limit: 120
X-RateLimit-Remaining: 117
X-RateLimit-Reset: 1715400000
```

When exceeded → `429 Too Many Requests` with `Retry-After` header.

---

## Response Format

### Success Response (single resource)

```json
{
  "data": {
    "id": "page-abc-123",
    "title": "EliteFolks Project",
    "path": "projects/elitefolks",
    "type": "project",
    "category": "projects",
    "status": "in-progress",
    "created": "2026-04-10T10:30:00Z",
    "updated": "2026-05-01T14:22:00Z",
    "tags": ["gaming", "social", "flutter"],
    "cross_refs": {
      "people": ["person-atul-chahar"],
      "projects": [],
      "topics": ["topic-gaming", "topic-flutter"]
    }
  },
  "meta": {}
}
```

### Success Response (collection)

```json
{
  "data": [
    { "id": "page-abc", "title": "..." },
    { "id": "page-def", "title": "..." }
  ],
  "meta": {
    "total": 142,
    "page": 1,
    "per_page": 20,
    "total_pages": 8
  },
  "links": {
    "self": "/api/v1/pages?page=1&per_page=20",
    "next": "/api/v1/pages?page=2&per_page=20",
    "prev": null,
    "last": "/api/v1/pages?page=8&per_page=20"
  }
}
```

### Error Response

```json
{
  "error": {
    "code": "not_found",
    "message": "Page 'projects/nonexistent' not found",
    "details": [
      {
        "field": "path",
        "message": "No page exists at this path",
        "code": "page_not_found"
      }
    ]
  }
}
```

### HTTP Status Codes Used

| Code | When to use |
|------|-------------|
| `200 OK` | GET, PUT, PATCH succeeded (with body) |
| `201 Created` | POST created a new resource |
| `204 No Content` | DELETE succeeded (no body) |
| `400 Bad Request` | Malformed JSON, invalid parameters |
| `401 Unauthorized` | Missing or invalid API key |
| `403 Forbidden` | Valid key but insufficient permissions |
| `404 Not Found` | Resource doesn't exist |
| `409 Conflict` | Duplicate creation attempt |
| `422 Unprocessable Entity` | Valid JSON but semantic errors |
| `429 Too Many Requests` | Rate limit exceeded |
| `500 Internal Server Error` | Unexpected failure (never expose details) |
| `503 Service Unavailable` | MCP server unreachable |

---

## Endpoint Inventory

### Base URL: `/api/v1`

---

## Pages (CRUD)

### `GET /pages`

List all wiki pages with filtering, sorting, pagination.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `per_page` | int | 20 | Results per page (max 100) |
| `category` | string | — | Filter by category (e.g. `personal`, `research`) |
| `type` | string | — | Filter by type (e.g. `journal`, `project`, `paper-note`) |
| `status` | string | — | Filter by status (e.g. `in-progress`, `final`) |
| `tag` | string | — | Filter by tag (exact match) |
| `sort` | string | `-updated` | Sort field prefix `-` for desc (e.g. `title`, `-updated`, `created`) |
| `q` | string | — | Full-text search filter on titles and content |

**Response:** `200 OK` — collection with pagination

**Pagination type:** Offset-based (users expect page numbers for browsing)

---

### `GET /pages/:id`

Get a single page by ID (e.g. `projects/elitefolks`).

**Path:** ID is the page path without `.md` extension, kebab-case normalized.

**Response:** `200 OK` with full page object including frontmatter and markdown body.

**Fields in response:**

```json
{
  "id": "projects/elitefolks",
  "title": "EliteFolks",
  "path": "projects/elitefolks",
  "type": "project",
  "category": "projects",
  "status": "in-progress",
  "rev": 14,
  "created": "2026-03-15T10:00:00Z",
  "updated": "2026-05-01T14:22:00Z",
  "tags": ["gaming", "social", "flutter"],
  "cross_refs": { "people": [], "projects": [], "topics": ["topic-gaming"] },
  "source": null,
  "source_type": null,
  "body": "## Summary\n\nEliteFolks is...",
  "frontmatter": { "title": "EliteFolks", "type": "project", ... }
}
```

**Errors:** `404 Not Found` if page doesn't exist.

---

### `POST /pages`

Create a new wiki page.

**Request body:**

```json
{
  "path": "projects/new-project",
  "title": "New Project",
  "type": "project",
  "category": "projects",
  "status": "draft",
  "tags": ["flutter", "mobile"],
  "cross_refs": {
    "people": ["person-jane-doe"],
    "projects": [],
    "topics": []
  },
  "body": "## Summary\n\nProject description..."
}
```

**Validation:**
- `path` is required, must be valid (no `..`, no absolute paths, max 512 chars)
- `title` is required (1-200 chars)
- `type` must be one of the valid page types
- `body` is required (min 10 chars)
- Frontmatter is auto-generated from fields

**Response:** `201 Created` with `Location: /api/v1/pages/projects/new-project`

**Errors:**
- `409 Conflict` if page already exists
- `422 Unprocessable Entity` if validation fails

---

### `PUT /pages/:id`

Full replacement of a page. Passes through `quality_gate.check()` before writing.

**Request body:** Same shape as POST (full page object required).

**Response:** `200 OK` with updated page.

**Errors:** `404 Not Found`, `422` if quality gate fails (returned in `error.details`).

---

### `PATCH /pages/:id`

Partial update — only fields present in body are updated.

**Request body:** Any subset of POST fields.

```json
{
  "status": "final",
  "tags": ["gaming", "social"]
}
```

**Response:** `200 OK` with updated page.

**Errors:** `404 Not Found`, `422` validation errors.

---

### `DELETE /pages/:id`

Delete a wiki page (moves to `.trash/` directory, not permanent until trash emptied).

**Response:** `204 No Content`

**Errors:** `404 Not Found`

---

### `GET /pages/:id/history`

Get revision history for a page from `meta/log.md`.

**Response:** `200 OK`

```json
{
  "data": [
    {
      "timestamp": "2026-05-01T14:22:00Z",
      "action": "update",
      "description": "Status changed to final"
    },
    {
      "timestamp": "2026-04-28T10:15:00Z",
      "action": "new",
      "description": "Page created"
    }
  ],
  "meta": { "total": 2 }
}
```

---

## Search

### `GET /search`

Full-text search (keyword/BF25).

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `q` | string | **required** | Search query |
| `limit` | int | 10 | Max results (max 50) |

**Response:** `200 OK`

```json
{
  "data": [
    {
      "rank": 1,
      "page_id": "projects/elitefolks",
      "title": "EliteFolks",
      "snippet": "...gaming social platform for Indian college students...",
      "score": 0.94,
      "path": "projects/elitefolks",
      "updated": "2026-05-01T14:22:00Z"
    }
  ],
  "meta": {
    "query": "gaming social platform",
    "total": 1,
    "method": "keyword"
  }
}
```

---

### `GET /search/semantic`

Semantic/embedding-based search.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `q` | string | **required** | Natural language query |
| `limit` | int | 10 | Max results (max 50) |

**Response:** Same shape as `/search` with `method: "semantic"` or `method: "hybrid"`.

---

### `GET /search/hybrid`

Combined keyword + semantic search (recommended default).

**Query parameters:** Same as `/search/semantic`.

**Response:** `method: "hybrid"`, `keyword_weight: 0.4`, `semantic_weight: 0.6`.

---

### `POST /search/index/rebuild`

Trigger a full semantic search index rebuild.

**Response:** `202 Accepted`

```json
{
  "data": {
    "status": "indexing",
    "pages_indexed": 0,
    "started_at": "2026-05-13T10:00:00Z"
  },
  "meta": {},
  "message": "Index rebuild started in background"
}
```

---

## Knowledge Graph

### `GET /graph`

Get full knowledge graph overview stats.

**Response:** `200 OK`

```json
{
  "data": {
    "total_entities": 342,
    "total_relationships": 1204,
    "entity_types": {
      "person": 45,
      "organization": 23,
      "concept": 89,
      "location": 12,
      "topic": 173
    },
    "pages_indexed": 87,
    "built_at": "2026-05-13T09:00:00Z"
  }
}
```

---

### `GET /graph/entities`

List all entities with optional filtering.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | string | — | Filter by entity type (person, organization, concept, etc.) |
| `page` | int | 1 | Page number |
| `per_page` | int | 50 | Results per page (max 200) |

**Response:** `200 OK` — collection with entity objects.

```json
{
  "data": [
    {
      "name": "Atul Chahar",
      "type": "person",
      "mention_count": 24,
      "pages": ["projects/elitefolks", "people/contacts/atul-chahar"],
      "connections": ["organization-IIT Delhi", "concept-AI tutoring"]
    }
  ],
  "meta": { "total": 342, "page": 1, "per_page": 50, "total_pages": 7 }
}
```

**Pagination:** Offset-based (users browse entities).

---

### `GET /graph/entities/:name`

Get detailed info about a specific entity.

**Response:** `200 OK`

```json
{
  "data": {
    "name": "Atul Chahar",
    "type": "person",
    "mention_count": 24,
    "pages": ["projects/elitefolks", "people/contacts/atul-chahar"],
    "connections": [
      { "entity": "organization-IIT Delhi", "relationship": "studied_at", "confidence": 0.95 },
      { "entity": "concept-AI tutoring", "relationship": "interested_in", "confidence": 0.88 }
    ],
    "contexts": [
      { "page": "projects/elitefolks", "snippet": "...Atul Chahar founded..." }
    ]
  }
}
```

**Errors:** `404 Not Found` if entity not in graph.

---

### `GET /graph/entities/:name/network`

Get the local subgraph around an entity.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `depth` | int | 1 | Expansion depth (1–3, max 3) |

**Response:** `200 OK`

```json
{
  "data": {
    "center": "Atul Chahar",
    "depth": 1,
    "nodes": [
      { "id": "Atul Chahar", "type": "person" },
      { "id": "IIT Delhi", "type": "organization" },
      { "id": "EliteFolks", "type": "concept" }
    ],
    "edges": [
      { "source": "Atul Chahar", "target": "IIT Delhi", "relationship": "studied_at", "confidence": 0.95 },
      { "source": "Atul Chahar", "target": "EliteFolks", "relationship": "founder_of", "confidence": 0.99 }
    ]
  }
}
```

---

### `GET /graph/path`

Find shortest connection path between two entities.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `source` | string | **required** | Starting entity name |
| `target` | string | **required** | Target entity name |

**Response:** `200 OK`

```json
{
  "data": {
    "path": ["Atul Chahar", "EliteFolks", "gaming social platform", "Indian college students"],
    "length": 4
  }
}
```

**Errors:** `404 Not Found` with `code: "no_path_found"` if no path exists.

---

### `GET /graph/analytics/pagerank`

Get most central entities by PageRank.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | 10 | Number of top entities (max 100) |

**Response:** `200 OK`

```json
{
  "data": [
    { "entity": "EliteFolks", "score": 0.234, "rank": 1 },
    { "entity": "Atul Chahar", "score": 0.187, "rank": 2 },
    { "entity": "Flutter", "score": 0.142, "rank": 3 }
  ],
  "meta": { "total_entities": 342 }
}
```

---

### `GET /graph/analytics/clusters`

Get entity clusters (co-occurring entities).

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `min_size` | int | 3 | Minimum cluster size to include |

**Response:** `200 OK`

```json
{
  "data": [
    {
      "cluster_id": 1,
      "members": ["EliteFolks", "gaming", "Indian college students", "social platform"],
      "size": 4,
      "coherence": 0.87
    }
  ],
  "meta": { "total_clusters": 12 }
}
```

---

### `GET /graph/analytics/dead-ends`

Find entities with no connections (orphan entities in graph).

**Response:** `200 OK`

```json
{
  "data": [
    { "entity": "Old Project X", "type": "concept", "pages": ["projects/old-x"] }
  ],
  "meta": { "total_dead_ends": 3 }
}
```

---

### `GET /graph/analytics/most-referenced`

Find entities appearing across the most pages.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `limit` | int | 10 | Number of top entities (max 100) |

**Response:** `200 OK` — Same shape as `/graph/analytics/pagerank`.

---

## Citations

### `GET /citations/page/:id`

Extract all citations from a specific page.

**Response:** `200 OK`

```json
{
  "data": {
    "page_id": "research/papers/transformer-architecture",
    "total": 4,
    "citations": [
      {
        "claim": "Transformers use self-attention mechanism",
        "source_id": "vaswani-2017-attention",
        "source_type": "paper",
        "confidence": 0.95,
        "line_number": 42
      }
    ]
  }
}
```

---

### `GET /citations/page/:id/validate`

Validate citations for a page.

**Response:** `200 OK`

```json
{
  "data": {
    "page_id": "research/papers/transformer-architecture",
    "total": 4,
    "valid": 3,
    "invalid": 1,
    "results": [
      { "source_id": "vaswani-2017-attention", "valid": true, "confidence": 0.95 },
      { "source_id": "nonexistent-source", "valid": false, "confidence": 0.0 }
    ]
  }
}
```

---

### `GET /citations/graph/:id`

Get citation network for a page (incoming + outgoing citations).

**Response:** `200 OK`

```json
{
  "data": {
    "page_id": "research/papers/transformer-architecture",
    "incoming": [
      { "page_id": "research/notes/ai-overview", "confidence": 0.88 }
    ],
    "outgoing": [
      { "page_id": "research/papers/bert-paper", "confidence": 0.92 }
    ]
  }
}
```

---

### `GET /citations/missing`

Find all pages with missing citations (no outgoing references).

**Response:** `200 OK`

```json
{
  "data": {
    "count": 5,
    "pages": [
      { "page_id": "projects/old-idea", "reason": "no outgoing citations" }
    ]
  }
}
```

---

### `GET /citations/stats`

Get overall citation health statistics.

**Response:** `200 OK`

```json
{
  "data": {
    "total_citations": 342,
    "valid_citations": 310,
    "invalid_citations": 32,
    "health": "needs_attention"
  }
}
```

---

## Quality & Lint

### `GET /quality/score`

Calculate overall wiki health score (0–100).

**Response:** `200 OK`

```json
{
  "data": {
    "score": 78,
    "grade": "C",
    "components": {
      "frontmatter_completeness": { "score": 85, "max": 100 },
      "link_integrity": { "score": 90, "max": 100 },
      "freshness": { "score": 65, "max": 100 },
      "cross_reference_density": { "score": 75, "max": 100 },
      "activity_level": { "score": 80, "max": 100 }
    },
    "total_pages": 87,
    "calculated_at": "2026-05-13T10:00:00Z"
  }
}
```

---

### `POST /quality/check`

Validate content against quality gates before writing.

**Request body:**

```json
{
  "content": "---\ntitle: Test Page\n...\n---\n\n## Content here..."
}
```

**Response:** `200 OK`

```json
{
  "data": {
    "passed": false,
    "score": 65,
    "issues": [
      { "field": "frontmatter", "code": "MISSING_REQUIRED", "message": "Missing required field: category" }
    ],
    "warnings": [
      { "field": "body", "code": "SHORT_CONTENT", "message": "Content is shorter than 100 chars" }
    ]
  }
}
```

---

### `GET /lint`

Run full wiki health check (orphans, stale, missing frontmatter, broken links, contradictions).

**Response:** `200 OK`

```json
{
  "data": {
    "total_pages": 87,
    "issues": [
      {
        "type": "ORPHAN",
        "severity": "warning",
        "page": "projects/old-x",
        "message": "No inbound links to this page"
      },
      {
        "type": "MISSING-FRONTMATTER",
        "severity": "error",
        "page": "notes/untitled",
        "message": "Page has no YAML frontmatter"
      },
      {
        "type": "BROKEN_LINK",
        "severity": "error",
        "page": "projects/elitefolks",
        "message": "[[projects/nonexistent]] resolves to no existing page"
      }
    ],
    "summary": {
      "errors": 2,
      "warnings": 5,
      "info": 3
    }
  }
}
```

---

### `GET /lint/links`

Check only for broken wikilinks.

**Response:** `200 OK`

```json
{
  "data": {
    "total_pages_scanned": 87,
    "broken_links": [
      { "link": "projects/nonexistent", "source_page": "projects/elitefolks", "line": 45 }
    ],
    "count": 1
  }
}
```

---

## Calendar & Tasks

### `GET /tasks/today`

Get all tasks due today (from wiki + calendar).

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `date` | string | today (YYYY-MM-DD) | Override date |

**Response:** `200 OK`

```json
{
  "data": {
    "date": "2026-05-13",
    "tasks": [
      {
        "id": "task-cs401-assignment3",
        "title": "CS-401: Compiler Design Assignment 3",
        "source": "tasks/assignments.md",
        "deadline": "2026-05-13",
        "status": "pending",
        "priority": "high"
      }
    ],
    "calendar_events": [
      {
        "id": "cal-event-123",
        "title": "Team standup",
        "start": "2026-05-13T09:00:00Z",
        "end": "2026-05-13T09:30:00Z"
      }
    ]
  }
}
```

---

### `GET /schedule`

Get unified schedule (wiki deadlines + calendar events) for upcoming days.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `days` | int | 7 | Number of days forward (max 30) |

**Response:** `200 OK`

```json
{
  "data": {
    "items": [
      {
        "type": "deadline",
        "title": "CS-401 Assignment 3",
        "date": "2026-05-13",
        "source": "tasks/assignments.md"
      },
      {
        "type": "event",
        "title": "Team standup",
        "date": "2026-05-13T09:00:00Z",
        "source": "google_calendar"
      }
    ],
    "calendar_synced_at": "2026-05-13T08:00:00Z"
  }
}
```

---

### `POST /calendar/deadline`

Push a wiki deadline to Google Calendar.

**Request body:**

```json
{
  "title": "CS-401 Assignment 3 Due",
  "deadline": "2026-05-13T23:59:00Z",
  "page_id": "tasks/assignments.md"
}
```

**Response:** `201 Created`

```json
{
  "data": {
    "calendar_event_id": "cal_abc123",
    "title": "CS-401 Assignment 3 Due",
    "deadline": "2026-05-13T23:59:00Z",
    "page_id": "tasks/assignments.md"
  }
}
```

---

### `GET /calendar/events`

Pull upcoming events from Google Calendar.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `days_ahead` | int | 7 | Days forward to look |

**Response:** `200 OK`

```json
{
  "data": {
    "events": [
      {
        "id": "cal_abc123",
        "title": "Team standup",
        "start": "2026-05-13T09:00:00Z",
        "end": "2026-05-13T09:30:00Z",
        "location": null
      }
    ],
    "count": 1
  }
}
```

---

## Background & Daemon

### `POST /daemon/health-check`

Trigger a comprehensive health check.

**Response:** `202 Accepted`

```json
{
  "data": {
    "total_pages": 87,
    "orphan_pages": 3,
    "stale_pages": 5,
    "missing_frontmatter": 1,
    "run_at": "2026-05-13T10:00:00Z"
  }
}
```

---

### `POST /daemon/reindex`

Rebuild `meta/index.md` from all wiki pages.

**Response:** `202 Accepted`

```json
{
  "data": {
    "total_pages": 87,
    "categories_indexed": 12,
    "run_at": "2026-05-13T10:00:00Z"
  }
}
```

---

### `GET /daemon/notifications`

Get daemon notifications.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `unread_only` | bool | false | Filter to unread only |

**Response:** `200 OK`

```json
{
  "data": [
    {
      "id": "notif-001",
      "title": "Stale Pages Found",
      "message": "5 pages not updated in 30+ days",
      "severity": "warning",
      "read": false,
      "created_at": "2026-05-13T08:00:00Z"
    }
  ]
}
```

---

### `POST /daemon/notifications/:id/read`

Mark a notification as read.

**Response:** `204 No Content`

---

### `POST /daemon/contradictions/scan`

Scan for contradictory claims across pages.

**Response:** `202 Accepted`

```json
{
  "data": {
    "pages_scanned": 87,
    "contradictions_found": 2,
    "contradictions": [
      {
        "type": "sentiment_conflict",
        "entity": "PIKA-FORGE",
        "page_a": "projects/pika-forge",
        "claim_a": "Targeting PyTorch-only support",
        "page_b": "ideas/feature-ideas",
        "claim_b": "Should support JAX and TensorFlow"
      }
    ]
  }
}
```

---

### `POST /daemon/concepts/distill`

Discover new page ideas from entity clusters.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `min_cluster_size` | int | 3 | Minimum cluster size |

**Response:** `202 Accepted`

```json
{
  "data": {
    "clusters_found": 12,
    "page_suggestions": [
      {
        "suggested_title": "CI/CD Pipeline",
        "cluster_members": ["CI/CD", "GitHub Actions", "deployment"],
        "confidence": 0.82
      }
    ]
  }
}
```

---

### `POST /daemon/stale-pages`

Find pages not updated recently.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `days` | int | 30 | Stale threshold |

**Response:** `200 OK`

```json
{
  "data": [
    { "page_id": "people/mentors", "last_updated": "2026-01-15", "days_stale": 118 }
  ]
}
```

---

## Content Ingestion

### `POST /ingest/url`

Fetch a URL and save to wiki.

**Request body:**

```json
{
  "url": "https://example.com/article",
  "folder": "research/inbox"
}
```

**Response:** `201 Created`

```json
{
  "data": {
    "page_id": "research/inbox/example-com-article",
    "title": "Example Article",
    "url": "https://example.com/article",
    "folder": "research/inbox",
    "chars_saved": 4200,
    "fetch_time_seconds": 1.2
  }
}
```

---

### `POST /ingest/text`

Quick-capture a text note/quote.

**Request body:**

```json
{
  "content": "This is a great quote from a book...",
  "category": "learning"
}
```

**Response:** `201 Created`

```json
{
  "data": {
    "stored_in": "learning/notes.md",
    "timestamp": "2026-05-13T10:30:00Z"
  }
}
```

---

## LLM / Model Management

### `GET /llm/status`

Get status of all LLM providers and cost tracking.

**Response:** `200 OK`

```json
{
  "data": {
    "providers": {
      "anthropic": { "available": true, "latency_ms": 850 },
      "openai": { "available": true, "latency_ms": 620 }
    },
    "models": {
      "lint": "claude-sonnet-4-20250514",
      "query": "claude-haiku-4-20250514",
      "synthesis": "claude-opus-4-20250514"
    },
    "cost": {
      "total_spent_usd": 2.34,
      "input_tokens": 45000,
      "output_tokens": 12000
    }
  }
}
```

---

### `PATCH /llm/models/:operation`

Hot-swap model for a specific operation.

**Request body:**

```json
{
  "model_key": "haiku"
}
```

**Valid operations:** `lint`, `ingest`, `query`, `synthesis`, `entity_extract`, `default`

**Response:** `200 OK`

```json
{
  "data": {
    "operation": "lint",
    "previous_model": "claude-sonnet-4-20250514",
    "new_model": "claude-haiku-4-20250514"
  }
}
```

**Errors:** `422 Unprocessable Entity` if model or operation invalid.

---

### `GET /llm/models`

List all available models across configured providers.

**Response:** `200 OK`

```json
{
  "data": [
    {
      "name": "claude-haiku-4-20250514",
      "provider": "anthropic",
      "context_window": 200000,
      "price_per_1k_input": 0.0008,
      "price_per_1k_output": 0.004
    }
  ]
}
```

---

### `POST /llm/call`

Direct LLM call through the router.

**Request body:**

```json
{
  "operation": "synthesis",
  "prompt": "Summarize the key points from the EliteFolks project page",
  "system": "You are a helpful assistant."
}
```

**Response:** `200 OK`

```json
{
  "data": {
    "content": "EliteFolks is a gaming social platform...",
    "model": "claude-opus-4-20250514",
    "provider": "anthropic",
    "latency_ms": 1234.5,
    "input_tokens": 450,
    "output_tokens": 180,
    "cost_usd": 0.0021
  }
}
```

---

## Index & Summary

### `GET /index`

Get the master wiki index (`meta/index.md`).

**Response:** `200 OK` — Full index as structured data.

```json
{
  "data": {
    "categories": [
      {
        "name": "projects",
        "path": "projects",
        "page_count": 5,
        "pages": [
          { "id": "projects/elitefolks", "title": "EliteFolks", "status": "in-progress" }
        ]
      }
    ],
    "total_pages": 87,
    "last_updated": "2026-05-13T10:00:00Z"
  }
}
```

---

### `GET /summary`

Get user summary (who they are, what they're working on).

**Response:** `200 OK`

```json
{
  "data": {
    "summary": "Atul Chahar — student at IIT Delhi...",
    "hot_context": "Recent: Updated EliteFolks to v2.1...",
    "last_updated": "2026-05-13T08:00:00Z"
  }
}
```

---

### `GET /activity`

Get recent wiki activity log.

**Query parameters:**

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `days` | int | 7 | Days to look back |

**Response:** `200 OK`

```json
{
  "data": [
    {
      "timestamp": "2026-05-13T10:00:00Z",
      "action": "update",
      "category": "content",
      "page_id": "projects/elitefolks",
      "description": "Status changed to final"
    }
  ],
  "meta": { "total": 23 }
}
```

---

## Categories

### `GET /categories`

List all wiki categories with page counts.

**Response:** `200 OK`

```json
{
  "data": [
    { "name": "personal", "path": "personal", "page_count": 12 },
    { "name": "research", "path": "research", "page_count": 28 }
  ]
}
```

---

### `GET /categories/:name/pages`

List pages in a specific category.

**Query parameters:** Standard pagination (`page`, `per_page`) and filtering (`type`, `status`, `tag`).

**Response:** `200 OK` — Collection of pages in the category.

---

## WebSocket (Real-time Updates)

For real-time UI updates (live collaboration, background task completion), WebSocket support is recommended at:

**Endpoint:** `ws://localhost:8080/ws`

**Connection:** Requires `X-API-Key` as first message after connect:

```json
{ "type": "auth", "key": "memex_live_..." }
```

**Server → Client events:**

| Event | Payload | When |
|-------|---------|------|
| `page:created` | `{ page_id, title, path }` | New page written |
| `page:updated` | `{ page_id, title, updated }` | Page modified |
| `page:deleted` | `{ page_id }` | Page deleted |
| `index:rebuilt` | `{ total_pages, categories }` | Index rebuild complete |
| `health:check:complete` | `{ score, issues }` | Health check finished |
| `notification` | `{ id, title, message, severity }` | New notification |

**Client → Server events:**

| Event | Payload | When |
|-------|---------|------|
| `subscribe:page` | `{ page_id }` | Watch specific page changes |
| `subscribe:index` | `{}` | Watch index changes |
| `unsubscribe:page` | `{ page_id }` | Stop watching page |
| `ping` | `{}` | Keep-alive |

**Polling fallback:** If WebSocket is unavailable, clients should poll `/daemon/notifications` every 30s and `/index` every 5 minutes.

---

## Key Design Decisions & Rationale

### 1. REST over GraphQL

REST was chosen because:
- Simpler for the Next.js frontend to proxy (standard `fetch`/`axios`)
- Better cacheability with HTTP semantics
- The API surface is well-defined and unlikely to need nested queries
- Easier rate limiting per endpoint

GraphQL would add complexity (schema management, N+1 problem handling) for limited benefit at this stage.

### 2. Path-based IDs (`projects/elitefolks`)

Page IDs use the file path without `.md` because:
- The path is already meaningful and unique
- It maps directly to filesystem layout
- No extra ID generation layer needed
- SEO-friendly if the API is ever exposed publicly

### 3. Offset Pagination (not cursor-based)

Chosen because:
- Users browsing pages expect page numbers
- Dataset is moderate (< 1000 pages typical)
- URLs like `/pages?page=3` are intuitive and shareable
- Cursor pagination would be better for infinite scroll or feeds

### 4. Separate Search Endpoints (not query param on `/pages`)

Search has its own endpoints because:
- Search is a distinct operation from browsing
- Different caching strategies apply
- Allows dedicated rate limits for search
- Cleaner to version and evolve independently

### 5. Async Background Tasks (202 Accepted)

Heavy operations (reindex, health check, contradiction scan) return `202 Accepted` immediately because:
- They can take 10–30s on large wikis
- The UI should not block
- Poll `/daemon/notifications` for completion
- WebSocket push when complete

### 6. Thin Adapter Pattern

The REST API is intentionally thin — it wraps Python module calls, not re-implementing logic. This means:
- Single source of truth in Python modules
- Less duplication and drift
- Easier to keep MCP and REST in sync
- The REST server calls Python functions directly (not over MCP stdio)

### 7. WebSocket as Optional Layer

WebSocket is provided but with polling fallback because:
- Local-first means not relying on persistent connections
- Some deployments may block WebSocket (corporate proxies)
- Notifications still work via polling `/daemon/notifications`

### 8. Quality Gate on Write

`PUT /pages/:id` passes content through `QualityGate.check()` before writing because:
- Enforces wiki standards at write time
- Returns actionable feedback before the write completes
- Prevents frontmatter drift and broken links

### 9. API Key Auth (not OAuth)

Chosen because:
- Local-only deployment = no need for complex OAuth flows
- Single user context = API key is sufficient
- Easy to rotate by regenerating the key file
- Can add token scopes later if needed

### 10. Response Envelope (`data` wrapper)

All responses wrapped in `{ data: ... }` because:
- Consistent structure across all endpoints
- Allows adding `meta` and `links` without breaking clients
- Distinguishes "no content" (`null`) from "not found" (`404`)

---

## Implementation Notes

### REST Framework

Recommended: **FastAPI** (Python) — async, OpenAPI auto-generation, Pydantic validation, WebSocket support built-in.

### Proxying from Next.js

Next.js API routes (`app/api/*`) should proxy to the FastAPI server:

```typescript
// app/api/pages/route.ts
export async function GET() {
  const res = await fetch('http://localhost:8080/api/v1/pages', {
    headers: { 'X-API-Key': process.env.MEMEX_API_KEY! }
  });
  return NextResponse.json(await res.json());
}
```

### Config

The FastAPI server reads from the same `config.yaml` as the MCP server, pointing to the same `wiki_path`.

### Directory Structure

```
memex-api/
├── main.py                 # FastAPI app entry
├── config.py               # Config loader (shared with MCP server)
├── routers/
│   ├── pages.py           # /pages CRUD
│   ├── search.py           # /search/*
│   ├── graph.py            # /graph/*
│   ├── citations.py        # /citations/*
│   ├── quality.py          # /quality/*, /lint/*
│   ├── calendar.py         # /tasks, /schedule, /calendar/*
│   ├── daemon.py           # /daemon/*
│   ├── ingest.py           # /ingest/*
│   ├── llm.py              # /llm/*
│   └── index_.py           # /index, /summary, /activity, /categories
├── middleware/
│   ├── auth.py             # X-API-Key validation
│   └── rate_limit.py       # Rate limiting (30/60/120 per min)
├── ws/
│   └── handler.py          # WebSocket event handler
└── requirements.txt
```

### Port

Default: `8080`. Configurable via `MEMEX_API_PORT` environment variable.

---

## Suggested Pagination Requirements

All list endpoints should paginate. Recommended thresholds:

| Endpoint | Default per_page | Max per_page | Pagination Type |
|----------|-----------------|--------------|-----------------|
| `GET /pages` | 20 | 100 | Offset |
| `GET /search` | 10 | 50 | Offset (not cursor — users want page numbers) |
| `GET /graph/entities` | 50 | 200 | Offset |
| `GET /categories/:name/pages` | 20 | 100 | Offset |
| `GET /activity` | 30 | 100 | Offset |
| `GET /daemon/notifications` | 20 | 50 | Offset |

Endpoints **without pagination** (small result sets):
- `GET /categories`
- `GET /graph` (stats only)
- `GET /llm/status`
- `GET /llm/models`
- `GET /quality/score`

---

## Suggested Next Steps

1. Implement the FastAPI server with shared config from MCP server
2. Create routers one-by-one, starting with `/pages` (CRUD)
3. Add middleware (auth, rate limiting) before any router
4. Add WebSocket support for real-time updates
5. Write OpenAPI spec (FastAPI auto-generates this)
6. Build Next.js API route proxies (`app/api/`)
7. Add integration tests for each endpoint group