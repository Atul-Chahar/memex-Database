# Memex

**Your AI already forgot who you are. Memex fixes that.**

Every time you open Claude Code, Cursor, or ChatGPT, it reads your entire codebase from scratch. 20,000+ tokens wasted. Every. Single. Session. I call it the **Context Tax** — and I calculated it: **7 million tokens per month**, gone to re-learning context you already explained yesterday.

Memex is the fix. It's an AI Knowledge OS that compiles everything about you — your projects, decisions, tasks, notes, voice memos — into a persistent, structured wiki that any AI agent can query instantly via [MCP](https://modelcontextprotocol.io/).

**The result: 84% fewer tokens per session. 87% faster context loading. Your AI already knows who you are before you type a word.**

```
Before Memex:  "Continue working on EliteFolks battle feature"
               → Claude reads 15 files → 12,800 tokens → 3 minutes wasted

After Memex:   "Continue working on EliteFolks battle feature"  
               → Claude calls get_summary() → 1,600 tokens → instant
```

Inspired by [Andrej Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). Most forks built 3-5 tools. I built the whole operating system.

---

## How It Works

Three layers. Capture → Compile → Connect.

```
┌──────────────────────────────────────────────────────────────┐
│                      Your Machine                             │
│                                                               │
│  ╔══════════════════╗                                         │
│  ║  1. CAPTURE      ║  Voice memos (whisper.cpp)              │
│  ║  Input Layer     ║  Text notes · Web clips · Calendar      │
│  ╚════════╤═════════╝                                         │
│           │                                                   │
│           ▼                                                   │
│  ╔══════════════════╗  ┌────────────┐  ┌──────────────────┐   │
│  ║  2. COMPILE      ║  │ Semantic   │  │ Knowledge Graph  │   │
│  ║  Knowledge Engine║──│ Search     │──│ PageRank, BM25   │   │
│  ║  (Wiki + LLM)   ║  │ (LanceDB)  │  │ + Vector Hybrid  │   │
│  ╚════════╤═════════╝  └────────────┘  └──────────────────┘   │
│           │                                                   │
│           ▼                                                   │
│  ╔══════════════════╗  ┌────────────┐  ┌──────────────────┐   │
│  ║  3. CONNECT      ║  │ REST API   │  │ Web UI           │   │
│  ║  Agent Layer     ║──│ (FastAPI)  │──│ (Next.js)        │   │
│  ║  57 MCP Tools    ║  │ 10 routes  │  │ 8 pages          │   │
│  ╚══════════════════╝  └────────────┘  └──────────────────┘   │
│                                                               │
│  Everything runs locally. Nothing leaves your machine.         │
└──────────────────────────────────────────────────────────────┘
```

## What's Built

| Component | Details |
|---|---|
| **MCP Server** | 57+ tools across 14 groups — read, write, search, lint, graph, calendar, voice, citations, projects, quality gates |
| **REST API** | FastAPI, 10 route groups, auth + rate limiting + WebSocket, 48 tests passing |
| **Web Dashboard** | Next.js 16 + React 19, 8 pages — search, graph viz, activity feed, settings |
| **Semantic Search** | Hybrid BM25 + vector embeddings — finds meaning, not just keywords |
| **Knowledge Graph** | Entity extraction, PageRank, cluster detection, dead-end analysis |
| **Voice Capture** | whisper.cpp (local) + OpenAI fallback — voice-to-wiki in <5 seconds |
| **LLM Router** | Hot-swap between Ollama (local) / Claude / LM Studio — zero code changes |
| **CLI** | 8 subcommands: `status`, `lint`, `search`, `ingest`, `graph`, `tasks`, `slides`, `index` |
| **Docker** | One-command deploy: `docker compose up` |
| **Wiki Engine** | 22 templates, 15 content directories, Karpathy 3-layer architecture |

## Quick Start

```bash
# Clone
git clone https://github.com/Atul-Chahar/memex.git
cd memex

# Start the API server
cd memex-api && pip install -r requirements.txt && python main.py

# Start the web UI (separate terminal)
cd web-ui && npm install && npm run dev

# Or just use Docker
docker compose up
```

Then open `http://localhost:3000` — your Memex dashboard.

For MCP integration with Claude Code/Desktop, voice capture setup, and full docs → see [docs/](docs/).

## The Token Economics

This is the core insight: **compile once, query forever.**

```
Without Memex (RAG — re-read everything every session):
  Session 1: Read 15 files → 12,800 tokens
  Session 2: Read 15 files → 12,800 tokens
  Session 3: Read 15 files → 12,800 tokens
  Monthly:   ~7,000,000 tokens wasted on context

With Memex (LLM Wiki — compiled knowledge):
  Build wiki: 20,000 tokens (one-time)
  Session 1: get_summary() → 1,600 tokens
  Session 2: get_summary() → 1,600 tokens
  Session 3: get_summary() → 1,600 tokens
  Monthly:   ~1,100,000 tokens — 84% reduction
```

| Metric | Without Memex | With Memex |
|---|---|---|
| Tokens per session | ~12,800 | ~1,600 |
| Monthly token usage | ~7M | ~1.1M |
| Context load time | 3-5 min | <10 sec |
| Monthly cost (API) | ~$21 | ~$3.42 |

## Tech Stack

| Layer | Choice |
|---|---|
| API | FastAPI · Python 3.12 · uvicorn |
| Web UI | Next.js 16 · React 19 · Tailwind CSS 4 |
| Vector DB | LanceDB (embedded, local) |
| Keyword Search | SQLite (BM25) |
| LLM | Ollama (local) · Claude (cloud) · LM Studio |
| Transcription | whisper.cpp (privacy-first, on-device) |
| MCP | FastMCP 3.0 (14 tool groups, 57+ tools) |
| Packaging | Docker + docker-compose |

## Why I Built This

I'm a CS undergrad who juggles a startup ([EliteFolks](https://github.com/Atul-Chahar)), college assignments, open-source contributions, and hackathon projects — all at once. Every one of these lives in a different AI conversation that forgets everything the moment I close it.

Karpathy posted his [LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) and I saw the fix: let the AI maintain a persistent knowledge base about you. But every fork I found built 3-5 basic tools and called it done.

I wanted the full thing. The OS. The API. The graph. The voice. The MCP server that makes it actually useful. I wanted to open Claude Code and have it already know what I'm working on, what decisions I made last week, and what's due tomorrow.

So I built it. 57 MCP tools, 10 API route groups, 48 passing tests, a knowledge graph with PageRank, voice capture via whisper.cpp, and a hot-swappable LLM router — all running on my machine, never touching anyone else's servers.

**Memex is not a note-taking app. It's the missing infrastructure between you and your AI tools.**

## License

MIT. Use it, fork it, build on it.

---

*Named after Vannevar Bush's Memex (1945) — the original vision of a device that stores everything you've ever read, with associative trails between documents. Eighty years later, LLMs handle the bookkeeping Bush couldn't automate.*