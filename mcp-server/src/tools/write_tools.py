"""MCP tools for writing to the wiki."""

from datetime import datetime, timezone

from ..wiki import Wiki


def register_write_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def add_entry(content: str, category: str = "general") -> str:
        """Add new content to the wiki as a timestamped entry.

        Appends the content to a category-specific notes file with a UTC timestamp.
        Also logs the operation to meta/log.md.

        Args:
            content: The text content to add (markdown supported)
            category: Wiki category (personal, research, business, learning,
                projects, ideas, or general)
        """
        wiki = Wiki(wiki_path)
        category_map = {
            "personal": "personal/notes.md",
            "research": "research/notes.md",
            "business": "business/notes.md",
            "learning": "learning/notes.md",
            "projects": "projects/notes.md",
            "ideas": "projects/idea-inbox.md",
            "general": "personal/notes.md",
        }
        target = category_map.get(category, "personal/notes.md")
        wiki_path_full = wiki.root / target
        wiki_path_full.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        entry = f"\n## [{timestamp}]\n{content}\n"

        with open(wiki_path_full, "a", encoding="utf-8") as f:
            f.write(entry)

        log_path = wiki.root / "meta" / "log.md"
        if not log_path.exists():
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("", encoding="utf-8")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] new | {category} | [[{target}]]: Content added\n")

        return f"Content added to {target}"

    @mcp.tool()
    def write_page(path: str, content: str) -> str:
        """Write or overwrite a full wiki page.

        Creates the file (and parent directories) if it doesn't exist.
        Writes atomically using a temporary file then rename.
        Also logs the operation to meta/log.md.

        Args:
            path: Relative path within wiki (e.g. 'personal/journal/2026-04-30.md')
            content: Full markdown content with YAML frontmatter for the page
        """
        wiki = Wiki(wiki_path)
        wiki.write_section(path, content)

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        log_path = wiki.root / "meta" / "log.md"
        if not log_path.exists():
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("", encoding="utf-8")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] new | content | [[{path}]]: Page written\n")

        return f"Page written to {path}"
