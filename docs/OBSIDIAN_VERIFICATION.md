# Obsidian Setup Verification & Troubleshooting

## Current Status

Based on your setup, you have successfully:
- ✅ Installed Obsidian on Arch Linux
- ✅ Added the wiki vault to Obsidian
- ✅ Installed most required plugins

## Installed Plugins

Your `community-plugins.json` shows these plugins are installed:
- ✅ table-editor-obsidian (Advanced Tables alternative)
- ✅ obsidian-clipper (Web Clipper)
- ✅ calendar (Calendar)
- ✅ githobs (Git integration - note: this might be a typo for obsidian-git)
- ✅ dataview (Dataview)
- ✅ templater-obsidian (Templater)
- ✅ marp-slides (Slide creation)
- ✅ obsidian-local-rest-api (Local API)
- ✅ obsidian-excalidraw-plugin (Diagrams)

## Missing Plugin: Graph Analysis

The **Graph Analysis** plugin isn't installing. This is a known issue with some Obsidian plugins. Here are alternatives:

### Option 1: Use Built-in Graph View (Recommended)

Obsidian has a **built-in graph view** that works without any plugins:

1. Open Obsidian
2. Click the **Graph View** icon in the left sidebar (or press `Ctrl+G`)
3. The graph view will show all your wiki pages and their connections

**Built-in graph features:**
- Shows all pages as nodes
- Shows links between pages as edges
- Interactive (click nodes to navigate)
- Filter by tags, folders, etc.
- Adjust node size, link strength, etc.

### Option 2: Try Alternative Graph Plugins

If you need advanced graph features, try these alternatives:

1. **Graph Analysis** (the one you tried)
   - Sometimes has installation issues
   - Try: Settings → Community Plugins → Browse → Search "Graph Analysis"
   - If it fails, try the next option

2. **Juggl Link View**
   - Alternative graph visualization
   - Search for "Juggl" in Community Plugins

3. **Breadcrumbs**
   - Shows hierarchical relationships
   - Good for organizing knowledge

### Option 3: Use Dataview for Graph Queries

You can create graph-like queries using Dataview:

```markdown
---
id: graph-query
title: "Graph Query"
---

# All Pages with Links
```dataview
LIST
WHERE file.links != []
```

# Pages by Tag
```dataview
TABLE tags, file.links
WHERE tags != []
SORT tags
```

# Orphan Pages (No Links)
```dataview
LIST
WHERE file.links = []
```
```

## Verification Steps

### 1. Check Obsidian is Working

Open Obsidian and verify:
- [ ] Wiki vault opens correctly
- [ ] You can see files in the file explorer
- [ ] You can open and edit markdown files
- [ ] Graph view works (press `Ctrl+G`)

### 2. Check Plugins are Enabled

1. Go to **Settings** → **Community Plugins**
2. Verify these plugins are **enabled** (toggle should be ON):
   - [ ] Dataview
   - [ ] Calendar
   - [ ] obsidian-clipper
   - [ ] table-editor-obsidian
   - [ ] githobs (or obsidian-git)

### 3. Test Each Plugin

#### Test Dataview
1. Create a new file: `wiki/test-dataview.md`
2. Add this content:
   ```markdown
   ---
   id: test-dataview
   title: "Test Dataview"
   ---

   # All Pages
   ```dataview
   LIST
   WHERE file.path != "templates/"
   ```
   ```
3. Save the file
4. You should see a list of all wiki pages

#### Test Graph View
1. Press `Ctrl+G` or click the graph icon
2. You should see a graph with nodes for each page
3. Click on nodes to navigate

#### Test Calendar
1. Go to **Settings** → **Community Plugins** → **Calendar**
2. Set calendar folder to `personal/journal`
3. Click the Calendar icon in the left sidebar
4. You should see a calendar view

#### Test Git Integration
1. Go to **Settings** → **Community Plugins** → **Obsidian Git** (or githobs)
2. Configure:
   - **Auto commit interval**: 5 minutes
   - **Auto pull interval**: 10 minutes
   - **Auto push interval**: 30 minutes
3. Make a small change to any file
4. Wait 5 minutes
5. Check git status:
   ```bash
   cd /home/omarchy/Projects/LLM_database_DAM
   git status
   ```

### 4. Check Wiki Structure

```bash
# Verify wiki structure
ls -la wiki/
ls wiki/templates/
ls wiki/meta/

# Count files
find wiki -name "*.md" -type f | wc -l

# Check Obsidian config
ls wiki/.obsidian/
cat wiki/.obsidian/app.json
```

