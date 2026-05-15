# Memex Roadmap — Phase 5 and Beyond

**Last updated**: 2026-05-14
**Current position**: Phase 0-4 complete. Phase 5 (testing + polish) in progress. Phase 6+ planned.
**Vision**: Memex is the universal AI knowledge layer — talk to it via WhatsApp/Telegram/voice, share it with any AI agent via MCP.

---

## Where We Are

**Phase 0-4: Built** ✅
- Full MCP server (11 tools, semantic search, knowledge graph, voice capture)
- FastAPI REST API (10 route groups, 48 passing tests)
- Next.js web UI (8 pages, 0 lint errors)
- Docker packaging (multi-stage builds, health checks, production config)
- Open-source launch ready (README, CONTRIBUTING, brand voice, competitive analysis, market research)

**Phase 5: Testing + Polish** ✅ (in progress)
- TDD tests: 48/48 passing
- E2E tests: written, awaiting browser install
- Docker: polished
- Docs: brand voice, competitive analysis, market research, product brief
- Lint: 0 errors, 0 warnings

**Phase 6+: Multi-Platform + Universal AI Access** (next)

---

## Phase 6 — WhatsApp + Telegram Integration

Connect Memex to the platforms users already live on.

### P6-W1: WhatsApp Business API Setup

**Goal**: Receive messages/voice/links from WhatsApp, respond with AI.

**Architecture**:
```
WhatsApp → WhatsApp Cloud API (webhooks) → Memex API → (process) → wiki
                                                        ↘ (respond) → WhatsApp
```

**Steps**:
1. Set up WhatsApp Business API account (Meta for Developers)
2. Create webhook endpoint: `POST /api/v1/integrations/whatsapp/webhook`
3. Verify webhook with Meta (challenge response)
4. Handle inbound messages: text, voice, images, links
5. Route voice to whisper.cpp for transcription
6. Route text to AI for classification and filing
7. Send AI response back via WhatsApp Cloud API
8. Store WhatsApp number → wiki user mapping

**Key tools**:
- `whatsapp-webhook` router in FastAPI
- `process_inbound_message()` — classify + file to wiki
- `send_whatsapp_message()` — reply via WhatsApp Cloud API

**Files to create**:
- `memex-api/routers/integrations/whatsapp.py`
- `memex-api/services/whatsapp_client.py`

### P6-W2: Telegram Bot

**Goal**: Official @memex_bot for voice notes, quick capture, AI chat.

**Steps**:
1. Create bot via @BotFather, get token
2. Set up Telegram webhook or polling
3. Implement handlers:
   - `/start` — welcome message, setup instructions
   - `/add <text>` — add a note, idea, or task
   - `/voice` — forward voice note, get transcribed and filed
   - `/ask <question>` — query Memex knowledge base, get AI answer
   - `/projects` — list current projects and status
   - `/link <url>` — fetch URL, summarize, file to wiki
4. Connect to Memex MCP/knowledge graph
5. Deploy bot to a server (Railway, fly.io, or self-hosted)

**Files to create**:
- `memex-api/routers/integrations/telegram.py`
- `memex/services/telegram_bot.py`

### P6-W3: Unified Message Router

**Goal**: All inbound platforms (WhatsApp, Telegram, web voice) route to one processing engine.

```
WhatsApp ─┐
Telegram ─┼─→ InboundRouter ──→ NLPClassifier ──→ FileToWiki ──→ wiki/
web-voice ─┘                                    └─→ AIAgents ──→ response
```

**Steps**:
1. Create `InboundRouter` that normalizes all message types
2. `NLPClassifier` — what is this? (idea, task, deadline, link, note, question)
3. Each type goes to appropriate handler
4. Questions route to Memex AI assistant
5. Ideas/tasks route to wiki ingestion
6. Links route to URL fetcher → summarizer → file

---

## Phase 7 — Project Folders + Dream Mode

### P7-P1: Structured Project Folder Templates

**Goal**: Each project has a structured folder — everything AI needs to understand it.

**Template structure** (see `memex-product-brief.md` for full spec):

```
projects/<project-slug>/
├── README.md          ← One-sentence summary + full context (AI reads this first)
├── idea.md            ← Original idea, motivation, problem it solves
├── plan.md            ← Current execution plan, next 5 steps
├── progress.md        ← What's done, what's in progress, what's blocked
├── files.md           ← Codebase structure, key files, architecture
├── decisions.md       ← Key decisions made + reasoning
├── deadlines.md        ← All deadlines, milestones, time constraints
├── people.md          ← Contributors, stakeholders
└── notes/             ← Meeting notes, research
```

**Steps**:
1. Create `project_templates/` directory in wiki
2. Write each template file with guidance comments
3. Create MCP tool: `create_project_folder(name, idea, template)`
4. Create CLI: `memex project new <name> --idea "..."`
5. Create API: `POST /api/v1/projects` (creates folder from template)
6. Auto-create `README.md` from voice/idea description using LLM

