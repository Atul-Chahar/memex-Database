"""Tests for URL fetch and paste tools."""

import pytest
from pathlib import Path


class TestURLHelpers:
    def test_url_to_slug(self):
        from src.tools.url_tools import _url_to_slug

        assert _url_to_slug("https://example.com/article") == "example-com-article"
        assert "-" in _url_to_slug("https://example.com")
        assert len(_url_to_slug("https://very-long-domain.com/path/to/page")) <= 80

    def test_extract_title_from_html(self):
        from src.tools.url_tools import _extract_title

        html = "<html><head><title>Test Page Title</title></head></html>"
        assert _extract_title(html, "https://example.com") == "Test Page Title"

        empty_html = "<html><body>No title</body></html>"
        assert _extract_title(empty_html, "https://example.com/page") == "example.com"

    def test_html_to_markdown_converts_basic_html(self):
        from src.tools.url_tools import _html_to_markdown

        html = "<html><body><h1>Hello</h1><p>This is a <strong>test</strong>.</p></body></html>"
        md = _html_to_markdown(html)
        assert "Hello" in md
        assert "test" in md

    def test_html_to_markdown_removes_extra_newlines(self):
        from src.tools.url_tools import _html_to_markdown

        html = "<p>Para 1</p>\n\n\n\n\n<p>Para 2</p>"
        md = _html_to_markdown(html)
        assert "\n\n\n\n\n" not in md

    def test_url_to_slug_handles_special_chars(self):
        from src.tools.url_tools import _url_to_slug

        slug = _url_to_slug("https://example.com/page?id=123&ref=test")
        assert slug
        assert len(slug) <= 80
        assert "?" not in slug
        assert "&" not in slug


class TestPasteText:
    def test_paste_text_creates_note_file(self, tmp_path):
        from src.tools.url_tools import paste_text

        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()

        result = paste_text("This is a quick note.", category="general", wiki_path=str(wiki_root))

        assert "saved" in result.lower() or "personal" in result.lower()
        assert (wiki_root / "personal" / "notes.md").exists()

    def test_paste_text_appends_to_existing_file(self, tmp_path):
        from src.tools.url_tools import paste_text

        wiki_root = tmp_path / "wiki"
        wiki_root.mkdir()
        (wiki_root / "personal").mkdir()
        existing = wiki_root / "personal" / "notes.md"
        existing.write_text("# Notes\n\nPrevious content.")

        result = paste_text("New note added.", category="personal", wiki_path=str(wiki_root))

        assert "saved" in result.lower()
        content = existing.read_text()
        assert "Previous content" in content
        assert "New note added" in content