"""Marp slide generation from wiki pages.

Converts wiki content into Marp markdown presentation format.
Supports Obsidian Marp plugin and standalone Marp CLI.
"""

import re
from pathlib import Path
from typing import Optional


class SlideGenerator:
    """
    Convert wiki pages to Marp slide decks.

    Marp format:
    --- (slide separator)
    ## Slide Title (H2 = new slide)

    Usage:
        gen = SlideGenerator(wiki_path)
        slides = gen.generate_from_page("my-research-topic")
        gen.to_marp(slides)  # returns markdown string
    """

    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)

    def generate_from_page(self, page_id: str) -> str:
        """Convert a wiki page to Marp slide format."""
        from ..wiki import Wiki

        wiki = Wiki(str(self.wiki_path))
        content = wiki.read_section(page_id)
        return self.convert(content, title=page_id.replace("-", " ").title())

    def convert(self, content: str, title: str = "Presentation") -> str:
        """Convert raw markdown content to Marp format."""
        import frontmatter

        try:
            post = frontmatter.loads(content)
            body = post.content
            metadata = dict(post)
        except Exception:
            body = content
            metadata = {}

        slides = []
        slides.append(f"---\nmarp: true\ntheme: default\npaginate: true\ntitle: {title}\n---\n")

        slides.append(f"# {title}\n")
        if metadata.get("status"):
            slides.append(f"**Status:** {metadata['status']}  \n")
        if metadata.get("tags"):
            tags_val = metadata["tags"]
            tags = ", ".join(tags_val) if isinstance(tags_val, list) else str(tags_val)
            slides.append(f"**Tags:** {tags}\n")

        slides.append("\n---\n\n")

        sections = self._split_into_sections(body)
        for section in sections:
            if not section.strip():
                continue
            if self._is_bullet_list(section):
                slides.append(self._convert_bullets_to_slides(section))
            elif self._is_heading(section):
                slides.append(self._convert_section_with_heading(section))
            else:
                slides.append(self._convert_paragraph(section))

        return "".join(slides)

    def _split_into_sections(self, content: str) -> list[str]:
        sections = []
        parts = re.split(r"\n(?=##?\s)", content)
        for part in parts:
            part = part.strip()
            if part:
                sections.append(part)
        return sections

    def _is_bullet_list(self, text: str) -> bool:
        bullet_lines = [line for line in text.split("\n") if line.strip()]
        return len(bullet_lines) > 2 and all(
            re.match(r"^[\-\*]\s", line) or re.match(r"^\d+\.\s", line)
            for line in bullet_lines[:3]
        )

    def _is_heading(self, text: str) -> bool:
        return bool(re.match(r"^#{1,3}\s", text.split("\n")[0]))

    def _convert_bullets_to_slides(self, text: str) -> str:
        lines = text.split("\n")
        current_slide = []
        slides_content = []

        for line in lines:
            if re.match(r"^[\-\*]\s", line) and len(current_slide) >= 7:
                slides_content.append("\n".join(current_slide) + "\n\n---\n\n")
                current_slide = []
            current_slide.append(line)

        if current_slide:
            slides_content.append("\n".join(current_slide) + "\n")
        return "".join(slides_content)

    def _convert_section_with_heading(self, text: str) -> str:
        lines = text.split("\n", 1)
        heading = lines[0] + "\n"
        body = lines[1].strip() if len(lines) > 1 else ""

        if len(body) > 500:
            paragraphs = self._split_into_paragraphs(body)
            result = heading + "\n" + paragraphs[0] + "\n\n---\n\n"
            for para in paragraphs[1:]:
                result += heading + "\n" + para + "\n\n---\n\n"
            return result
        return heading + body + "\n\n---\n\n"

    def _convert_paragraph(self, text: str) -> str:
        if len(text) > 800:
            chunks = text.split("\n\n")
            result = ""
            current = ""
            for chunk in chunks:
                if len(current) + len(chunk) < 700:
                    current += "\n\n" + chunk
                else:
                    result += current.strip() + "\n\n---\n\n"
                    current = chunk
            result += current.strip()
            return result + "\n\n---\n\n"
        return text.strip() + "\n\n---\n\n"

    def _split_into_paragraphs(self, text: str) -> list[str]:
        return [p.strip() for p in text.split("\n\n") if p.strip()]

    def to_file(self, page_id: str, output_path: Optional[str] = None) -> str:
        """Generate slides and save to file."""
        slides = self.generate_from_page(page_id)
        if output_path is None:
            slug = page_id.replace("-", "_")
            output_path = str(self.wiki_path / "slides" / f"{slug}.md")
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_text(slides, encoding="utf-8")
        return output_path
