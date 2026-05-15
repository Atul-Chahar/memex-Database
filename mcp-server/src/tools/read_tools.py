"""MCP tools for reading the wiki."""

from ..wiki import Wiki


def register_read_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def get_summary() -> str:
        """Get high-level summary of who the user is and what they're working on.

        Returns meta/summary.md content plus recent session context from hot.md if available.
        Use this as the first tool when starting a session to understand the user's context.
        """
        wiki = Wiki(wiki_path)
        summary = wiki.read_summary()
        hot = wiki.read_hot_cache()
        if hot:
            summary += "\n\n---\n## Recent Session Context\n" + hot
        return summary

    @mcp.tool()
    def get_section(section_name: str) -> str:
        """Get a specific wiki section by its path.

        For a file like wiki/personal/journal/2026-04-30.md,
        pass 'personal/journal/2026-04-30'.
        If the path is a directory, returns a file listing.
        If the path has no .md extension, one is appended automatically.

        Args:
            section_name: Path relative to wiki root
                (e.g. 'projects/index', 'personal/journal/2026-04-30')
        """
        wiki = Wiki(wiki_path)
        return wiki.read_section(section_name)

    @mcp.tool()
    def get_wiki_index() -> str:
        """Get the master index of everything in the wiki (meta/index.md).

        This is the content-oriented catalog — start here to discover what pages exist.
        Returns the full index as markdown with links and summaries.
        """
        wiki = Wiki(wiki_path)
        return wiki.read_index()

    @mcp.tool()
    def list_categories() -> str:
        """List all available wiki categories/sections with page counts.

        Returns top-level directories like research/, business/, personal/, projects/
        with a count of how many markdown pages each contains.
        """
        wiki = Wiki(wiki_path)
        return wiki.list_categories()

    @mcp.tool()
    def get_today_tasks() -> str:
        """Get all tasks, reminders, and deadlines due today.

        Scans all wiki pages for deadline/due-date patterns matching today's date
        and unchecked task checkboxes (- [ ]) mentioning today.
        """
        wiki = Wiki(wiki_path)
        return wiki.get_today_tasks()

    @mcp.tool()
    def get_recent_activity(days: int = 7) -> str:
        """Get recent wiki changes from the append-only log (meta/log.md).

        Returns the last ~60 lines of the log which should cover the requested period.

        Args:
            days: Number of days to look back (default 7, informational only)
        """
        wiki = Wiki(wiki_path)
        return wiki.get_recent_activity(days)

    @mcp.tool()
    def search_wiki(query: str) -> str:
        """Full-text search across all wiki markdown files.

        Uses ripgrep (rg) if available, otherwise falls back to a Python search.
        Returns matching file paths, titles, and content previews.

        Args:
            query: Search term to find in wiki content
        """
        wiki = Wiki(wiki_path)
        results = wiki.search(query)
        if not results:
            return f"No results found for '{query}'."
        output = [f"## Search results for '{query}'\n"]
        for r in results:
            output.append(f"### {r['title']}")
            output.append(f"Path: {r['path']}")
            preview = r['preview'][:150].replace("\n", " ")
            output.append(f"Preview: {preview}...")
            output.append("")
        return "\n".join(output)
