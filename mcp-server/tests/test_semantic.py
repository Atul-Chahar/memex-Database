"""Tests for semantic search module — embeddings, vector DB, and orchestration."""

import json
import math
import tempfile
from pathlib import Path

import pytest

from src.embeddings import EmbeddingsGenerator, _build_vocabulary, _freq_vector, _tokenize
from src.semantic_search import SemanticSearch
from src.vector_db import VectorDatabase, _cosine_similarity


class TestTokenize:
    def test_basic(self):
        tokens = _tokenize("hello world")
        assert "hello" in tokens
        assert "world" in tokens
        assert "hello_world" in tokens

    def test_punctuation_removal(self):
        tokens = _tokenize("hello, world! test-case.")
        assert all(not any(c in t for c in ",!.-") for t in tokens)

    def test_case_normalization(self):
        tokens = _tokenize("Hello WORLD")
        assert "hello" in tokens
        assert "world" in tokens

    def test_ngrams(self):
        tokens = _tokenize("the quick brown fox")
        assert "the_quick" in tokens
        assert "the_quick_brown" in tokens
        assert "the_quick_brown_fox" in tokens

    def test_short_words_filtered(self):
        tokens = _tokenize("a b c at in on")
        assert "a" not in tokens
        assert "b" not in tokens
        assert "at" not in tokens

    def test_numeric(self):
        tokens = _tokenize("model 2024 test 42")
        assert len([t for t in tokens if t.isdigit()]) == 0


class TestBuildVocabulary:
    def test_vocabulary_size(self):
        texts = ["hello world", "hello test", "world test", "another thing"]
        vocab = _build_vocabulary(texts)
        assert len(vocab) > 0
        assert len(vocab) <= 4096

    def test_token_indices(self):
        texts = ["hello world", "hello test"]
        vocab = _build_vocabulary(texts)
        assert "hello" in vocab
        assert isinstance(vocab["hello"], int)

    def test_empty_input(self):
        vocab = _build_vocabulary([])
        assert vocab == {}


class TestFreqVector:
    def test_vector_shape(self):
        texts = ["alpha beta gamma", "beta delta", "alpha gamma delta"]
        vocab = _build_vocabulary(texts)
        tokens = _tokenize("alpha beta")
        vec = _freq_vector(tokens, vocab)
        assert len(vec) == len(vocab)

    def test_vector_is_normalized(self):
        texts = ["alpha beta gamma", "beta delta", "alpha gamma delta"]
        vocab = _build_vocabulary(texts)
        tokens = _tokenize("alpha beta gamma")
        vec = _freq_vector(tokens, vocab)
        norm = math.sqrt(sum(v * v for v in vec))
        assert abs(norm - 1.0) < 1e-6

    def test_similar_texts_closer(self):
        texts = ["machine learning algorithms", "deep neural networks",
                 "recipe for chocolate cake", "baking instructions"]
        vocab = _build_vocabulary(texts)

        ml_tokens = _tokenize("deep neural networks")
        cake_tokens = _tokenize("recipe for chocolate cake")
        ml_vec = _freq_vector(ml_tokens, vocab)
        cake_vec = _freq_vector(cake_tokens, vocab)

        ml_similar = _tokenize("neural networks deep")
        query_vec = _freq_vector(ml_similar, vocab)

        sim_ml = _cosine_similarity(query_vec, ml_vec)
        sim_cake = _cosine_similarity(query_vec, cake_vec)
        assert sim_ml > sim_cake

    def test_empty_tokens(self):
        texts = ["hello world"]
        vocab = _build_vocabulary(texts)
        vec = _freq_vector([], vocab)
        assert all(v == 0.0 for v in vec)

    def test_oov_tokens(self):
        texts = ["hello world"]
        vocab = _build_vocabulary(texts)
        tokens = _tokenize("unknown token here")
        vec = _freq_vector(tokens, vocab)
        assert all(v == 0.0 for v in vec)


