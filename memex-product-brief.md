# Memex — Product Brief: The Universal AI Knowledge Layer

**Version 1.0 | May 2026 | Status: Active Development**

---

## The Vision

Memex is a **privacy-first, universal knowledge database** that lives on your phone — accessible via WhatsApp, Telegram, or voice. You talk to it constantly, about everything: ideas, tasks, deadlines, links, screenshots. It files everything into your personal knowledge graph. Then any AI agent you use — Claude, GPT, Grok, Claude Code, OpenClaw, Hermes — can query Memex via MCP to understand who you are, what you're working on, and what you need, **without you re-explaining context in every chat**.

> *Your second brain that talks to every AI.*
> *The knowledge layer the agentic era was waiting for.*

---

## The Problem

### Current State: Every AI Chat Starts From Zero

You open a new chat with Claude Code. You have to explain:
- What project you're working on
- The current state of the codebase
- Your recent decisions and why
- deadlines and priorities
- who else is involved
- your preferences and patterns

Every. Single. Chat.

This is broken. The AI should already know.

### What People Actually Want

You want to say one sentence to Memex on your morning commute:
> *"Work on the anti-gravity project today. We need to finish the MCP server by Friday and start the React UI."*

And when you open Claude Code 40 minutes later, it already knows everything about anti-gravity — the architecture, the current state, the Friday deadline, the MCP server plan. It starts working immediately.

---

## The Solution: Memex Architecture

