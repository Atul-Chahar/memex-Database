"""Tests for contradiction detection and concept distillation."""

import pytest
from pathlib import Path


class TestContradictionDetector:
    def test_sentiment_conflict_detection(self, tmp_path):
        from src.contradiction import ContradictionDetector

        p1 = tmp_path / "page-a.md"
        p1.write_text("Project Alpha is great. The team is productive and effective.")

        p2 = tmp_path / "page-b.md"
        p2.write_text("Project Alpha is terrible. The team is unproductive and ineffective.")

        detector = ContradictionDetector(str(tmp_path))
        result = detector.scan()

        assert result["total_pages_scanned"] == 2
        assert result["contradictions_found"] >= 1

    def test_no_conflict_on_unrelated_pages(self, tmp_path):
        from src.contradiction import ContradictionDetector

        p1 = tmp_path / "cats.md"
        p1.write_text("Cats are wonderful pets. They are independent and clean.")

        p2 = tmp_path / "dogs.md"
        p2.write_text("Dogs are loyal companions. They are energetic and friendly.")

        detector = ContradictionDetector(str(tmp_path))
        result = detector.scan()

        assert result["total_pages_scanned"] == 2
        assert result["contradictions_found"] == 0

    def test_date_conflict_detection(self, tmp_path):
        from src.contradiction import ContradictionDetector

        p1 = tmp_path / "launch.md"
        p1.write_text("Project Launch deadline: 2026-01-01")

        p2 = tmp_path / "schedule.md"
        p2.write_text("Project Launch deadline: 2026-01-15")

        detector = ContradictionDetector(str(tmp_path))
        result = detector.scan()

        assert result["total_pages_scanned"] == 2
        assert result["contradictions_found"] >= 1
        assert any(c["type"] == "date_conflict" for c in result["contradictions"])

    def test_skips_templates_and_raw_sources(self):
        import tempfile
        from pathlib import Path
        from src.contradiction import ContradictionDetector

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "templates").mkdir()
            (tmp_path / "templates" / "page.md").write_text("Template page")
            (tmp_path / "_raw-sources").mkdir()
            (tmp_path / "_raw-sources" / "source.md").write_text("Raw source")

            p1 = tmp_path / "real.md"
            p1.write_text("This is a real page with a Project Alpha that is good.")

            detector = ContradictionDetector(str(tmp_path))
            result = detector.scan()

            assert result["total_pages_scanned"] == 1

    def test_entity_extraction(self, tmp_path):
        from src.contradiction import ContradictionDetector

        p1 = tmp_path / "test.md"
        p1.write_text(
            "Machine Learning is a subset of Artificial Intelligence. "
            "Deep Learning uses neural networks."
        )

        detector = ContradictionDetector(str(tmp_path))
        result = detector.scan()

        assert result["total_entities_found"] >= 1


class TestConceptDistiller:
    def test_entity_extraction_from_content(self, tmp_path):
        from src.concept_distillation import ConceptDistiller

        p = tmp_path / "test.md"
        p.write_text(
            "Machine Learning is a subset of Artificial Intelligence. "
            "Deep Learning uses neural networks."
        )

        distiller = ConceptDistiller(str(tmp_path))
        entities = distiller._extract_entities(p.read_text())

        assert len(entities) >= 1

    def test_is_meaningful_entity(self, tmp_path):
        from src.concept_distillation import ConceptDistiller

        distiller = ConceptDistiller(str(tmp_path))

        assert distiller._is_meaningful_entity("Machine Learning") is True
        assert distiller._is_meaningful_entity("The") is False
        assert distiller._is_meaningful_entity("AI") is False

    def test_finds_clusters(self, tmp_path):
        from src.concept_distillation import ConceptDistiller

        p1 = tmp_path / "ml.md"
        p1.write_text(
            "Machine Learning involves Neural Networks and Deep Learning. "
            "It uses Training Data and Algorithms."
        )

        p2 = tmp_path / "dl.md"
        p2.write_text(
            "Deep Learning is part of Machine Learning. "
            "Neural Networks power Deep Learning systems."
        )

        distiller = ConceptDistiller(str(tmp_path))
        result = distiller.scan()

        assert result["total_pages_scanned"] == 2
        assert result["unique_entities"] >= 1

    def test_empty_wiki(self, tmp_path):
        from src.concept_distillation import ConceptDistiller

        distiller = ConceptDistiller(str(tmp_path))
        result = distiller.scan()

        assert result["total_pages_scanned"] == 0
        assert result["page_suggestions"] == []

    def test_category_inference(self, tmp_path):
        from src.concept_distillation import ConceptDistiller

        distiller = ConceptDistiller(str(tmp_path))

        assert distiller._infer_category(["Hypothesis", "Theory", "Experiment"]) == "research"
        assert distiller._infer_category(["Revenue", "Customer", "Growth"]) == "business"
        assert distiller._infer_category(["Book", "Chapter", "Notes"]) == "learning"

    def test_skips_templates(self):
        import tempfile
        from pathlib import Path
        from src.concept_distillation import ConceptDistiller

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "templates").mkdir()
            (tmp_path / "templates" / "template.md").write_text("Template content")

            p = tmp_path / "real.md"
            p.write_text("Machine Learning and Neural Networks are important topics.")

            distiller = ConceptDistiller(str(tmp_path))
            result = distiller.scan()

            assert result["total_pages_scanned"] == 1