"""Tests for search endpoints."""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def search_config(wiki_path):
    return {"wiki_path": wiki_path, "port": 8080}


@pytest.fixture
def search_client(search_config, mock_api_key):
    with patch("memex_api.routers.search.load_config", return_value=search_config):
        from memex_api.main import app
        from fastapi.testclient import TestClient
        with TestClient(app) as c:
            yield c


class TestKeywordSearch:
    def test_keyword_search_returns_results(self, search_client, auth_headers):
        response = search_client.get("/api/v1/search?q=test", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "meta" in data
        assert data["meta"]["method"] == "keyword"
        assert data["meta"]["query"] == "test"

    def test_keyword_search_respects_limit(self, search_client, auth_headers):
        response = search_client.get("/api/v1/search?q=test&limit=5", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 5

    def test_keyword_search_max_limit_50(self, search_client, auth_headers):
        response = search_client.get("/api/v1/search?q=test&limit=500", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 50


class TestSemanticSearch:
    def test_semantic_search_returns_results(self, search_client, auth_headers):
        with patch("memex_api.routers.search.SemanticSearch") as mock_ss_class:
            mock_ss = MagicMock()
            mock_ss.search.return_value = [
                {"page_id": "test-page", "title": "Test", "text": "test content", "score": 0.95}
            ]
            mock_ss_class.return_value = mock_ss

            response = search_client.get("/api/v1/search/semantic?q=test", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["meta"]["method"] == "semantic"
            assert "data" in data

    def test_semantic_search_graceful_error(self, search_client, auth_headers):
        with patch("memex_api.routers.search.SemanticSearch") as mock_ss_class:
            mock_ss = MagicMock()
            mock_ss.search.side_effect = Exception("Redis not available")
            mock_ss_class.return_value = mock_ss

            response = search_client.get("/api/v1/search/semantic?q=test", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"] == []
            assert "error" in data["meta"]


class TestHybridSearch:
    def test_hybrid_search_combines_results(self, search_client, auth_headers):
        with patch("memex_api.routers.search.Wiki") as mock_wiki_class, \
             patch("memex_api.routers.search.SemanticSearch") as mock_ss_class:

            mock_wiki = MagicMock()
            mock_wiki.search.return_value = [
                {"path": "test-page", "title": "Test Page", "preview": "test snippet"}
            ]
            mock_wiki_class.return_value = mock_wiki

            mock_ss = MagicMock()
            mock_ss.search.return_value = [
                {"page_id": "test-page", "title": "Test Page", "text": "test content", "score": 0.9}
            ]
            mock_ss_class.return_value = mock_ss

            response = search_client.get("/api/v1/search/hybrid?q=test", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["meta"]["method"] == "hybrid"
            assert data["meta"]["keyword_weight"] == 0.4
            assert data["meta"]["semantic_weight"] == 0.6

    def test_hybrid_search_falls_back_to_keyword(self, search_client, auth_headers):
        with patch("memex_api.routers.search.Wiki") as mock_wiki_class, \
             patch("memex_api.routers.search.SemanticSearch") as mock_ss_class:

            mock_wiki = MagicMock()
            mock_wiki.search.return_value = [
                {"path": "test-page", "title": "Test Page", "preview": "test snippet"}
            ]
            mock_wiki_class.return_value = mock_wiki

            mock_ss = MagicMock()
            mock_ss.search.side_effect = Exception("Vector store unavailable")
            mock_ss_class.return_value = mock_ss

            response = search_client.get("/api/v1/search/hybrid?q=test", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"]


class TestIndexRebuild:
    def test_rebuild_index_starts_background_job(self, search_client, auth_headers):
        with patch("memex_api.routers.search.SemanticSearch") as mock_ss_class:
            mock_ss = MagicMock()
            mock_ss_class.return_value = mock_ss

            response = search_client.post("/api/v1/search/index/rebuild", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"]["status"] == "indexing"
            assert "started_at" in data["data"]