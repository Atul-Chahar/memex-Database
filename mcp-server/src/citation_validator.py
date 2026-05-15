"""Validate citations against wiki sources."""
from pathlib import Path

from .citations import Citation


class CitationValidator:
    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path).resolve()

    def validate_citation(self, citation: Citation) -> dict:
        source_exists = self._source_exists(citation.source_id)
        issues = []

        if not source_exists:
            issues.append(f"Source not found in wiki: {citation.source_id}")

        if citation.confidence < 0.3:
            issues.append(
            f"Low confidence citation ({citation.confidence:.1f}): "
            f"'{citation.claim[:80]}...'"
        )

        if citation.source_type == "web" and not citation.source_id.startswith("http"):
            issues.append(f"Web citation without URL: {citation.source_id}")

        return {
            "valid": len(issues) == 0,
            "source_exists": source_exists,
            "confidence": citation.confidence,
            "issues": issues,
            "source_id": citation.source_id,
            "source_type": citation.source_type,
            "page_id": citation.page_id,
            "line_number": citation.line_number,
        }

    def validate_all_citations(self, citations: list[Citation]) -> list[dict]:
        return [self.validate_citation(c) for c in citations]

    def get_citation_stats(self) -> dict:
        total = 0
        valid = 0
        invalid = 0
        missing_sources = 0

        from .citations import CitationExtractor
        extractor = CitationExtractor()

        for md_file in self.wiki_path.rglob("*.md"):
            if self._should_skip(md_file):
                continue
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                rel = str(md_file.relative_to(self.wiki_path))
                page_id = rel.replace(".md", "")
                citations = extractor.extract_citations(content, page_id)
                for c in citations:
                    total += 1
                    result = self.validate_citation(c)
                    if result["valid"]:
                        valid += 1
                    else:
                        invalid += 1
                        if not result["source_exists"]:
                            missing_sources += 1
            except Exception:
                continue

        return {
            "total": total,
            "valid": valid,
            "invalid": invalid,
            "missing_sources": missing_sources,
            "health": (
            "good" if total == 0 or (invalid / max(total, 1)) < 0.3
            else "needs_attention"
        ),
        }

    def _source_exists(self, source_id: str) -> bool:
        if source_id.startswith(("http://", "https://")):
            return True
        page_path = source_id.replace(":", "").replace(" ", "-")
        candidates = [
            self.wiki_path / f"{page_path}.md",
            self.wiki_path / f"{source_id.replace('.md', '')}.md",
            self.wiki_path / f"{source_id}.md",
            self.wiki_path / f"{source_id}",
        ]
        return any(c.exists() for c in candidates)

    def _should_skip(self, path: Path) -> bool:
        skip_names = {".obsidian", "templates"}
        return any(s in str(path) for s in skip_names)
