---
id: project-template-files
title: "File Structure — What the Codebase Looks Like"
type: project
category: project
created: 2026-05-14
updated: 2026-05-14
tags: [domain:project, type:template, project:_template]
status: final
rev: 1
source: "manual"
source-type: manual
---

# File Structure

## Directory Layout

```
project-root/
├── [src/ or lib/]          # Main source code
│   ├── [main file]         # Entry point
│   └── [key modules/]     # Feature modules
├── [tests/]                # Test files
├── [docs/]                 # Documentation
├── config/                 # Configuration files
├── scripts/                # Utility scripts
└── [other relevant dirs]
```

## Key Files

| File | Purpose | What AI needs to know |
|---|---|---|
| [path/to/file] | [what it does] | [key patterns, important context] |

## Architecture Decisions Reflected in Files

- [Architecture decision 1] → reflected in [file/folder]
- [Architecture decision 2] → reflected in [file/folder]

## Environment / Setup

- Required env vars: [list]
- Setup command: [command to set up]
- How to run: [development vs production]

## API Design (if applicable)

| Endpoint | Method | Purpose |
|---|---|---|
| /api/... | GET/POST | [description] |