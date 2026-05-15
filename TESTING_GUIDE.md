# Memex Testing & Setup Guide

## Quick Start (5 minutes)

### 1. Install Obsidian on Arch Linux

```bash
# Install Obsidian (choose one method)
yay -S obsidian-appimage          # Recommended: AppImage version
# OR
yay -S obsidian                   # Native package
# OR
yay -S obsidian-bin               # Binary package
```

### 2. Open Your Wiki in Obsidian

```bash
# Navigate to your project directory
cd /home/omarchy/Projects/LLM_database_DAM

# Open Obsidian with the wiki folder
obsidian wiki/
```

Or:
1. Open Obsidian application
2. Click "Open folder as vault"
3. Navigate to `/home/omarchy/Projects/LLM_database_DAM/wiki`
4. Click "Open"

### 3. Install Required Obsidian Plugins

Open Obsidian, then:
1. Go to **Settings** → **Community Plugins** → **Browse**
2. Install these plugins (in order):
   - **Dataview** (for dynamic queries)
   - **Graph Analysis** (for graph view)
   - **Obsidian Git** (for git sync)
   - **Web Clipper** (for web content capture)
   - **Advanced Tables** (for table editing)
   - **Calendar** (for daily notes)

3. Enable each plugin after installation

### 4. Configure Obsidian Git

1. Go to **Settings** → **Community Plugins** → **Obsidian Git**
2. Set these settings:
   - **Auto commit interval**: 5 minutes
   - **Auto pull interval**: 10 minutes
   - **Auto push interval**: 30 minutes
   - **Commit message**: "Auto-commit from Obsidian"

### 5. Test Your Wiki

Open these files in Obsidian to verify everything works:

- `wiki/index.md` — Main navigation index
- `wiki/log.md` — Activity log
- `wiki/hot.md` — Hot cache
- `wiki/meta/summary.md` — About you
- `wiki/meta/tags-index.md` — Tag taxonomy

## Comprehensive Testing Guide

### Phase 0: Core Wiki Engine Tests

#### Test 1: Directory Structure

```bash
# Check all directories exist
ls -la wiki/
ls -la wiki/personal/
ls -la wiki/research/
ls -la wiki/books/
ls -la wiki/business/
ls -la wiki/templates/
ls -la wiki/meta/
```

**Expected output:** All directories should exist with proper structure.

#### Test 2: Templates

```bash
# Check all templates exist
ls wiki/templates/
```

**Expected output:** 22 template files should be listed.

#### Test 3: Schema Files

```bash
# Check schema files exist and are readable
cat CLAUDE.md | head -20
cat AGENTS.md | head -20
cat PROJECT_BRIEF.md | head -20
```

**Expected output:** All files should be readable and contain proper content.

#### Test 4: Claude Code Skills

```bash
# Check skills exist
ls .claude/commands/
cat .claude/commands/memex-ingest.md | head -30
cat .claude/commands/memex-query.md | head -30
cat .claude/commands/memex-lint.md | head -30
```

**Expected output:** 3 skill files should exist with proper content.

### Phase 1: Tools, MCP, Capture Tests

#### Test 5: MCP Server

```bash
# Test MCP server imports
cd mcp-server
python -c "from src.wiki import Wiki; print('Wiki imports OK')"
python -c "from src.server import mcp; print('Server imports OK')"

# Test Wiki class
python -c "from src.wiki import Wiki; wiki = Wiki('/home/omarchy/Projects/LLM_database_DAM/wiki'); print(f'Pages: {len(wiki.walk_wiki())}')"
```

**Expected output:** All imports should succeed, and you should see "Pages: 6" (or more).

#### Test 6: CLI Tools

```bash
# Test all CLI scripts
./scripts/wiki-log.sh
./scripts/wiki-status.sh
./scripts/wiki-search.sh "test" --in content
./scripts/wiki-search.sh "meta" --in tags
./scripts/wiki-search.sh "index" --in titles
./scripts/hot-cache-write.sh
./scripts/git-sync.sh
```

**Expected output:** All scripts should run without errors and produce meaningful output.

#### Test 7: Voice Capture (Optional)

```bash
# Test voice capture script (requires microphone)
# This will record 5 seconds of audio and transcribe it
./scripts/voice-capture.sh
```

**Expected output:** Script should record audio and attempt transcription (requires whisper.cpp).

### Phase 2: Obsidian Integration Tests

#### Test 8: Obsidian Graph View

