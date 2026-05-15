"""MCP tools for project folder management — the core AI context structure."""

import re
from datetime import datetime, timezone
from pathlib import Path

from ..wiki import Wiki


TEMPLATE_FILES = {
    "README.md": """---
id: {slug}
title: "{name}"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# {name}

{one_sentence}

**Status**: Active
**Last updated**: {created}

## What This Project Is

[Describe what this project is and who it's for]

## Current Focus

[What are you working on RIGHT NOW? This is what AI should focus on.]

## Key People

- [Your name] — Owner

---

*Update this README whenever the project changes direction or status.*
""",
    "idea.md": """---
id: {slug}-idea
title: "{name} — Idea"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# The Idea

## What Problem Does This Solve?

[Describe the specific problem. Be concrete — who has this problem?]

## The Core Insight

[What is the key insight that makes this project possible?]

## Original Idea

{original_idea}

## What It Is NOT

[Boundaries — what this project deliberately does not try to solve.]

## Success Metrics

- [Metric 1] — [what counts as success]
- [Metric 2] — [what counts as success]
""",
    "plan.md": """---
id: {slug}-plan
title: "{name} — Plan"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# Current Plan

## Next 5 Steps (Priority Order)

1. **[Next action]** — [what to do] → [expected outcome]
2. **[Action 2]** — [what to do] → [expected outcome]
3. **[Action 3]** — [what to do] → [expected outcome]
4. **[Action 4]** — [what to do] → [expected outcome]
5. **[Action 5]** — [what to do] → [expected outcome]

## Blockers

- [ ] [Blocker 1] — [why it's blocked]

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| Frontend | [e.g. Next.js] | [reason] |
| Backend | [e.g. FastAPI] | [reason] |
| Database | [e.g. SQLite] | [reason] |
| LLM | [e.g. Ollama local] | [reason] |

## Done (Completed)

- [x] [What was completed]
""",
    "progress.md": """---
id: {slug}-progress
title: "{name} — Progress"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# Progress Log

## This Week

- [What you worked on]

## What's Working

- [Feature that works well]

## What's Not Working

- [Feature with problems] → [planned fix]

## Notes for Next Session

- [Reminder for when you come back]
""",
    "files.md": """---
id: {slug}-files
title: "{name} — File Structure"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# File Structure

## Directory Layout

```
project-root/
├── src/                  # Main source code
├── tests/                # Test files
├── docs/                 # Documentation
└── config/               # Configuration
```

## Key Files

| File | Purpose |
|---|---|

## Environment Setup

- Required env vars: [list]
- Setup command: [command]
""",
    "decisions.md": """---
id: {slug}-decisions
title: "{name} — Decisions"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# Key Decisions

> This file prevents AI from re-litigating decisions you've already settled.

## Decision 1: [Title]

**Date**: {created}
**Decision**: [What you chose]
**Alternatives considered**: [Option A], [Option B]
**Why you chose this**: [The specific reasoning]
""",
    "deadlines.md": """---
id: {slug}-deadlines
title: "{name} — Deadlines"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# Deadlines

## Upcoming

| Deadline | Date | Priority | Status |
|---|---|---|---|

## Done

| Deadline | Date | Completed |
|---|---|---|
""",
    "people.md": """---
id: {slug}-people
title: "{name} — People"
type: project
category: project
created: {created}
updated: {created}
tags: [project:{slug}]
status: active
rev: 1
---

# People

## Core Team

| Name | Role | Contact | Notes |
|---|---|---|---|
| [Your name] | Owner / Developer | | |

## AI Agent Access

When connecting via MCP, these AI agents have access:
- [Claude Code — full context]
""",
}


