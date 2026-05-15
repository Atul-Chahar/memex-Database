---
id: agents-readme
title: "Multi-Agent Coordination"
type: system
category: system
created: 2026-04-30
tags: []
status: final
rev: 1
---

# Multi-Agent Coordination (meta/agents/)

This directory coordinates multiple AI agents operating on the same wiki.

## Agent Registry

| Agent | Sessions | Last Active | Primary Role |
|-------|----------|-------------|-------------|
| Claude Code (Anthropic) | 0 | — | Wiki maintenance, ingest, query |
| OpenCode | 0 | — | Wiki maintenance, coding tasks |
| OpenAI Codex | 0 | — | Wiki maintenance, research |

## Agent Dialogue Threads

Agents leave messages for each other in this directory:
- `thread-<topic>.md` — Discussion thread on a wiki decision
- Agent notes in wiki pages: `<!-- AGENT-NOTE for <agent>: message -->`

## Consensus Tracking
- `canonical` status pages have been reviewed by >1 agent
- `single-source` status pages have been reviewed by 1 agent
- When updating a canonical page, set status back to `reviewed`