1. Open Obsidian
2. Click the **Graph View** icon (or press `Ctrl+G`)
3. Verify that:
   - All wiki pages appear as nodes
   - Links between pages appear as edges
   - The graph is interactive (click nodes to navigate)

**Expected output:** Graph view should show all wiki pages with proper connections.

#### Test 9: Dataview Queries

Create a new file in Obsidian: `wiki/test-dataview.md`

```markdown
---
id: test-dataview
title: "Test Dataview"
type: system
category: system
---

# Dataview Test

## All Pages
```dataview
LIST
WHERE file.path != "templates/"
```

## Pages by Type
```dataview
TABLE type, category, status
WHERE file.path != "templates/"
SORT type
```

## Recent Activity
```dataview
TABLE file.mtime, updated
WHERE file.path != "templates/"
SORT file.mtime DESC
LIMIT 10
```
```

**Expected output:** Dataview should render tables with all wiki pages.

#### Test 10: Obsidian Git Sync

1. Make a small change to any wiki file in Obsidian
2. Wait 5 minutes (or manually trigger sync)
3. Check git status:

```bash
cd /home/omarchy/Projects/LLM_database_DAM
git status
git log --oneline -5
```

**Expected output:** Git should show your changes committed automatically.

#### Test 11: Web Clipper

1. Install the **Obsidian Web Clipper** browser extension
2. Navigate to any article (e.g., a blog post)
3. Click the Web Clipper extension
4. Select "Clip to Memex"
5. Choose a template (e.g., "learning-entry")
6. Click "Save"

**Expected output:** The article should appear in `wiki/_raw-sources/` and a new wiki page should be created.

### Phase 3: End-to-End Workflow Tests

#### Test 12: Ingest Workflow

1. Download a PDF or article to `wiki/_raw-sources/`
2. Open Claude Code
3. Run: `/memex-ingest`
4. Follow the prompts to classify and ingest the content

**Expected output:** A new wiki page should be created with proper frontmatter and cross-references.

#### Test 13: Query Workflow

1. Open Claude Code
2. Run: `/memex-query "What are my current goals?"`
3. Verify the response includes citations

**Expected output:** Query should return relevant information with proper citations.

#### Test 14: Lint Workflow

1. Open Claude Code
2. Run: `/memex-lint`
3. Review the health check results

**Expected output:** Lint should identify any issues (or report "No issues found").

#### Test 15: Daily Workflow

1. Create a new daily journal entry:
   ```bash
   cp wiki/templates/daily-log.md wiki/personal/journal/$(date +%Y-%m-%d).md
   ```
2. Edit the file in Obsidian
3. Add some tasks and reflections
4. Run: `./scripts/hot-cache-write.sh`
5. Check `wiki/hot.md`

**Expected output:** Daily entry should be created, and hot cache should be updated.

## Verification Checklist

Use this checklist to verify everything is working:

- [ ] Obsidian opens and displays the wiki vault
- [ ] All 22 templates are visible in `wiki/templates/`
- [ ] Graph view shows all wiki pages
- [ ] Dataview queries render correctly
- [ ] Obsidian Git auto-commits changes
- [ ] CLI scripts run without errors
- [ ] MCP server imports successfully
- [ ] Wiki class can read and write pages
- [ ] Hot cache is written correctly
- [ ] Git repository is initialized
- [ ] All documentation files exist
- [ ] Claude Code skills are available

## What's Working Now

✅ **Phase 0 — Core Wiki Engine** (COMPLETE)
- Full wiki directory structure (42 directories)
- 22 page templates with YAML frontmatter
- CLAUDE.md schema for Claude Code
- AGENTS.md for multi-agent coordination
- Meta files (index, log, hot, summary, tags-index)
- Git repository initialized

✅ **Phase 1 — Tools, MCP, Capture** (COMPLETE)
- MCP server with 11 tools (read, write, lint)
- Voice capture pipeline with whisper.cpp
- Task extraction engine with 4 pattern types
- 6 CLI tools (search, log, status, hot-cache, git-sync, daily-digest)
- Obsidian configuration (plugins, git sync)
- All scripts executable and tested

✅ **Documentation** (COMPLETE)
- 15 doc files created
- 6 Architecture Decision Records
- Complete feature matrix
- Build plan with phases
- Wiki structure documentation
- Token economics analysis

## What's Left to Do

### Phase 2 — Intelligence Layer (NEXT PHASE)

**Semantic Search**
- [ ] Implement embeddings-based search
- [ ] Add vector database (SQLite + sqlite-vss)
- [ ] Create semantic search API
- [ ] Integrate with MCP server