def register_project_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def create_project_folder(name: str, idea: str = "") -> str:
        """Create a structured project folder in the wiki.

        Every project in Memex has a structured folder — this is what AI agents
        read when they connect via MCP to understand a project. The folder contains
        README (the AI entry point), idea, plan, progress, files, decisions,
        deadlines, and people.

        After creation, update the individual files with your specifics.

        Args:
            name: Project name (used for folder name and titles)
            idea: Initial idea description (optional — filled into idea.md)

        Returns:
            Path to created project folder and summary of what was created
        """
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        project_dir = Path(wiki_path) / "projects" / slug
        notes_dir = project_dir / "notes"

        if project_dir.exists():
            return f"Project folder already exists at: {project_dir}"

        project_dir.mkdir(parents=True, exist_ok=True)
        notes_dir.mkdir(exist_ok=True)

        created = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        one_sentence = idea[:200] if idea else "[One sentence describing this project]"

        for filename, template in TEMPLATE_FILES.items():
            content = template.format(
                slug=slug,
                name=name,
                one_sentence=one_sentence,
                original_idea=idea or "[Your original idea, captured from voice or text]",
                created=created,
            )
            (project_dir / filename).write_text(content, encoding="utf-8")

        log_path = Path(wiki_path) / "meta" / "log.md"
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(
                f"[{timestamp}] new | projects | [[projects/{slug}]]: "
                f"Project folder created from template\n"
            )

        files_created = list(project_dir.glob("*"))
        file_list = "\n".join(f"  - {f.name}" for f in files_created)

        return (
            f"Project folder created at: {project_dir}\n\n"
            f"Files created:\n{file_list}\n\n"
            f"Next step: Update README.md with a one-sentence summary, then\n"
            f"fill in idea.md, plan.md, and deadlines.md.\n\n"
            f"AI agents connecting via MCP will read README.md first."
        )

    @mcp.tool()
    def get_project_summary(slug: str) -> str:
        """Get a quick summary of a project for AI context.

        Reads the README.md of a project folder to give AI agents instant context.

        Args:
            slug: Project slug (folder name in wiki/projects/)

        Returns:
            Project summary extracted from README.md
        """
        readme_path = Path(wiki_path) / "projects" / slug / "README.md"
        if not readme_path.exists():
            return f"Project '{slug}' not found. Check wiki/projects/ for available projects."

        content = readme_path.read_text(encoding="utf-8")
        lines = content.split("\n")
        title = next((l.lstrip("# ").strip() for l in lines if l.startswith("# ")), slug)

        status = ""
        for line in lines:
            if "**Status**" in line:
                status = line.split("**Status**")[-1].strip()
            elif "**Last updated**" in line:
                status += " | " + line.split("**Last updated**")[-1].strip()

        return f"Project: {title}\nStatus: {status or 'Unknown'}\nPath: {readme_path}"

    @mcp.tool()
    def list_projects() -> str:
        """List all active projects in the wiki.

        Returns a list of all project folders under wiki/projects/ with their
        last-updated timestamps and a brief summary.
        """
        projects_dir = Path(wiki_path) / "projects"
        if not projects_dir.exists():
            return "No projects directory found."

        projects = []
        for item in sorted(projects_dir.iterdir()):
            if item.is_dir() and not item.name.startswith("_"):
                readme = item / "README.md"
                if readme.exists():
                    content = readme.read_text(encoding="utf-8")
                    title = "Unknown"
                    for line in content.split("\n"):
                        if line.startswith("# ") and not line.startswith("# "):
                            title = line.lstrip("# ").strip()
                            break
                    stat = readme.stat().st_mtime
                    projects.append((item.name, title, stat))

        if not projects:
            return "No projects found. Create one with create_project_folder."

        lines = ["Active Projects:"]
        for slug, title, _ in sorted(projects, key=lambda x: x[2], reverse=True):
            lines.append(f"  - {title} (/{slug})")
        return "\n".join(lines)

    @mcp.tool()
    def get_project_readme(slug: str) -> str:
        """Get the full README.md of a project for AI agent context.

        This is the primary context file AI agents read when working on a project.
        Keep it current — it's the AI's entry point.

        Args:
            slug: Project slug

        Returns:
            Full README.md content
        """
        readme_path = Path(wiki_path) / "projects" / slug / "README.md"
        if not readme_path.exists():
            return f"Project '{slug}' not found."
        return readme_path.read_text(encoding="utf-8")