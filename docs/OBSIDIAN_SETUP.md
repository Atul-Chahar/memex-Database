# Obsidian Setup Guide

How to configure Obsidian as the primary UI for Memex, following Karpathy's tips
and tricks for the LLM Wiki pattern.

## Initial Setup

### 1. Open the wiki/ directory as an Obsidian vault

```
File → Open Vault → Navigate to /path/to/memex/wiki/
```

### 2. Install Essential Plugins

In Settings → Community Plugins → Browse:

| Plugin | Why | Configure | Phase |
|--------|-----|-----------|-------|
| **Obsidian Git** | Auto-commit every 15 min — free version control | Enable, set interval to 15 min | 0 |
| **Templater** | Auto-fill frontmatter from templates | Set template folder to `wiki/templates/` | 0 |
| **Dataview** | Dynamic tables and lists from YAML frontmatter | No extra config needed | 1 |
| **Marp Slides** | Generate presentations directly from wiki content | Set marp config | 1 |
| **Local REST API** | HTTP API on port 27124 — backend integration | Enable, note port | 2 |
| **Excalidraw** | Freehand canvas for visual notes | No extra config needed | 2 |

### 3. Obsidian Web Clipper (Browser Extension)

1. Install [Obsidian Web Clipper](https://obsidian.md/clipper) browser extension
2. Configure to save to `wiki/_raw-sources/web-clippings/`
3. Set default template to convert to markdown

Workflow: Clip interesting article → appears in _raw-sources/ → LLM processes it
on next ingest session.

### 4. Download Images Locally

In Obsidian Settings:
1. **Files and links** → Set "Attachment folder path" to `_raw-sources/assets/`
2. **Hotkeys** → Search for "Download" → "Download attachments for current file"
3. Bind to hotkey (e.g., `Ctrl+Shift+D`)

Workflow:
1. Clip article with Web Clipper
2. Open clipped file in Obsidian
3. Press `Ctrl+Shift+D` → all images downloaded to `_raw-sources/assets/`
4. LLM can now reference local images instead of fragile URLs

**Important note on LLM image reading**: LLMs can't natively read markdown with
inline images in one pass. The workaround:
1. LLM reads the text content first
2. LLM separately reads referenced images for visual context
3. Slightly clunky but works well enough for wiki maintenance

### 5. Graph View

Obsidian's built-in graph view is the primary way to see your wiki's shape:
- Open Graph View (sidebar or `Ctrl+G`)
- See which pages are hubs (many connections)
- Find orphan pages (no connections) — these need cross-references
- Color-code by category using groups
- Filter by tag or folder

The graph view makes linting visual: orphans are immediately visible as
disconnected dots. Hubs show topic clusters.

### 6. Frontmatter Configuration

Enable frontmatter display: Settings → Editor → Show frontmatter (enabled by default).

The LLM will populate YAML frontmatter on every page. Dataview reads this
frontmatter to generate dynamic views.

### 7. Obsidian Git Configuration

```
Plugin: Obsidian Git
Settings:
  - Auto commit interval: 15 minutes
  - Auto pull interval: 0 (manual only)
  - Commit message: "vault backup: {{date}}"
  - Push on commit: off (push manually or via script)
```

This gives you:
- Full version history of every wiki change
- Ability to roll back LLM changes if needed
- Portable backup — push to GitHub/GitLab

### 8. Optional: Custom Snippets

For color-coding wiki categories in the file explorer and graph view:

Settings → Appearance → CSS Snippets:

```css
/* Business / EliteFolks */
.nav-folder-title[data-path="wiki/business"] {
  color: #3b82f6;
}

/* Research */
.nav-folder-title[data-path="wiki/research"] {
  color: #8b5cf6;
}

/* Personal */
.nav-folder-title[data-path="wiki/personal"] {
  color: #10b981;
}
```

### 9. Using the AI + Obsidian Side-by-Side

This is Karpathy's recommended workflow:

```
┌─────────────────────┐  ┌─────────────────────┐
│  Claude Code        │  │  Obsidian           │
│                     │  │                     │
│  [/memex-ingest]    │  │  Graph View         │
│  "Process this      │  │  watching wiki      │
│   source..."        │  │  update in real-time │
│                     │  │                     │
│  LLM writes to      │──►  Pages appear       │
│  wiki files         │  │  Links form         │
│                     │  │  Graph updates       │
└─────────────────────┘  └─────────────────────┘
```

Obsidian is the IDE. The LLM is the programmer. The wiki is the codebase.

## Dataview Examples

Once Dataview is installed, add these queries to any page:

### Show all papers, sorted by score
```dataview
TABLE score, one-liner, authors
FROM #type/paper
SORT score DESC
```

### Show this week's meetings
```dataview
TABLE date, attendees, decisions
FROM #type/meeting
WHERE date >= date(today) - dur(7 days)
SORT date DESC
```

### Show active projects
```dataview
TABLE status, updated
FROM #type/project AND !#status/archived
SORT updated DESC
```

### Find orphan pages (for lint)
The Graph View handles this better than Dataview — look for disconnected dots.

### Show all action items from meetings
```dataview
TABLE WITHOUT ID
  file.link AS "Meeting",
  action-items AS "Action Items"
FROM #type/meeting
WHERE action-items
```

### Daily tasks across all files
```dataview
TASK
FROM ""
WHERE !completed
SORT created DESC
```

## Marp Slides Setup

Marp converts markdown to slide decks. When the LLM produces slide deck output:

1. Create a file with `.marp.md` extension
2. Add Marp frontmatter at the top
3. Use `---` for slide separators
4. View with Marp plugin or export to PDF/HTML

Sample Marp output from a query:

```markdown
---
marp: true
theme: default
---

# EliteFolks Competitive Analysis
Generated from Memex wiki
2026-04-30

---

## Market Overview
- 3 main competitors
- Our differentiator: X

---

## Feature Comparison

| Feature | Us | Competitor A | Competitor B |
|---------|----|-------------|-------------|
| Battle system | ✅ | ❌ | ⚠️ |
| ...

---

## Strategic Recommendations
1. 
2. 
3. 
```

## File Structure Tips

- Keep Obsidian vault root at `wiki/` level
- `_raw-sources/` starts with underscore → hidden by convention
- `templates/` folder is also hidden from graph view
- Exclude `_raw-sources/` and `templates/` from graph view for cleaner visualization
- Use folders for structure, tags for cross-cutting categorization