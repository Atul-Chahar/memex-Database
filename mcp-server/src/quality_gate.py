"""Pre-write quality validation for wiki entries."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import frontmatter


@dataclass
class QualityResult:
    passed: bool
    score: float
    issues: list[dict]
    warnings: list[dict]


REQUIRED_FRONTMATTER = ["title", "type", "category"]
MIN_CONTENT_LENGTH = 50
MAX_CONTENT_LENGTH = 100_000


class QualityGate:
    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)

    def check(self, content: str, page_id: Optional[str] = None) -> QualityResult:
        issues = []
        warnings = []
        score = 1.0

        schema_issues = self._check_schema(content)
        for issue in schema_issues:
            issues.append(issue)
            score -= 0.15

        link_issues = self._check_wikilinks(content)
        for issue in link_issues:
            issues.append(issue)
            score -= 0.1

        quality_issues = self._check_content_quality(content)
        for issue in quality_issues:
            warnings.append(issue)
            score -= 0.05

        if page_id:
            dup_warnings = self._check_duplicates(content, page_id)
            warnings.extend(dup_warnings)

        score = max(0.0, score)
        passed = len([i for i in issues if i["severity"] == "error"]) == 0

        return QualityResult(
            passed=passed,
            score=round(score, 3),
            issues=issues,
            warnings=warnings,
        )

    def _check_schema(self, content: str) -> list[dict]:
        issues = []
        if not content.strip().startswith("---"):
            issues.append({
                "severity": "error",
                "code": "MISSING_FRONTMATTER",
                "message": "Content must start with YAML frontmatter",
                "field": "frontmatter",
            })
            return issues

        try:
            post = frontmatter.loads(content)
            for field in REQUIRED_FRONTMATTER:
                if not post.get(field):
                    issues.append({
                        "severity": "error",
                        "code": "MISSING_REQUIRED_FIELD",
                        "message": f"Missing required frontmatter field: {field}",
                        "field": field,
                    })
        except Exception as e:
            issues.append({
                "severity": "error",
                "code": "INVALID_FRONTMATTER",
                "message": f"Invalid YAML frontmatter: {e}",
                "field": "frontmatter",
            })
        return issues

    def _check_wikilinks(self, content: str) -> list[dict]:
        issues = []
        wikilinks = re.findall(r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]", content)
        skip = {"index", "log", "hot", "summary", "tags-index"}

        for link in wikilinks:
            link_clean = link.strip()
            if link_clean.lower() in skip:
                continue

            candidates = [
                self.wiki_path / f"{link_clean}.md",
                self.wiki_path / f"{link_clean.replace('-', '/')}.md",
            ]
            if not any(c.exists() for c in candidates):
                issues.append({
                    "severity": "error",
                    "code": "BROKEN_WIKILINK",
                    "message": f"[[{link_clean}]] resolves to no existing page",
                    "field": link_clean,
                })
        return issues

    def _check_content_quality(self, content: str) -> list[dict]:
        warnings = []

        try:
            post = frontmatter.loads(content)
            body = post.content
        except Exception:
            body = content

        body = body.strip()
        body_len = len(body)
        if body_len < MIN_CONTENT_LENGTH:
            warnings.append({
                "severity": "warning",
                "code": "CONTENT_TOO_SHORT",
                "message": f"Body content is {body_len} chars, "
                           f"minimum recommended: {MIN_CONTENT_LENGTH}",
                "field": "content",
            })

        if body_len > MAX_CONTENT_LENGTH:
            warnings.append({
                "severity": "warning",
                "code": "CONTENT_TOO_LONG",
                "message": f"Body content is {body_len} chars, "
                           f"maximum recommended: {MAX_CONTENT_LENGTH}",
                "field": "content",
            })

        placeholder_patterns = [
            r"^todo$", r"^fill in", r"^replace this",
            r"^your content here", r"^\[ \]$",
        ]
        for pattern in placeholder_patterns:
            if re.match(pattern, body, re.IGNORECASE):
                warnings.append({
                    "severity": "warning",
                    "code": "PLACEHOLDER_CONTENT",
                    "message": "Content appears to contain placeholder text",
                    "field": "content",
                })
                break

        return warnings

    def _check_duplicates(self, content: str, page_id: str) -> list[dict]:
        warnings = []

        try:
            post = frontmatter.loads(content)
            body = post.content.strip()[:200].lower()
        except Exception:
            body = content.strip()[:200].lower()

        if not body:
            return warnings

        from .wiki import Wiki

        wiki = Wiki(str(self.wiki_path))
        for entry in wiki.walk_wiki():
            entry_id = entry["path"].replace(".md", "")
            if entry_id == page_id:
                continue
            try:
                other_content = wiki.read_section(entry_id).lower()
                if body in other_content[:500]:
                    warnings.append({
                        "severity": "warning",
                        "code": "POSSIBLE_DUPLICATE",
                        "message": f"Content may duplicate: {entry['path']}",
                        "field": "content",
                    })
                    break
            except Exception:
                continue
        return warnings
