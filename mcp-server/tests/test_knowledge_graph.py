"""Tests for entity extraction, relationship extraction, and knowledge graph."""

from pathlib import Path

import pytest

from src.entities import EntityExtractor
from src.knowledge_graph import KnowledgeGraph
from src.relationships import RelationshipExtractor


class TestEntityExtractor:
    def test_extract_wikilinks(self):
        ext = EntityExtractor()
        content = "See [[research/papers/transformer]] and [[books/deep-work]]."
        entities = ext.extract(content, "test-page")

        wikilink_entities = [e for e in entities if e.type in ("wikilink", "concept")]
        assert len(wikilink_entities) >= 2
        names = {e.name for e in wikilink_entities}
        assert "research/papers/transformer" in names or any("transformer" in n for n in names)

    def test_extract_hashtags(self):
        ext = EntityExtractor()
        content = "Working on #machinelearning and #agents today."
        entities = ext.extract(content, "test-page")

        hashtag_entities = [e for e in entities if e.type == "hashtag"]
        assert len(hashtag_entities) >= 1

    def test_extract_urls(self):
        ext = EntityExtractor()
        content = "Check https://example.com for details."
        entities = ext.extract(content, "test-page")

        url_entities = [e for e in entities if e.type == "url"]
        assert len(url_entities) >= 1
        assert any("example.com" in e.name for e in url_entities)

    def test_extract_dates(self):
        ext = EntityExtractor()
        content = "The meeting is on 2026-04-30 and January 15, 2026."
        entities = ext.extract(content, "test-page")

        date_entities = [e for e in entities if e.type == "date"]
        assert len(date_entities) >= 1

    def test_extract_person(self):
        ext = EntityExtractor()
        content = "Dr. Jane Smith presented the findings. Mr. John Doe agreed."
        entities = ext.extract(content, "test-page")

        person_entities = [e for e in entities if e.type == "person"]
        assert len(person_entities) >= 1

    def test_classify_entity(self):
        ext = EntityExtractor()
        assert ext.classify_entity("2026-04-30") == "date"
        assert ext.classify_entity("example.com") == "url"
        assert ext.classify_entity("OpenAI Inc") == "organization"

    def test_mentions_counted(self):
        ext = EntityExtractor()
        content = "[[test-link]] and again [[test-link]] and [[test-link]]."
        entities = ext.extract(content, "test-page")

        link_entities = [e for e in entities if "test-link" in e.name]
        assert len(link_entities) >= 1
        assert link_entities[0].mentions >= 2

    def test_sorted_by_mentions(self):
        ext = EntityExtractor()
        content = "[[rare]] [[common]] [[common]] [[common]] [[medium]] [[medium]]."
        entities = ext.extract(content, "test-page")

        mentions = [e.mentions for e in entities]
        assert mentions == sorted(mentions, reverse=True)

    def test_empty_content(self):
        ext = EntityExtractor()
        entities = ext.extract("", "test-page")
        assert entities == []

    def test_frontmatter_stripped(self):
        ext = EntityExtractor()
        content = "---\ntitle: Test\ntags: [foo]\n---\n\nBody with [[link]]."
        entities = ext.extract(content, "test-page")
        names = [e.name for e in entities]
        assert "link" in names or any("link" in n for n in names)