```
┌─────────────────────────────────────────────────────┐
│                    USER INPUT                        │
│                                                      │
│  WhatsApp  Telegram  Voice  Links  Screenshots       │
│       ↘       ↙       ↗     ↘       ↙               │
│        ↘     ↙         ↗   ↘       ↙                 │
│         ↘   ↙           ↗ ↘       ↙                  │
│  ┌─────────────────────────────────────────────┐   │
│  │  INPUT LAYER (Phase 6+)                       │   │
│  │  WhatsApp Bot  ·  Telegram Bot  ·  Voice API │   │
│  └──────────────────┬──────────────────────────┘   │
│                     ▼                               │
│  ┌─────────────────────────────────────────────┐   │
│  │  MEMEX CORE                                   │   │
│  │                                              │   │
│  │  ┌──────────┐  ┌────────────┐  ┌──────────┐  │   │
│  │  │ Voice +  │  │ Knowledge  │  │  MCP     │  │   │
│  │  │ AI       │→ │ Graph      │→ │ Server   │  │   │
│  │  │ Summarize │  │            │  │          │  │   │
│  │  └──────────┘  └────────────┘  └────┬─────┘  │   │
│  │                                      │        │   │
│  │  ┌───────────────────────────────────┴──────┐ │   │
│  │  │  YOUR WIKI  (plain Markdown · git-tracked)│ │   │
│  │  │  wiki/ · personal/ · projects/ · business/│ │   │
│  │  └──────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────┘   │
│                     ▼                                  │
│  ┌─────────────────────────────────────────────────┐  │
│  │           AI AGENTS (via MCP)                   │  │
│  │  Claude Code  ·  OpenClaw  ·  GPT  ·  Grok        │  │
│  │  Hermes  ·  Any MCP-compatible agent             │  │
│  └─────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## Core Product Features

### 1. Multi-Platform Input (Phase 6+)

**WhatsApp Integration**
- Connect WhatsApp Business API to Memex
- Forward any message to Memex — text, voice, images, links
- Memex responds with AI-summarized confirmation and filing
- Full conversational AI via WhatsApp

**Telegram Bot**
- Official Memex Telegram bot (@memex_bot)
- `/add` — add a note, idea, or task
- `/voice` — send voice note, get transcribed and filed
- `/ask` — ask Memex a question, get AI answer
- `/projects` — see current projects and their status
- `/link <url>` — send a URL, Memex fetches, summarizes, files

**Voice Capture (existing)**
- whisper.cpp local transcription — no cloud, 100% private
- Works already in current build
- Needs WhatsApp/Telegram integration layer to be accessible remotely

### 2. Project Folders (Core Differentiator)

Every project has a structured folder — the key innovation:

```
projects/<project-slug>/
├── README.md          ← One-sentence summary + full context (AI reads first)
├── idea.md            ← Original idea, motivation, problem it solves
├── plan.md            ← Current execution plan, next 5 steps
├── progress.md        ← What's done, what's in progress, what's blocked
├── files.md           ← Codebase structure, key files, architecture
├── decisions.md       ← Key decisions made + reasoning (AI understands choices)
├── deadlines.md       ← All deadlines, milestones, time constraints
├── people.md          ← Contributors, stakeholders, their roles
└── notes/             ← Meeting notes, research, misc context
```

**How it works**: When you say "work on Project X", the AI reads `README.md` + `idea.md` + `plan.md` + `decisions.md` via MCP. It immediately has everything it needs.

### 3. AI Assistant Interface

- Chat with Memex from any platform (WhatsApp, Telegram, or web)
- Ask questions about your knowledge base
- "What's on my plate today?"
- "What's the status of EliteFolks?"
- "Summarize what we decided about the pricing model"
- Memex answers from your personal knowledge graph

### 4. MCP-First Architecture (Already Built)

The MCP server exposes your knowledge as tools:
- `get_summary()` — AI agent context summary
- `get_project(<name>)` — full project folder
- `search_knowledge(<query>)` — semantic search
- `get_today()` — today's tasks and deadlines
- `get_entity(<name>)` — person/project/concept details

Any MCP-compatible agent connects and gets instant context. No manual context-setting.

### 5. "Dream Mode" (Future Feature)

> *Tell Memex your idea during commute. It researches and plans. You get home, Claude Code starts working.*

- You send a voice note describing a new project idea
- Memex creates the project folder with initial structure
- Background research: competitor analysis, similar tools, tech stack options
- By the time you get home, project folder is populated with:
  - Architecture draft
  - Tech stack recommendation
  - File structure
  - First 5 implementation steps
  - Risks and open questions
- Connect Claude Code via MCP → it reads the folder → starts coding

---

## Target Users

| User | What They Get |
|---|---|
| **Developer working on multiple projects** | "Work on Project X" — AI already knows the context, files, decisions |
| **Startup founder** | Memex as second brain for ideas, tasks, investor notes, team context |
| **Student** | "Reminder: CS401 midterm Friday" — AI knows all courses, deadlines, study priorities |
| **Researcher** | Papers, notes, citations, project context — all shareable to any AI tool |
| **Product manager** | Market research, competitive analysis, meeting notes, product decisions — always accessible |

**Primary**: Developers and technical founders who use AI coding agents daily. They feel the context-resetting pain most acutely.

---

## Competitive Positioning

| | Memex | Notion | Obsidian + plugins | Custom AI assistants |
|---|---|---|---|---|
| **Multi-platform input** | WhatsApp, Telegram, voice | None | None | None |
| **AI that lives in your knowledge base** | ✅ Native | ❌ Cloud AI | ❌ Plugin stack | ❌ Not built for this |
| **MCP-first architecture** | ✅ First-class | ❌ None | ❌ None | ❌ None |
| **Project folders with AI context** | ✅ Structured | ❌ Pages | ❌ Notes/files | ❌ None |
| **Voice capture** | ✅ Local (whisper.cpp) | ❌ None | ❌ Plugins | ❌ None |
| **Universal AI sharing** | ✅ MCP standard | ❌ Proprietary | ❌ Plugins | ❌ None |
| **Local-first** | ✅ Your machine | ❌ Cloud only | ✅ Local | ❌ Cloud |

**Key differentiator**: No other tool has this specific combination of multi-platform voice input + structured project folders + MCP-native + local AI. It's an unclaimed position.

---

## Technical Architecture

### Already Built (Phase 0-4)

```
memex/
├── wiki/                    # Markdown wiki (your knowledge base)
├── mcp-server/              # MCP server (11 tools, semantic search, knowledge graph)
├── memex-api/               # FastAPI REST API (10 route groups)
├── web-ui/                  # Next.js dashboard
└── docker-compose.yml       # Full stack deployment
```

### To Build (Phase 5-7)

**Phase 6: Multi-Platform Input**
- WhatsApp Business API integration (cloud-hosted Memex instance)
- Telegram bot (botfather, webhook setup)
- Voice routing from WhatsApp/Telegram to whisper.cpp → Memex core
- AI response via WhatsApp/Telegram

**Phase 7: Project Folders + Dream Mode**
- Structured project folder templates (auto-created from voice description)
- AI-powered project setup: research, plan, architecture draft
- DeepLink to Claude Code: open Claude Code with project context loaded

### Data Privacy

- **All voice and text processing**: On-device via whisper.cpp (local)
- **AI inference**: Local via Ollama by default, cloud option with explicit consent
- **Data storage**: Plain markdown on user's machine (or self-hosted)
- **MCP connections**: User controls which agents get access
- **No data sold, no training on user data**

---

## Revenue Model

| Tier | Price | Features |
|---|---|---|
| **Open Source** | $0 | Self-hosted, local AI, MCP, community support |
| **Cloud** | $10/mo | WhatsApp + Telegram access, hosted AI, cloud sync |
| **Pro** | $18/mo | Cloud + larger models + voice + priority + Dream Mode |
| **Team** | $35/user/mo | Shared team knowledge base + admin panel |
| **Enterprise** | Custom | SSO, audit logs, data residency, dedicated support |

---

## Success Metrics

- Developers report 50%+ reduction in context-setting time per session
- Active daily voice input (every user sending voice notes daily)
- AI agents connecting via MCP (number of connected agents per user)
- Project folders created per user (adoption of structured context)
- Time from "idea" to "working code" via Dream Mode

---

*This brief is the source of truth for Memex product direction. All planning, development, and positioning flows from this document.*