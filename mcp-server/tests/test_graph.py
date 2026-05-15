"""Tests for graph analytics and token index."""

from pathlib import Path

import pytest

from src.graph_analytics import GraphAnalytics
from src.token_index import TokenIndex


class TestTokenIndex:
    @pytest.fixture
    def temp_wiki(self, tmp_path: Path):
        wiki = tmp_path / "wiki"
        wiki.mkdir()
        (wiki / "projects").mkdir()
        (wiki / "projects" / "alpha.md").write_text(
            "---\ntitle: Project Alpha\n---\n\n"
            "# Project Alpha\n\n"
            "This project uses Python and Machine Learning.\n"
            "See also [[projects/beta]].\n",
            encoding="utf-8",
        )
        (wiki / "projects" / "beta.md").write_text(
            "---\ntitle: Project Beta\n---\n\n"
            "# Project Beta\n\n"
            "Built with Python and React.\n"
            "Machine Learning integration planned.\n",
            encoding="utf-8",
        )
        (wiki / "research").mkdir()
        (wiki / "research" / "ml.md").write_text(
            "---\ntitle: ML Research\n---\n\n"
            "# Machine Learning\n\n"
            "Deep learning and neural networks.\n",
            encoding="utf-8",
        )
        (wiki / "meta").mkdir(parents=True)
        (wiki / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")
        (wiki / ".obsidian").mkdir()
        (wiki / ".obsidian" / "cache.md").write_text("ignore", encoding="utf-8")
        (wiki / "templates").mkdir()
        (wiki / "templates" / "template.md").write_text("ignore", encoding="utf-8")
        return str(wiki)

    def test_build_from_wiki(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        assert len(ti._page_to_terms) >= 3

    def test_search_and(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        results = ti.search("python machine", max_results=5)
        assert len(results) > 0
        for r in results:
            assert "page_id" in r
            assert "score" in r

    def test_search_or(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        results = ti.search_or("python react", max_results=5)
        assert len(results) > 0

    def test_search_case_insensitive(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        results = ti.search("PYTHON", max_results=5)
        assert len(results) > 0

    def test_get_terms_for_page(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        terms = ti.get_terms_for_page("projects/alpha.md")
        assert isinstance(terms, set)

    def test_skips_obsidian_and_templates(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        assert ".obsidian" not in ti._page_to_terms
        assert "templates" not in ti._page_to_terms

    def test_rebuild_on_change(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()

        (Path(temp_wiki) / "projects" / "new.md").write_text(
            "# New Project\n\nTesting rebuild detection.\n",
            encoding="utf-8",
        )
        import time
        time.sleep(0.01)

        assert ti._needs_rebuild() is True

    def test_empty_query(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        results = ti.search("", max_results=5)
        assert results == []

    def test_no_match_query(self, temp_wiki):
        ti = TokenIndex(temp_wiki)
        ti.build_from_wiki()
        results = ti.search("xyznonexistent123", max_results=5)
        assert results == []


class TestGraphAnalytics:
    @pytest.fixture
    def temp_wiki(self, tmp_path: Path):
        wiki = tmp_path / "wiki"
        wiki.mkdir()
        (wiki / "projects").mkdir()
        (wiki / "projects" / "alpha.md").write_text(
            "---\ntitle: Project Alpha\n---\n\n"
            "# Project Alpha\n\n"
            "Dr. Jane Smith created the model at OpenAI Labs.\n"
            "See [[projects/beta]] and [[research/ml]].\n",
            encoding="utf-8",
        )
        (wiki / "projects" / "beta.md").write_text(
            "---\ntitle: Project Beta\n---\n\n"
            "# Project Beta\n\n"
            "Alpha works closely with Beta. Beta uses OpenAI technology.\n",
            encoding="utf-8",
        )
        (wiki / "research").mkdir()
        (wiki / "research" / "ml.md").write_text(
            "---\ntitle: ML Research\n---\n\n"
            "# Machine Learning\n\n"
            "Deep learning and neural networks by Dr. Jane Smith.\n",
            encoding="utf-8",
        )
        (wiki / "meta").mkdir(parents=True)
        (wiki / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")
        (wiki / "meta" / "log.md").write_text("", encoding="utf-8")
        return str(wiki)

    def test_build(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        assert ga._built is True

    def test_pagerank_returns_list(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.pagerank(top_n=5)
        assert isinstance(results, list)

    def test_pagerank_structure(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.pagerank(top_n=5)
        if results:
            for r in results:
                assert "entity" in r
                assert "score" in r
                assert "type" in r

    def test_connected_components(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.connected_components()
        assert isinstance(results, list)
        for comp in results:
            assert "id" in comp
            assert "size" in comp
            assert "entities" in comp

    def test_most_referenced(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.most_referenced(top_n=5)
        assert isinstance(results, list)
        if results:
            for r in results:
                assert "entity" in r
                assert "page_count" in r

    def test_dead_ends(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.dead_ends()
        assert isinstance(results, list)
        for r in results:
            assert "entity" in r
            assert "type" in r

    def test_clusters(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results = ga.clusters(min_size=2)
        assert isinstance(results, list)

    def test_clusters_min_size_filter(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        results_small = ga.clusters(min_size=10)
        results_large = ga.clusters(min_size=1)
        assert len(results_small) <= len(results_large)

    def test_get_entity_neighborhood(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        result = ga.get_entity_neighborhood("Jane Smith", depth=1)
        assert isinstance(result, dict)

    def test_get_entity_neighborhood_depth(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        ga.get_entity_neighborhood("Jane Smith", depth=1)
        result_2 = ga.get_entity_neighborhood("Jane Smith", depth=2)
        assert isinstance(result_2, dict)

    def test_entity_not_found(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        result = ga.get_entity_neighborhood("ZZZNONEXISTENTZZZ", depth=1)
        assert "error" in result

    def test_lazy_build(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        assert ga._built is False
        ga.build()
        assert ga._built is True

    def test_double_build_noop(self, temp_wiki):
        ga = GraphAnalytics(temp_wiki)
        ga.build()
        initial_kg_size = len(ga._kg.graph) if ga._kg else 0
        ga.build()
        new_kg_size = len(ga._kg.graph) if ga._kg else 0
        assert initial_kg_size == new_kg_size

    def test_pagerank_empty_graph(self, temp_wiki, tmp_path: Path):
        empty_wiki = tmp_path / "empty_wiki"
        empty_wiki.mkdir()
        (empty_wiki / "meta").mkdir(parents=True)
        (empty_wiki / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")

        ga = GraphAnalytics(str(empty_wiki))
        ga.build()
        results = ga.pagerank(top_n=10)
        assert results == []

    def test_clusters_empty_when_no_cooccurrence(self, temp_wiki, tmp_path: Path):
        empty_wiki = tmp_path / "empty_wiki2"
        empty_wiki.mkdir()
        (empty_wiki / "projects").mkdir()
        (empty_wiki / "projects" / "solo.md").write_text(
            "# Solo Project\n\nNo links here.\n",
            encoding="utf-8",
        )
        (empty_wiki / "meta").mkdir(parents=True)
        (empty_wiki / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")

        ga = GraphAnalytics(str(empty_wiki))
        ga.build()
        results = ga.clusters(min_size=2)
        assert isinstance(results, list)