## Troubleshooting

### Issue: Graph Analysis Plugin Won't Install

**Solution 1: Use Built-in Graph View**
- Press `Ctrl+G` to open built-in graph view
- No plugin needed

**Solution 2: Try Alternative Plugin**
- Search for "Juggl" in Community Plugins
- Or "Breadcrumbs" for hierarchical views

**Solution 3: Check Plugin Compatibility**
- Go to Settings → About
- Check Obsidian version
- Some plugins require specific versions

### Issue: Plugins Not Showing Up

**Solution:**
1. Go to **Settings** → **Community Plugins**
2. Make sure **Community Plugins** is turned ON
3. Click **Browse** to search for plugins
4. Install and enable each plugin

### Issue: Git Sync Not Working

**Solution:**
1. Check git is configured:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

2. Check Obsidian Git plugin settings:
   - Go to Settings → Community Plugins → Obsidian Git
   - Verify auto-commit is enabled
   - Check git path is correct

3. Manually trigger sync:
   - Open command palette (`Ctrl+P`)
   - Type "Obsidian Git: Commit"
   - Press Enter

### Issue: Dataview Queries Not Working

**Solution:**
1. Make sure Dataview plugin is enabled
2. Check query syntax:
   ```markdown
   ```dataview
   LIST
   WHERE file.path != "templates/"
   ```
   ```
3. Refresh Dataview:
   - Open command palette (`Ctrl+P`)
   - Type "Dataview: Refresh"
   - Press Enter

### Issue: Calendar Not Showing Daily Notes

**Solution:**
1. Go to **Settings** → **Community Plugins** → **Calendar**
2. Set **Calendar folder** to `personal/journal`
3. Set **Daily note format** to `YYYY-MM-DD`
4. Click the Calendar icon in the left sidebar

## What's Working Now

Based on your setup, these should be working:

✅ **Obsidian** — Opens wiki vault correctly
✅ **File Explorer** — Shows all wiki files
✅ **Markdown Editing** — Can create and edit files
✅ **Built-in Graph View** — Shows wiki graph (Ctrl+G)
✅ **Dataview** — Dynamic queries (if enabled)
✅ **Calendar** — Daily notes (if configured)
✅ **Git Integration** — Auto-sync (if configured)
✅ **Web Clipper** — Browser extension (if installed)
✅ **Table Editor** — Advanced tables (if enabled)

## What's Optional

These plugins are nice to have but not required:

- **Graph Analysis** — Use built-in graph view instead
- **Templater** — Advanced templates (optional)
- **Marp Slides** — Slide creation (optional)
- **Excalidraw** — Diagrams (optional)
- **Local REST API** — API access (optional)

## Next Steps

### 1. Verify Everything Works

Run these checks:

```bash
# Check wiki structure
./scripts/wiki-status.sh

# Check CLI tools
./scripts/wiki-search.sh "test" --in content

# Check MCP server
cd mcp-server
python -c "from src.wiki import Wiki; wiki = Wiki('/home/omarchy/Projects/LLM_database_DAM/wiki'); print(f'Pages: {len(wiki.walk_wiki())}')"

# Check git
git status
git log --oneline -5
```

### 2. Test Obsidian Features

1. Open Obsidian
2. Test graph view (`Ctrl+G`)
3. Test Dataview queries
4. Test calendar
5. Test git sync

### 3. Create Your First Wiki Page

```bash
# Create a daily journal entry
cp wiki/templates/daily-log.md wiki/personal/journal/$(date +%Y-%m-%d).md

# Edit it in Obsidian
# Add some content, tasks, reflections
```

### 4. Proceed to Phase 2

Once everything is verified working:

1. Review Phase 2 plan: `docs/PHASE2_INTELLIGENCE_LAYER.md`
2. Install new dependencies:
   ```bash
   cd mcp-server
   python -m pip install sentence-transformers sqlite-vss networkx schedule
   ```
3. Start implementing Phase 2 components

## Summary

Your Obsidian setup is **mostly complete**! The only issue is the Graph Analysis plugin, but you have a perfectly good alternative with the **built-in graph view**.

**Key points:**
- ✅ Obsidian is installed and working
- ✅ Wiki vault is added
- ✅ Most plugins are installed
- ✅ Built-in graph view works (no plugin needed)
- ✅ Ready to proceed with Phase 2

**Next action:**
1. Test the built-in graph view (`Ctrl+G`)
2. Verify all other plugins are working
3. Run the verification checks above
4. Start Phase 2 implementation when ready

---

**Everything looks good! You're ready to proceed with Phase 2.**
