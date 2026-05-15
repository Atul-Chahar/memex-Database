"""MCP tools for quality gates and wiki health."""

import json

from ..health_score import WikiHealth
from ..quality_gate import QualityGate
from ..wiki import Wiki


def register_quality_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def quality_check(content: str) -> str:
        """Validate content against quality gates before writing to wiki.

        Checks: valid frontmatter, required fields, all wikilinks resolve,
        minimum content length, no placeholder text, no duplicate content.

        Args:
            content: Full markdown content with YAML frontmatter to validate
        """
        gate = QualityGate(wiki_path)
        result = gate.check(content)
        return json.dumps({
            "passed": result.passed,
            "score": result.score,
            "issues": result.issues,
            "warnings": result.warnings,
        }, indent=2)

    @mcp.tool()
    def get_health_score() -> str:
        """Calculate overall wiki health score (0-100) with grade (A-F).

        Components: frontmatter completeness, link integrity, freshness,
        cross-reference density, activity level. Each worth 20 points.
        """
        health = WikiHealth(wiki_path)
        result = health.calculate()
        return json.dumps(result, indent=2)

    @mcp.tool()
    def check_frontmatter(page_id: str) -> str:
        """Check if a wiki page has valid frontmatter.

        Args:
            page_id: Page path relative to wiki root
        """
        wiki = Wiki(wiki_path)
        content = wiki.read_section(page_id)
        gate = QualityGate(wiki_path)
        result = gate.check(content, page_id=page_id)
        fm_issues = [
            i for i in result.issues
            if i["field"] == "frontmatter" or i["code"].startswith("MISSING")
        ]
        return json.dumps({
            "page_id": page_id,
            "passed": len(fm_issues) == 0,
            "frontmatter_issues": fm_issues,
        }, indent=2)
