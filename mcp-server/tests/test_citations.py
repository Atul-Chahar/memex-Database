"""Tests for citation system."""


from src.citation_graph import CitationGraph
from src.citation_validator import CitationValidator
from src.citations import Citation, CitationExtractor


class TestCitationExtractor:
    def test_extract_wikilinks(self):
        extractor = CitationExtractor()
        content = (
            "See [[research/papers/attention]] for background "
            "and [[books/deep-work]] for focus."
        )
        citations = extractor.extract_citations(content, "test-page")

        assert len(citations) >= 2
        source_ids = {c.source_id for c in citations}
        assert "research/papers/attention" in source_ids
        assert "books/deep-work" in source_ids

    def test_extract_source_lines(self):
        extractor = CitationExtractor()
        content = "This matches known results. Source: Smith et al. 2023"
        citations = extractor.extract_citations(content, "test-page")

        assert len(citations) >= 1
        assert any("Smith" in c.source_id for c in citations)

    def test_extract_markdown_links(self):
        extractor = CitationExtractor()
        content = "See [official docs](https://example.com/docs) for details."
        citations = extractor.extract_citations(content, "test-page")

        web_citations = [c for c in citations if c.source_type == "web"]
        assert len(web_citations) >= 1
        assert any("example.com" in c.source_id for c in web_citations)

    def test_filters_index_links(self):
        extractor = CitationExtractor()
        content = "Navigate: [[index]], [[meta/index]], [[log]], [[hot]]"
        citations = extractor.extract_citations(content, "test-page")

        assert len(citations) == 0

    def test_source_type_detection(self):
        extractor = CitationExtractor()
        assert extractor._detect_source_type("paper-transformer") == "paper"
        assert extractor._detect_source_type("book-deep-work") == "book"
        assert extractor._detect_source_type("https://example.com") == "web"
        assert extractor._detect_source_type("research/papers/2024/bert") == "paper"
        assert extractor._detect_source_type("people/atul") == "person"
        assert extractor._detect_source_type("unknown-stuff") == "wiki"

    def test_confidence_scoring(self):
        extractor = CitationExtractor()
        high = extractor._calculate_confidence("Source: [[paper-x]] as stated")
        low = extractor._calculate_confidence("some random [[link]] here")
        assert high > low

    def test_line_numbers_tracked(self):
        extractor = CitationExtractor()
        content = "Line one.\nLine two with [[ref]].\nLine three."
        citations = extractor.extract_citations(content, "test-page")

        assert len(citations) == 1
        assert citations[0].line_number == 2


class TestCitationValidator:
    def test_validate_valid_citation(self, tmp_path):
        (tmp_path / "books").mkdir()
        (tmp_path / "books" / "deep-work.md").write_text("# Deep Work")

        validator = CitationValidator(str(tmp_path))
        citation = Citation(
            claim="See Deep Work",
            source_id="books/deep-work",
            source_type="book",
            confidence=0.9,
            page_id="test-page",
            line_number=1,
        )
        result = validator.validate_citation(citation)
        assert result["valid"] is True
        assert result["source_exists"] is True

    def test_validate_missing_source(self, tmp_path):
        validator = CitationValidator(str(tmp_path))
        citation = Citation(
            claim="See Ghost Book",
            source_id="books/ghost-book",
            source_type="book",
            confidence=0.9,
            page_id="test-page",
            line_number=1,
        )
        result = validator.validate_citation(citation)
        assert result["valid"] is False
        assert result["source_exists"] is False

    def test_validate_low_confidence(self, tmp_path):
        validator = CitationValidator(str(tmp_path))
        citation = Citation(
            claim="Something vague",
            source_id="some/page",
            source_type="wiki",
            confidence=0.1,
            page_id="test-page",
            line_number=1,
        )
        result = validator.validate_citation(citation)
        assert result["valid"] is False
        assert any("Low confidence" in i for i in result["issues"])

    def test_validate_web_passes_always(self, tmp_path):
        validator = CitationValidator(str(tmp_path))
        citation = Citation(
            claim="See docs",
            source_id="https://example.com/docs",
            source_type="web",
            confidence=0.7,
            page_id="test-page",
            line_number=1,
        )
        result = validator.validate_citation(citation)
        assert result["source_exists"] is True

    def test_get_citation_stats(self, tmp_path):
        (tmp_path / "research").mkdir()
        page = tmp_path / "research" / "test.md"
        page.write_text("See [[books/deep-work]]. Source: external ref.")

        stats = CitationValidator(str(tmp_path)).get_citation_stats()
        assert "total" in stats
        assert "valid" in stats
        assert "invalid" in stats
        assert "health" in stats


class TestCitationGraph:
    def test_add_and_retrieve_citations(self):
        graph = CitationGraph()
        citation = Citation(
            claim="Referenced paper",
            source_id="research/paper-x",
            source_type="paper",
            confidence=0.9,
            page_id="my-page",
            line_number=3,
        )
        graph.add_citation(citation)

        result = graph.get_page_citations("my-page")
        assert result["reference_count"] == 1
        assert result["cited_by_count"] == 0
        assert len(result["references_from"]) == 1
        assert result["references_from"][0]["target"] == "research/paper-x"

    def test_bidirectional_tracking(self):
        graph = CitationGraph()
        graph.add_citation(Citation(
            claim="A cites B",
            source_id="page-b",
            source_type="wiki",
            confidence=0.9,
            page_id="page-a",
            line_number=1,
        ))

        a = graph.get_page_citations("page-a")
        b = graph.get_page_citations("page-b")
        assert a["reference_count"] == 1
        assert b["cited_by_count"] == 1
        assert b["referenced_by"][0]["source"] == "page-a"

    def test_missing_citations(self):
        graph = CitationGraph()
        graph.nodes["orphan-page"] = {"type": "page", "citation_count": 0, "cited_by": []}
        graph.nodes["healthy-page"] = {"type": "page", "citation_count": 5, "cited_by": []}

        missing = graph.find_missing_citations()
        assert len(missing) == 1
        assert missing[0]["page_id"] == "orphan-page"

    def test_citation_network_depth(self):
        graph = CitationGraph()
        graph.add_citation(Citation(
            claim="A cites B",
            source_id="page-b", source_type="wiki",
            confidence=0.9, page_id="page-a", line_number=1,
        ))
        graph.add_citation(Citation(
            claim="B cites C",
            source_id="page-c", source_type="wiki",
            confidence=0.9, page_id="page-b", line_number=1,
        ))

        network = graph.get_citation_network("page-a", depth=2)
        assert len(network["nodes"]) == 3
        assert len(network["edges"]) == 2