### P7-P2: Dream Mode (AI Research + Plan on Commute)

**Goal**: Send Memex a voice note about a new project idea during your commute. By the time you get home, the project folder is fully researched and planned.

**Flow**:
```
Voice note → "I have an idea for anti-gravity scheduler" → Memex
  → Create project folder with initial idea.md
  → Research: web search competitors, similar tools, tech stacks
  → Draft: architecture, file structure, first 5 steps, risks
  → Fill: plan.md, files.md with AI-generated content
  → Notification: "Project ready — tap to open in Claude Code"
```

**Steps**:
1. Detect new project idea from voice → create folder
2. Background research task:
   - Use `deep-research` skill pattern
   - Web search for competitors, alternatives, tech approaches
   - Summarize findings into `research-notes.md`
3. AI planning task:
   - Read idea.md + research-notes.md
   - Generate architecture.md, plan.md, file-structure.md
4. MCP notification to connected AI agents: project ready
5. DeepLink to Claude Code: `memex://open?project=anti-gravity`

**Files to create**:
- `memex/services/dream_mode.py`
- `memex/services/background_researcher.py`
- `memex/services/project_planner.py`

### P7-P3: DeepLink to Claude Code

**Goal**: One-click open Claude Code with full project context loaded from Memex.

**Implementation**:
- Custom URL scheme: `memex://open?project=<slug>`
- Or Claude Code MCP client connects to Memex MCP server directly
- Claude Code reads `projects/<slug>/README.md` + key files
- Claude Code is immediately productive — no context-setting needed

---

## Phase 8 — AI Assistant Interface

### P8-A1: Conversational AI on Any Platform

**Goal**: Chat with Memex from WhatsApp, Telegram, or web.

**Example interactions**:
- "What's on my plate today?" → Memex queries tasks/deadlines from wiki
- "Status of EliteFolks?" → Memex reads project folder, returns summary
- "Summarize what we decided about pricing" → Memex searches decisions.md
- "I changed my mind about the tech stack" → Memex updates files.md

**Implementation**:
1. `MemexAssistant` class — conversational AI over knowledge base
2. Maintains conversation context (last N messages)
3. Uses RAG (retrieval-augmented generation) over wiki
4. Tools: search, file, update-project, get-today, etc.
5. Deployed as API endpoint callable from WhatsApp/Telegram/web

### P8-A2: Proactive Notifications

**Goal**: Memex notifies you, not just responds.

- Morning digest: "You have 3 tasks today, 1 deadline tomorrow"
- Deadline reminder: "EliteFolks MVP due in 2 days — what's left?"
- Stale page alert: "You haven't updated idea.md in 2 weeks"
- Connection: "Claude Code worked on anti-gravity yesterday — want to continue?"

---

## Phase 9 — Team + Enterprise

- Shared team knowledge bases (team wikis)
- Team MCP server — team members share context with connected AI
- Admin panel: who's connected, what data shared
- SSO, audit logs, data residency (HIPAA, GDPR)
- Per-seat pricing for teams

---

## Phase 6+ Checklist

### Must-Have Before Launch
- [ ] WhatsApp webhook + message handling
- [ ] Telegram bot (@memex_bot)
- [ ] Voice → transcription → file pipeline
- [ ] Project folder templates
- [ ] `create_project_folder` MCP tool
- [ ] Memex Assistant chat (WhatsApp/Telegram)
- [ ] Basic UI for viewing/confirming filed content

### Nice-to-Have
- [ ] Dream Mode (background research)
- [ ] DeepLink to Claude Code
- [ ] Proactive notifications
- [ ] Team wiki support

---

## What We Learned (2026-05-14)

**Core insight**: Memex is not a PKM tool. It's the **universal AI knowledge layer** that solves the context-setting problem for every AI agent interaction. The value is not in the wiki itself — it's in the **project folders** that give AI agents instant context.

**The killer feature**: A developer can say "work on Project X" to Claude Code and it already knows everything about that project because Memex shared it via MCP.

**The key differentiator**: No other product has this specific combination:
- Multi-platform input (WhatsApp, Telegram, voice) — nobody does this
- Structured project folders with AI context — unique to Memex
- MCP-first — only AI-native PKM with first-class MCP
- Local-first + privacy — only truly private option

**Target user**: Developers and technical founders who use AI coding agents daily and feel the context-resetting pain most acutely.

---

## Verification Commands

```bash
# Phase 4 verification (already done)
PYTHONPATH=".:mcp-server" python -m pytest memex-api/tests/ -v  # 48/48 pass
cd web-ui && npm run lint  # 0 errors, 0 warnings
docker compose build  # both images build
docker compose up -d && curl http://localhost:8080/health  # health check

# Phase 5 completion
npx playwright install chromium  # E2E browser
cd web-ui && npm test  # E2E tests

# Phase 6+ will add:
# docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
# curl -X POST https://your-domain.com/api/v1/integrations/whatsapp/webhook
```