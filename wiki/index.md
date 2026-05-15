---
id: index
title: "Memex — Universal AI Knowledge Layer"
type: system
category: system
created: 2026-04-30
updated: 2026-05-14
tags: []
status: final
rev: 2
source: "manual"
source-type: manual
---

# Memex — The Universal AI Knowledge Layer

**Talk to your second brain. Share it with every AI agent.**

Memex is a privacy-first, central knowledge database that you can talk to via WhatsApp, Telegram, or voice — and any AI agent (Claude, GPT, Grok, OpenClaw, Claude Code, Hermes) can query it via MCP to understand everything about you without you re-explaining context in every new chat.

---

## The Core Problem Memex Solves

Every AI chat starts from scratch. You explain your project, your context, your files, your decisions — over and over. Memex solves this by being **the persistent memory layer that AI agents query before working with you**.

> *You tell Claude Code "work on the project I had in mind" — and it already knows everything about that project because Memex shared it via MCP.*

---

## What You Can Tell Memex (Any Platform)

- 📝 **Voice notes** — "I had an idea for a new feature, here it is..."
- ✅ **Todo lists** — "Today's priorities: finish API docs, review PR #42, plan EliteFolks launch"
- 💡 **Project ideas** — "New project: anti-gravity scheduling tool using MCP"
- 📅 **Deadlines** — "CS401 assignment due Friday, I need to write about database normalization"
- 🔗 **Links** — Paste URLs, articles, YouTube videos — Memex summarizes and files them
- 📸 **Screenshots** — Send a screenshot, Memex extracts and stores the content
- 💬 **Messages** — Forward WhatsApp/Telegram messages to Memex for permanent storage

---

## How Memex Shares Knowledge with AI Agents

**Via MCP (Model Context Protocol)** — the standard for AI tool interoperability:

```
You (any platform) → Memex (brain) → Claude Code
                                    → OpenClaw
                                    → GPT
                                    → Grok
                                    → Hermes
                                    → Any AI agent
```

Every AI agent that connects via MCP gets instant context about you, your projects, your preferences, and your current work — without you typing a word of explanation.

---

## Quick Navigate

- 📝 [[personal/index|Personal]] — Journal, goals, health, psychology, learning log
- 🔬 [[research/index|Research]] — Papers, active threads, literature map
- 📚 [[books/index|Books]] — Shelf, currently reading, reading list
- 🏢 [[business/elitefolks/index|EliteFolks]] — Startup hub (meetings, product, customers)
- 🎓 [[learning/college/index|College]] — Assignments, deadlines, course notes
- 💡 [[projects/idea-inbox|Idea Inbox]] — Feature requests, project ideas, brain dumps
- 🛠 [[projects/index|Projects]] — OSS contributions, hackathons, active builds
- 🔍 [[competitive-analysis/index|Competitive]] — Competitor profiles, feature matrices
- 💰 [[due-diligence/index|Due Diligence]] — Evaluation frameworks, target analysis
- ✈️ [[travel/index|Travel]] — Trip planning, itineraries, bookings
- 🎨 [[hobbies/index|Hobbies]] — Photography, chess, cooking, deep-dives
- 👥 [[people/index|People]] — Contacts, mentors, colleagues

---

## Project Folders (The Core Architecture)

Every project in Memex has a structured folder — everything an AI needs to understand and work on it:

```
projects/<project-name>/
├── README.md          ← One sentence + full context (AI reads this first)
├── idea.md            ← Original idea, motivation, problem solved
├── plan.md            ← Current plans, next steps, execution strategy
├── progress.md        ← What's been done, what's blocked
├── files/             ← File structure, key code locations, architecture
├── deadlines.md       ← Deadlines, milestones, time constraints
├── decisions.md       ← Key decisions made + why (so AI understands choices)
├── people.md          ← Who works on it, roles, contact
└── notes/             ← Meeting notes, research, misc
```

When you say "work on Project X" to any AI agent, it reads the project folder via MCP and immediately has everything it needs.

---

## Vision in Practice

**Morning commute (30 min)**
1. Walking to bus, you open WhatsApp and send Memex: "New idea: anti-gravity task scheduler using AI to prioritize by context. Check existing tools and plan architecture by the time I reach home."
2. Memex researches, analyzes competitors, drafts a project folder with idea/plan/architecture.

**At home**
3. You ask Claude Code: "Start the anti-gravity project we talked about."
4. Claude Code connects to Memex via MCP, reads the full project folder, already knows the architecture, has a plan, understands the context.
5. Claude Code starts coding immediately. Zero setup. Zero explanation.

**Any AI agent, any time**
6. Any AI tool (Claude, GPT, OpenClaw, etc.) that has MCP access can query Memex to understand who you are, what you're working on, and what you need — without you re-explaining anything.

---

## Phase 5+ Roadmap

See [[docs/ROADMAP.md]] for full roadmap. Key additions beyond current build:

- **WhatsApp integration** — Connect WhatsApp Business API, receive messages/voice/links, respond with AI
- **Telegram bot** — Forward messages, voice notes, links to Memex via Telegram bot
- **AI Assistant interface** — Chat with Memex directly from any platform
- **Project folder templates** — Auto-create structured project folders from a single voice description
- **DeepLink to Claude Code** — One click opens Claude Code with full project context loaded

---

*This wiki is maintained by LLMs. See [[CLAUDE.md]] for conventions.*