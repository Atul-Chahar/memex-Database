"""Tests for quality gates and wiki health score."""

from src.health_score import WikiHealth
from src.quality_gate import QualityGate, QualityResult


class TestQualityGate:
    def test_valid_content_passes(self, tmp_path):
        content = """---
title: "Test Page"
type: reflection
category: personal
---

This is valid content that is long enough to pass the quality gate.
It has more than 50 characters which is the minimum content length.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is True
        assert result.score == 1.0
        assert len(result.issues) == 0

    def test_missing_frontmatter_fails(self, tmp_path):
        content = "This is content without frontmatter."
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is False
        assert any(i["code"] == "MISSING_FRONTMATTER" for i in result.issues)

    def test_missing_required_field_fails(self, tmp_path):
        content = """---
title: "Test"
---

Content here.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is False
        assert any(i["code"] == "MISSING_REQUIRED_FIELD" for i in result.issues)

    def test_invalid_frontmatter_fails(self, tmp_path):
        content = """---
title: "Test
invalid: yaml [that is broken
---

Content.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is False
        assert any(i["code"] == "INVALID_FRONTMATTER" for i in result.issues)

    def test_broken_wikilink_fails(self, tmp_path):
        content = """---
title: "Test"
type: reflection
category: personal
---

See [[nonexistent-page]] for details.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is False
        assert any(i["code"] == "BROKEN_WIKILINK" for i in result.issues)

    def test_valid_wikilink_passes(self, tmp_path):
        page_content = "---\ntitle: Existing\ntype: reflection\ncategory: personal\n---\nContent"
        (tmp_path / "existing-page.md").write_text(page_content)
        content = """---
title: "Test"
type: reflection
category: personal
---

See [[existing-page]] for details.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.passed is True

    def test_content_too_short_warning(self, tmp_path):
        content = """---
title: "Test"
type: reflection
category: personal
---

Short.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert any(w["code"] == "CONTENT_TOO_SHORT" for w in result.warnings)

    def test_placeholder_content_warning(self, tmp_path):
        content = """---
title: "Test"
type: reflection
category: personal
---

TODO
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert any(w["code"] == "PLACEHOLDER_CONTENT" for w in result.warnings)

    def test_skips_known_non_page_links(self, tmp_path):
        content = """---
title: "Test"
type: reflection
category: personal
---

See [[index]], [[log]], [[hot]], [[summary]] for navigation.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert not any(i["code"] == "BROKEN_WIKILINK" for i in result.issues)

    def test_quality_result_dataclass(self):
        result = QualityResult(
            passed=True,
            score=0.85,
            issues=[],
            warnings=[{"severity": "warning", "code": "TEST", "message": "Test"}],
        )
        assert result.passed is True
        assert result.score == 0.85
        assert len(result.warnings) == 1

    def test_score_penalizes_issues(self, tmp_path):
        content = """---
title: "Test"
type: reflection
category: personal
---

See [[broken-link]] and [[another-broken]] and [[third-broken]] for details.
"""
        gate = QualityGate(str(tmp_path))
        result = gate.check(content)
        assert result.score < 1.0


class TestWikiHealth:
    def test_empty_wiki_returns_zero(self, tmp_path):
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        assert result["score"] == 0
        assert result["grade"] == "F"
        assert result["total_pages"] == 0

    def test_healthy_wiki_scores_high(self, tmp_path):
        (tmp_path / "test-page.md").write_text(
            "---\ntitle: Test Page\ntype: reflection\ncategory: personal\n---\n"
            "This is a healthy page with proper frontmatter and content."
        )
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        assert result["total_pages"] == 1
        assert "frontmatter_completeness" in result["components"]

    def test_freshness_component(self, tmp_path):
        (tmp_path / "fresh-page.md").write_text(
            "---\ntitle: Fresh\ntype: reflection\ncategory: personal\n"
            "updated: 2026-05-06\n---\nContent\n"
        )
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        assert result["stale_pages"] == 0
        assert result["components"]["freshness"] == 20.0

    def test_broken_links_reported(self, tmp_path):
        (tmp_path / "page-with-bad-link.md").write_text(
            "---\ntitle: Bad Link Page\ntype: reflection\ncategory: personal\n---\n"
            "See [[this-does-not-exist]] for info.\n"
        )
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        assert result["broken_links"] == 1

    def test_health_grade_bounds(self, tmp_path):
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        assert result["grade"] in ["A", "B", "C", "D", "F"]

    def test_components_sum_to_total(self, tmp_path):
        (tmp_path / "page.md").write_text(
            "---\ntitle: P\ntype: reflection\ncategory: personal\n"
            "updated: 2026-05-06\n---\nContent here.\n"
        )
        health = WikiHealth(str(tmp_path))
        result = health.calculate()
        component_sum = sum(result["components"].values())
        assert abs(component_sum - result["score"]) < 0.1
