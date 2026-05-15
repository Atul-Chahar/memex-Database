"""MCP tools for fetching and ingesting URL content into the wiki."""

import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse


def _url_to_slug(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.hostname or "unknown"
    path = parsed.path.rstrip("/")
    slug = f"{host}{path}".replace("/", "-").replace(".", "-")[:80]
    slug = re.sub(r"[^a-zA-Z0-9_-]", "", slug)
    return slug.strip("-")


def _fetch_url_html(url: str, timeout: int) -> str:
    import httpx

    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        raise ValueError(f"URL scheme must be http or https, got: {scheme}")

    blocked = {
        "localhost", "127.0.0.1", "::1", "0.0.0.0",
        "169.254.169.254",
    }
    hostname = parsed.hostname or ""
    if hostname.lower() in blocked or hostname.startswith("127."):
        raise ValueError(f"URL resolves to blocked host: {hostname}")

    headers = {
        "User-Agent": "Memex/1.0 (knowledge-base-bot)",
        "Accept": "text/html,application/xhtml+xml",
    }
    response = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
    response.raise_for_status()
    return response.text


def _html_to_markdown(html: str) -> str:
    import re

    import html2text

    h = html2text.HTML2Text()
    h.ignore_links = False
    h.ignore_images = True
    h.body_width = 0
    h.skip_internal_links = True
    h.default_image_alt = ""

    markdown = h.handle(html)

    markdown = re.sub(r"\n{4,}", "\n\n\n", markdown)
    return markdown.strip()


def _extract_title(html: str, url: str) -> str:
    import re

    match = re.search(r"<title>(.+?)</title>", html, re.IGNORECASE | re.DOTALL)
    if match:
        title = re.sub(r"\s+", " ", match.group(1)).strip()
        return title[:200]
    parsed = urlparse(url)
    return parsed.hostname or "Unknown page"


def register_url_tools(mcp):
    wiki_path = mcp.config["wiki_path"]

    @mcp.tool()
    def fetch_url(url: str, folder: str = "research/inbox") -> str:
        """Fetch a URL, convert to markdown, and save to the wiki.

        Downloads the web page, extracts the title, converts HTML to markdown,
        and saves it as a new page in the specified wiki folder.
        Also saves the raw HTML source to _raw-sources/.

        Args:
            url: The complete URL to fetch (e.g. https://example.com/article)
            folder: Wiki folder to save to (default: research/inbox).
                Use 'personal/inbox', 'research/inbox', 'projects/' etc.
        """
        start = time.monotonic()
        wiki_root = Path(wiki_path)

        try:
            html = _fetch_url_html(url, timeout=15)
        except Exception as e:
            return f"Error fetching {url}: {e}"

        title = _extract_title(html, url)
        markdown = _html_to_markdown(html)
        slug = _url_to_slug(url)
        elapsed = round(time.monotonic() - start, 1)

        safe_folder = folder.strip("/")
        page_path = f"{safe_folder}/{slug}.md"
        full_path = wiki_root / page_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        frontmatter = (
            f"---\n"
            f"id: url-{slug}\n"
            f'title: "{title}"\n'
            f"type: web-clip\n"
            f"category: research\n"
            f"created: {timestamp}\n"
            f"updated: {timestamp}\n"
            f"tags: [source:web, url:{url}]\n"
            f"status: draft\n"
            f"rev: 1\n"
            f"source: _raw-sources/{slug}.html\n"
            f"source-type: url\n"
            f"cross-refs:\n"
            f"  people: []\n"
            f"  projects: []\n"
            f"  topics: []\n"
            f"---\n\n"
        )

        body = markdown[:80000] if len(markdown) > 80000 else markdown

        full_content = frontmatter + body

        tmp = full_path.with_suffix(full_path.suffix + ".tmp")
        tmp.write_text(full_content, encoding="utf-8")
        tmp.rename(full_path)

        raw_dir = wiki_root / "_raw-sources"
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{slug}.html").write_text(html, encoding="utf-8")

        log_path = wiki_root / "meta" / "log.md"
        if not log_path.exists():
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("", encoding="utf-8")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] fetch | web | [[{page_path}]]: Fetched {url}\n")

        return (
            f"Page created: {page_path}\n"
            f"Title: {title}\n"
            f"Content: {len(body):,} chars\n"
            f"Fetched in: {elapsed}s\n"
        )

    @mcp.tool()
    def paste_text(content: str, category: str = "general") -> str:
        """Save pasted text or quote to the wiki as a quick note.

        A lightweight capture method for saving short notes, quotes,
        or text snippets quickly without adding a full page.

        Args:
            content: The text or quote to save
            category: Wiki category (personal, research, business,
                learning, projects, ideas, or general)
        """
        from ..wiki import Wiki

        wiki = Wiki(wiki_path)
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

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
        target_path = wiki.root / target
        target_path.parent.mkdir(parents=True, exist_ok=True)

        entry = f"\n## [{timestamp}]\n\n> {content}\n"
        with open(target_path, "a", encoding="utf-8") as f:
            f.write(entry)

        log_path = wiki.root / "meta" / "log.md"
        if not log_path.exists():
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_text("", encoding="utf-8")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] paste | {category} | [[{target}]]: Quick note saved\n")

        return f"Note saved to {target}"

    mcp.__dict__["_paste_text"] = paste_text
    mcp.__dict__["_fetch_url"] = fetch_url


def paste_text(content: str, category: str = "general", wiki_path: str = "") -> str:
    """Standalone paste_text that can be used without MCP registration.

    When used through register_url_tools, wiki_path comes from the closure.
    This standalone version requires explicit wiki_path.
    """
    from datetime import datetime, timezone

    from ..wiki import Wiki

    wiki = Wiki(wiki_path)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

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
    target_path = wiki.root / target
    target_path.parent.mkdir(parents=True, exist_ok=True)

    entry = f"\n## [{timestamp}]\n\n> {content}\n"
    with open(target_path, "a", encoding="utf-8") as f:
        f.write(entry)

    log_path = wiki.root / "meta" / "log.md"
    if not log_path.exists():
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text("", encoding="utf-8")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] paste | {category} | [[{target}]]: Quick note saved\n")

    return f"Note saved to {target}"