class TestRelationshipExtractor:
    def test_extract_works_for(self):
        ext = RelationshipExtractor()
        entities = ["Alice", "AcmeCorp"]
        content = "Alice works at AcmeCorp as an engineer."
        rels = ext.extract(content, "test-page", entities)

        works_for = [r for r in rels if r.type == "works_for"]
        assert len(works_for) >= 1

    def test_extract_located_in(self):
        ext = RelationshipExtractor()
        entities = ["Office", "Berlin"]
        content = "The Office is located in Berlin."
        rels = ext.extract(content, "test-page", entities)

        located = [r for r in rels if r.type == "located_in"]
        assert len(located) >= 1

    def test_extract_created(self):
        ext = RelationshipExtractor()
        entities = ["Alice", "ProjectX"]
        content = "Alice created ProjectX last year."
        rels = ext.extract(content, "test-page", entities)

        created = [r for r in rels if r.type == "created"]
        assert len(created) >= 1

    def test_no_entities_no_rels(self):
        ext = RelationshipExtractor()
        rels = ext.extract("Some text here.", "test-page", [])
        assert rels == []

    def test_confidence_capped(self):
        ext = RelationshipExtractor()
        entities = ["Alice", "AcmeCorp"]
        content = "Alice works at AcmeCorp."
        rels = ext.extract(content, "test-page", entities)

        for r in rels:
            assert r.confidence <= 1.0

    def test_sorted_by_confidence(self):
        ext = RelationshipExtractor()
        entities = ["Alpha", "Beta", "Gamma"]
        content = "Alpha works at Beta. Gamma is part of Alpha."
        rels = ext.extract(content, "test-page", entities)

        confs = [r.confidence for r in rels]
        assert confs == sorted(confs, reverse=True)


class TestKnowledgeGraph:
    @pytest.fixture
    def temp_wiki(self, tmp_path: Path):
        wiki = tmp_path / "wiki"
        wiki.mkdir()
        (wiki / "research").mkdir()
        (wiki / "research" / "ai.md").write_text(
            "---\ntitle: AI Research\ntype: project\ncategory: project\n"
            "tags: [topic:ai]\nstatus: in-progress\nupdated: 2026-04-30\n---\n\n"
            "# AI Research\n\nDr. Jane Smith created the model at OpenAI Labs.\n"
            "See [[research/transformers]] for details.\n",
            encoding="utf-8",
        )
        (wiki / "research" / "transformers.md").write_text(
            "---\ntitle: Transformers\ntype: paper-note\ncategory: research\n"
            "tags: [topic:nlp]\nstatus: final\nupdated: 2026-04-28\n---\n\n"
            "# Transformers\n\nThe transformer architecture uses attention.\n",
            encoding="utf-8",
        )
        (wiki / "meta").mkdir(parents=True)
        (wiki / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")
        (wiki / "meta" / "log.md").write_text("", encoding="utf-8")
        return str(wiki)

    def test_build_from_wiki(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        stats = kg.build_from_wiki(wiki)

        assert stats["total_entities"] > 0
        assert kg._built is True

    def test_query_entity(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        kg.build_from_wiki(wiki)

        result = kg.query("OpenAI Labs")
        if "error" not in result:
            assert "name" in result
            assert "type" in result

    def test_query_nonexistent_entity(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        kg.build_from_wiki(wiki)

        result = kg.query("ZZZZNONEXISTENTZZZZ")
        assert "error" in result

    def test_find_path(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        kg.build_from_wiki(wiki)

        path = kg.find_path("transformers", "ai")
        assert isinstance(path, list)

    def test_get_entity_network(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        kg.build_from_wiki(wiki)

        first_entity = next(iter(kg.graph.keys())) if kg.graph else None
        if first_entity:
            result = kg.get_entity_network(kg.graph[first_entity]["name"], depth=1)
            assert "nodes" in result
            assert "edges" in result

    def test_get_stats(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        stats = kg.build_from_wiki(wiki)

        assert "total_entities" in stats
        assert "entity_types" in stats
        assert "total_relationships" in stats
        assert "pages_indexed" in stats

    def test_ensure_built(self, temp_wiki):
        from src.wiki import Wiki

        wiki = Wiki(temp_wiki)
        kg = KnowledgeGraph()
        assert kg._built is False

        kg._ensure_built(wiki)
        assert kg._built is True

    def test_add_page(self):
        kg = KnowledgeGraph()
        content = "Alice works at AcmeCorp. [[some-link]] here."
        kg.add_page(content, "test-page")

        assert len(kg.graph) > 0

    def test_reverse_rel_type(self):
        kg = KnowledgeGraph()
        assert kg._reverse_rel_type("works_for") == "employs"
        assert kg._reverse_rel_type("created") == "created_by"
        assert kg._reverse_rel_type("unknown_type") == "related_to"
