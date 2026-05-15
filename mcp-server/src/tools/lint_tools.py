"""MCP tools for health-checking the wiki."""

import re
from datetime import datetime, timezone

import frontmatter

from ..wiki import Wiki


def register_lint_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def lint_wiki() -> str:
        """Run health checks on the wiki.

        Checks for:
        - Orphan pages (no inbound [[wikilinks]])
        - Stale pages (not updated in 30+ days)
        - Missing frontmatter on pages
        - CONTRADICTION markers that need resolution
        - Pages with read errors

        Returns a report of all issues found.
        """
        wiki = Wiki(wiki_path)
        issues = []

        all_pages = set()
        linked_pages = set()

        for md_file in wiki.root.rglob("*.md"):
            if "templates" in str(md_file):
                continue
            rel = str(md_file.relative_to(wiki.root))
            all_pages.add(rel)

            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                links = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
                for link in links:
                    linked_pages.add(link)

                if "CONTRADICTION" in content:
                    issues.append(f"[CONTRADICTION] Found in: {rel}")

                if not content.strip().startswith("---"):
                    issues.append(f"[MISSING-FRONTMATTER] {rel}")

                try:
                    post = frontmatter.loads(content)
                    updated = post.get("updated", "")
                    if updated:
                        try:
                            update_date = datetime.strptime(str(updated)[:10], "%Y-%m-%d")
                            now = datetime.now(timezone.utc)
                            delta = now - update_date.replace(tzinfo=timezone.utc)
                            if delta.days > 30:
                                status = post.get("status", "")
                                if status not in ("archived", "final"):
                                    issues.append(f"[STALE] {rel} (last updated {updated})")
                        except ValueError:
                            pass
                except Exception:
                    pass
            except Exception as e:
                issues.append(f"[ERROR] Cannot read {rel}: {e}")

        for page in all_pages:
            page_id = page.replace(".md", "").replace("/", "-")
            if page not in linked_pages and page_id not in linked_pages:
                system_files = ("meta/", "templates/", "index.md", "log.md", "hot.md", "summary.md")
                if any(s in page for s in system_files):
                    continue
                issues.append(f"[ORPHAN] No inbound links: {page}")

        if not issues:
            return "Wiki health check passed. No issues found."

        return "## Wiki Lint Results\n\n" + "\n".join(issues)

    @mcp.tool()
    def check_links() -> str:
        """Check for broken/dead [[wikilinks]] across the wiki.

        Scans every page for wikilink syntax, then verifies each target
        exists as a file or directory in the wiki. Reports any that
        cannot be resolved.

        Returns a list of broken links or a pass message.
        """
        wiki = Wiki(wiki_path)
        broken = []

        for md_file in wiki.root.rglob("*.md"):
            if "templates" in str(md_file):
                continue
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                links = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
                rel = str(md_file.relative_to(wiki.root))

                for link in links:
                    if "://" in link or link.startswith("http"):
                        continue
                    link_clean = link.split("#")[0].lstrip("/")
                    target = wiki.root / link_clean
                    t_md = target.with_suffix(".md")
                    if not t_md.exists() and not target.is_dir() and not target.exists():
                        broken.append(f"- `[[{link}]]` in `{rel}` => target not found")
            except Exception:
                continue

        if not broken:
            return "All wikilinks resolve correctly."

        return "## Broken Links\n\n" + "\n".join(broken[:30])
