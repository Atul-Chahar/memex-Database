"""Citation extraction and tracking."""
import re
from dataclasses import dataclass


@dataclass
class Citation:
    claim: str
    source_id: str
    source_type: str
    confidence: float
    page_id: str
    line_number: int


class CitationExtractor:
    WIKILINK_PATTERN = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]+)?\]\]")
    SOURCE_PATTERN = re.compile(
        r"(?i)(?:source|from|ref)\s*[:：]\s*([^\n]+)",
    )
    MARKDOWN_LINK_PATTERN = re.compile(
        r"\[([^\]]*)\]\(([^)]+)\)",
    )

    SOURCE_PREFIX_MAP = {
        "paper-": "paper",
        "book-": "book",
        "meeting-": "meeting",
        "person-": "person",
        "project-": "project",
        "trip-": "trip",
        "http": "web",
        "www.": "web",
    }

    def extract_citations(self, content: str, page_id: str) -> list[Citation]:
        citations = []
        lines = content.split("\n")
        for i, line in enumerate(lines):
            line_number = i + 1

            for match in self.WIKILINK_PATTERN.finditer(line):
                source_id = match.group(1).strip()
                if self._is_meaningful_link(source_id):
                    citations.append(Citation(
                        claim=line.strip()[:200],
                        source_id=source_id,
                        source_type=self._detect_source_type(source_id),
                        confidence=self._calculate_confidence(line),
                        page_id=page_id,
                        line_number=line_number,
                    ))

            for match in self.SOURCE_PATTERN.finditer(line):
                source_id = match.group(1).strip()
                citations.append(Citation(
                    claim=line.strip()[:200],
                    source_id=source_id,
                    source_type=self._detect_source_type(source_id),
                    confidence=0.8,
                    page_id=page_id,
                    line_number=line_number,
                ))

            for match in self.MARKDOWN_LINK_PATTERN.finditer(line):
                label = match.group(1).strip()
                url = match.group(2).strip()
                if url.startswith(("http://", "https://")):
                    citations.append(Citation(
                        claim=label if label else line.strip()[:200],
                        source_id=url,
                        source_type="web",
                        confidence=0.7,
                        page_id=page_id,
                        line_number=line_number,
                    ))

        return citations

    def _is_meaningful_link(self, source_id: str) -> bool:
        skip = ("index", "log", "hot", "summary", "tags-index", "README")
        stem = source_id.split("/")[-1].lower()
        return not any(stem == s.lower() for s in skip)

    def _detect_source_type(self, source_id: str) -> str:
        for prefix, stype in self.SOURCE_PREFIX_MAP.items():
            if prefix == "http" and source_id.startswith("http"):
                return stype
            if prefix in source_id.lower():
                return stype
        if "/" in source_id:
            top_level = source_id.split("/")[0]
            category_map = {
                "research": "paper",
                "books": "book",
                "business": "meeting",
                "people": "person",
                "projects": "project",
                "travel": "trip",
                "competitive-analysis": "web",
                "due-diligence": "web",
                "learning": "reference",
                "hobbies": "reference",
                "personal": "wiki",
            }
            return category_map.get(top_level, "wiki")
        return "wiki"

    def _calculate_confidence(self, line: str) -> float:
        score = 0.0
        if re.search(r"(?i)(?:source|from|ref|cite)\s*[:：]", line):
            score += 0.3
        if self.WIKILINK_PATTERN.search(line):
            score += 0.3
        if self.MARKDOWN_LINK_PATTERN.search(line):
            score += 0.2
        if re.search(r"(?i)(?:according to|as stated|as noted)", line):
            score += 0.2
        return min(score, 1.0)
