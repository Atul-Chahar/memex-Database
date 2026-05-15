"""Memex MCP Server — Universal AI agent access to your personal knowledge wiki.

Usage:
    memex-mcp                  # Run via entry point
    python -m src.server       # Run as module
    python src/server.py       # Run directly
"""

import logging
import sys

from mcp.server.fastmcp import FastMCP

from .config import load_config
from .tools.audit_tools import register_audit_tools
from .tools.calendar_tools import register_calendar_tools
from .tools.citation_tools import register_citation_tools
from .tools.daemon_tools import register_daemon_tools
from .tools.graph_tools import register_graph_tools
from .tools.knowledge_graph_tools import register_knowledge_graph_tools
from .tools.lint_tools import register_lint_tools
from .tools.llm_tools import register_llm_tools
from .tools.project_tools import register_project_tools
from .tools.quality_tools import register_quality_tools
from .tools.read_tools import register_read_tools
from .tools.semantic_tools import register_semantic_tools
from .tools.url_tools import register_url_tools
from .tools.write_tools import register_write_tools


def _register_slide_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    from pathlib import Path

    from .slide_gen import SlideGenerator

    gen = SlideGenerator(wiki_path)

    @mcp.tool()
    def generate_slides(page_id: str, output_path: str | None = None) -> str:
        """Generate a Marp slide deck from a wiki page.

        Converts a wiki page's markdown content into a Marp-compatible
        presentation format with slide separators (---) and auto-pagination.

        Args:
            page_id: Wiki page ID (e.g. 'research/my-paper')
            output_path: Optional path to save the slide markdown file.
                Defaults to wiki/slides/<page-id>.md
        """
        try:
            path = gen.to_file(page_id, output_path)
            slides_content = Path(path).read_text()
            return f"Slides generated: {path}\n\n{slides_content}"
        except Exception as e:
            return f"Error generating slides: {e}"

    @mcp.tool()
    def preview_slides(content: str, title: str = "Preview") -> str:
        """Preview Marp format conversion of raw markdown content.

        Args:
            content: Raw markdown content to convert to slides
            title: Presentation title
        """
        try:
            return gen.convert(content, title=title)
        except Exception as e:
            return f"Error converting slides: {e}"


def _register_voice_tools(mcp):
    try:
        from .voice_capture import register_voice_tools as _reg

        _reg(mcp)
    except Exception as e:
        logging.getLogger("memex").warning(f"Voice tools not loaded: {e}")


def setup_logging(level: str = "info") -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s",
        stream=sys.stderr,
    )


config = load_config()
setup_logging(config.get("log_level", "info"))

mcp = FastMCP("memex")
mcp.config = config

register_read_tools(mcp)
register_write_tools(mcp)
register_lint_tools(mcp)
register_citation_tools(mcp)
register_semantic_tools(mcp)
register_knowledge_graph_tools(mcp)
register_graph_tools(mcp)
register_daemon_tools(mcp)
register_audit_tools(mcp)
register_calendar_tools(mcp)
register_llm_tools(mcp)
register_quality_tools(mcp)
register_url_tools(mcp)
register_project_tools(mcp)
_register_slide_tools(mcp)
_register_voice_tools(mcp)


def main():
    """Entry point for the MCP server. Loads config and starts the server."""
    logger = logging.getLogger("memex")
    logger.info(f"Memex MCP server starting — wiki: {config['wiki_path']}")
    mcp.run()


if __name__ == "__main__":
    main()