class TestCosineSimilarity:
    def test_identical(self):
        vec = [1.0, 2.0, 3.0]
        assert _cosine_similarity(vec, vec) == pytest.approx(1.0)

    def test_orthogonal(self):
        a = [1.0, 0.0, 0.0]
        b = [0.0, 1.0, 0.0]
        assert _cosine_similarity(a, b) == pytest.approx(0.0)

    def test_opposite(self):
        a = [1.0, 0.0]
        b = [-1.0, 0.0]
        assert _cosine_similarity(a, b) == pytest.approx(-1.0)

    def test_zero_vector(self):
        a = [0.0, 0.0, 0.0]
        b = [1.0, 2.0, 3.0]
        assert _cosine_similarity(a, b) == 0.0

    def test_both_zero(self):
        assert _cosine_similarity([0.0, 0.0], [0.0, 0.0]) == 0.0

    def test_different_lengths(self):
        with pytest.raises(Exception):
            _cosine_similarity([1.0, 2.0], [1.0])


class TestVectorDatabase:
    def test_insert_and_search(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db = VectorDatabase(db_path)
            db.insert("page-a", [1.0, 0.0, 0.0], {"path": "a.md"})
            db.insert("page-b", [0.0, 1.0, 0.0], {"path": "b.md"})
            db.insert("page-c", [0.0, 0.0, 1.0], {"path": "c.md"})

            results = db.search([1.0, 0.0, 0.0], limit=2)
            assert len(results) == 2
            assert results[0]["page_id"] == "page-a"
            assert results[0]["score"] == pytest.approx(1.0)
            assert results[0]["metadata"]["path"] == "a.md"
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_size(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db = VectorDatabase(db_path)
            assert db.size() == 0
            db.insert("a", [1.0, 0.0])
            assert db.size() == 1
            db.insert("b", [0.0, 1.0])
            assert db.size() == 2
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_update_existing(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db = VectorDatabase(db_path)
            db.insert("page-a", [1.0, 0.0], {"v": 1})
            db.insert("page-a", [0.0, 1.0], {"v": 2})
            assert db.size() == 1
            results = db.search([0.0, 1.0], limit=1)
            assert results[0]["score"] == pytest.approx(1.0)
            assert results[0]["metadata"]["v"] == 2
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_clear(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db = VectorDatabase(db_path)
            db.insert("a", [1.0, 0.0])
            db.insert("b", [0.0, 1.0])
            assert db.size() == 2
            db.clear()
            assert db.size() == 0
            results = db.search([1.0, 0.0])
            assert results == []
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_search_empty_db(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db = VectorDatabase(db_path)
            results = db.search([1.0, 0.0])
            assert results == []
        finally:
            Path(db_path).unlink(missing_ok=True)

    def test_persistence(self):
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
            db_path = tf.name
        try:
            db1 = VectorDatabase(db_path)
            db1.insert("page-x", [1.0, 2.0, 3.0], {"title": "X"})

            db2 = VectorDatabase(db_path)
            assert db2.size() == 1
            results = db2.search([0.5, 1.0, 1.5], limit=1)
            assert results[0]["page_id"] == "page-x"
        finally:
            Path(db_path).unlink(missing_ok=True)


class TestEmbeddingsGenerator:
    def test_generate_fallback(self):
        eg = EmbeddingsGenerator()
        # Build minimal vocab
        eg._use_fallback = True
        eg._vocab = _build_vocabulary(["hello world test"])
        vec = eg.generate("hello world")
        assert isinstance(vec, list)
        assert all(isinstance(v, float) for v in vec)

    def test_generate_batch_fallback(self):
        eg = EmbeddingsGenerator()
        eg._use_fallback = True
        eg._vocab = _build_vocabulary(["hello world", "test example", "another thing"])
        vecs = eg.generate_batch(["hello world", "test example"])
        assert len(vecs) == 2
        assert all(isinstance(v, float) for v in vecs[0])

    def test_build_fallback_vocab(self):
        eg = EmbeddingsGenerator()
        texts = ["hello world", "test content", "another example"]
        eg.build_fallback_vocab(texts)
        assert len(eg._vocab) > 0

    def test_dimension_fallback(self):
        eg = EmbeddingsGenerator()
        eg._use_fallback = True
        eg._vocab = _build_vocabulary(["hello", "world", "test"])
        assert eg.dimension == len(eg._vocab)


class TestSemanticSearch:
    @pytest.fixture
    def temp_wiki(self):
        with tempfile.TemporaryDirectory() as d:
            wiki_root = Path(d) / "wiki"
            wiki_root.mkdir()
            obsidian_dir = wiki_root / ".obsidian"
            obsidian_dir.mkdir()
            (wiki_root / "meta").mkdir()

            index = wiki_root / "meta" / "index.md"
            index.write_text("""---
title: Index
type: index
category: system
tags: []
status: final
---
# Wiki Index

- [[projects-foo]]
- [[personal-bar]]
""")
            (wiki_root / "meta" / "log.md").write_text("")

            proj_dir = wiki_root / "projects"
            proj_dir.mkdir()
            (proj_dir / "foo.md").write_text("""---
title: "Foo Project"
type: project
category: project
tags: [domain:ml, topic:agents]
status: in-progress
---
# Foo Project

Building an autonomous agent framework.
""")

            pers_dir = wiki_root / "personal"
            pers_dir.mkdir()
            (pers_dir / "bar.md").write_text("""---
title: "Bar Journal"
type: journal
category: personal
tags: [domain:personal]
status: draft
---
# Bar Journal

Today I went hiking.
""")

            yield wiki_root

    @pytest.fixture
    def ss(self, temp_wiki):
        db_path = str(temp_wiki / ".obsidian" / "vectors.json")
        return SemanticSearch(str(temp_wiki), db_path=db_path)

    def test_index_wiki(self, ss, temp_wiki):
        result = ss.index_wiki()
        assert result["pages_indexed"] >= 2
        assert ss.vector_db.size() >= 2

    def test_search_after_index(self, ss):
        ss.index_wiki()
        results = ss.search("autonomous agent", limit=5)
        assert len(results) > 0
        assert any("project" in r.get("type", "") for r in results)

    def test_search_returns_ranked_results(self, ss):
        ss.index_wiki()
        results = ss.search("hiking", limit=5)
        assert len(results) > 0
        scores = [r["score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_search_empty_wiki(self, temp_wiki):
        (temp_wiki / "projects" / "foo.md").unlink()
        (temp_wiki / "personal" / "bar.md").unlink()
        (temp_wiki / "meta" / "index.md").unlink()
        (temp_wiki / "meta" / "log.md").unlink()
        ss = SemanticSearch(str(temp_wiki),
                            db_path=str(temp_wiki / ".obsidian" / "vectors.json"))
        result = ss.index_wiki()
        assert result["pages_indexed"] == 0

    def test_hybrid_search(self, ss):
        ss.index_wiki()
        results = ss.hybrid_search("hiking", limit=5)
        assert len(results) > 0
        for r in results:
            assert "page_id" in r
            assert "score" in r
            assert "path" in r

    def test_to_markdown(self, ss):
        ss.index_wiki()
        results = ss.search("autonomous agent", limit=1)
        md = ss.to_markdown(results)
        assert "## Semantic Search Results" in md
        assert "### 1." in md

    def test_to_markdown_empty(self, ss):
        md = ss.to_markdown([])
        assert "No results found" in md

    def test_to_json(self, ss):
        ss.index_wiki()
        results = ss.search("hiking", limit=2)
        js = ss.to_json(results)
        parsed = json.loads(js)
        assert isinstance(parsed, list)
        assert len(parsed) <= 2