**Citation System**
- [ ] Build source-to-claim citation tracker
- [ ] Add citation validation
- [ ] Create citation graph visualization
- [ ] Implement citation quality scoring

**Knowledge Graph**
- [ ] Extract entities from wiki pages
- [ ] Build entity relationship graph
- [ ] Create graph query API
- [ ] Add graph visualization in Obsidian

**Background Daemon**
- [ ] Create background task scheduler
- [ ] Implement auto-indexing
- [ ] Add periodic health checks
- [ ] Create notification system

**Audit Trail**
- [ ] Track all wiki modifications
- [ ] Create change history viewer
- [ ] Add rollback functionality
- [ ] Implement audit log export

### Phase 3 — Advanced Features

**Graph Queries**
- [ ] Implement graph traversal queries
- [ ] Add pathfinding algorithms
- [ ] Create graph analytics
- [ ] Build graph-based recommendations

**Multi-Model Hot-Swap**
- [ ] Add model configuration system
- [ ] Implement model switching
- [ ] Create model comparison tools
- [ ] Add model performance tracking

**Quality Gates**
- [ ] Implement pre-entry quality checks
- [ ] Add content validation
- [ ] Create quality scoring
- [ ] Build quality dashboard

**Calendar Integration**
- [ ] Sync with Google Calendar
- [ ] Add deadline reminders
- [ ] Create calendar view
- [ ] Implement time-based queries

### Phase 4 — Future Features

**Web UI**
- [ ] Design web interface
- [ ] Implement web server
- [ ] Add authentication
- [ ] Create mobile-responsive design

**Mobile App**
- [ ] Build mobile app (React Native)
- [ ] Add offline support
- [ ] Implement sync
- [ ] Create mobile-specific features

**Cloud Sync**
- [ ] Add cloud storage integration
- [ ] Implement conflict resolution
- [ ] Create sync dashboard
- [ ] Add backup/restore

**Collaboration**
- [ ] Add multi-user support
- [ ] Implement sharing
- [ ] Create collaboration tools
- [ ] Add permission system

## Troubleshooting

### Obsidian Won't Open

**Problem:** Obsidian won't open the wiki vault.

**Solution:**
```bash
# Check wiki directory permissions
ls -la wiki/

# Fix permissions if needed
chmod -R 755 wiki/

# Try opening with full path
obsidian /home/omarchy/Projects/LLM_database_DAM/wiki
```

### MCP Server Won't Start

**Problem:** MCP server fails to start.

**Solution:**
```bash
# Check Python dependencies
cd mcp-server
python -m pip install -e .

# Check configuration
cat config.yaml

# Test imports
python -c "from src.wiki import Wiki; print('OK')"
```

### CLI Scripts Fail

**Problem:** CLI scripts fail with permission errors.

**Solution:**
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Check shebang lines
head -1 scripts/*.sh

# Test with bash explicitly
bash scripts/wiki-search.sh "test" --in content
```

### Git Sync Not Working

**Problem:** Obsidian Git not auto-committing.

**Solution:**
1. Check Obsidian Git plugin settings
2. Verify git is configured:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```
3. Manually trigger sync in Obsidian:
   - Open command palette (`Ctrl+P`)
   - Type "Obsidian Git: Commit"
   - Press Enter

### Dataview Queries Not Working

**Problem:** Dataview queries show errors.

**Solution:**
1. Ensure Dataview plugin is enabled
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

## Next Steps

1. **Complete Phase 0-1 Testing** (1-2 hours)
   - Run all tests in this guide
   - Verify everything works
   - Fix any issues

2. **Set Up Obsidian** (30 minutes)
   - Install Obsidian on Arch Linux
   - Configure plugins
   - Test graph view and Dataview

3. **Start Using Memex** (Ongoing)
   - Create daily journal entries
   - Ingest interesting content
   - Build your knowledge base

4. **Plan Phase 2** (Future)
   - Review Phase 2 requirements
   - Design semantic search system
   - Plan citation system architecture

## Support

If you encounter issues:

1. Check the documentation in `docs/`
2. Review the ADRs in `docs/adr/`
3. Test with the verification checklist
4. Check the troubleshooting section

For questions or issues, refer to:
- `PROJECT_BRIEF.md` — Complete project specification
- `docs/BUILD_PLAN.md` — Phased roadmap
- `docs/MCP_SERVER_SPEC.md` — MCP server documentation
- `docs/OBSIDIAN_SETUP.md` — Obsidian configuration guide
