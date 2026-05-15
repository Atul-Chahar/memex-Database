"""Tests for knowledge graph endpoints."""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def graph_config(wiki_path):
    return {"wiki_path": wiki_path, "port": 8080}


@pytest.fixture
def graph_client(graph_config, mock_api_key):
    with patch("memex_api.routers.graph.load_config", return_value=graph_config):
        from memex_api.main import app
        from fastapi.testclient import TestClient
        with TestClient(app) as c:
            yield c


class TestGraphStats:
    def test_graph_stats_returns_entity_counts(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {}
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert "data" in data
            assert "total_entities" in data["data"]
            assert "pages_indexed" in data["data"]


class TestEntities:
    def test_list_entities_returns_paginated_list(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_node = {
                "name": "test-entity",
                "type": "concept",
                "frequency": 5,
                "pages": {"test-page"},
                "connections": {"other-entity": {"type": "related"}},
            }
            mock_kg = MagicMock()
            mock_kg.graph = {"test-entity": mock_node}
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/entities", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"][0]["name"] == "test-entity"
            assert data["data"][0]["type"] == "concept"

    def test_list_entities_filter_by_type(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {
                "person-entity": {"name": "Alice", "type": "person", "frequency": 2, "pages": set(), "connections": {}},
                "concept-entity": {"name": "AI", "type": "concept", "frequency": 3, "pages": set(), "connections": {}},
            }
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/entities?type=person", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert all(e["type"] == "person" for e in data["data"])


class TestEntityDetails:
    def test_get_entity_returns_404_when_not_found(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {}
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/entities/nonexistent-entity", headers=auth_headers)
            assert response.status_code == 404

    def test_get_entity_returns_entity_details(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {
                "alice": {
                    "name": "Alice",
                    "type": "person",
                    "frequency": 3,
                    "pages": {"alice-bio", "project-x"},
                    "connections": {"bob": {"type": "colleague"}},
                }
            }
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/entities/Alice", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"]["name"] == "Alice"
            assert data["data"]["type"] == "person"
            assert len(data["data"]["connections"]) > 0


class TestEntityNetwork:
    def test_get_entity_network_returns_nodes_and_edges(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {
                "alice": {
                    "name": "Alice",
                    "type": "person",
                    "pages": set(),
                    "connections": {
                        "bob": {"type": "colleague"},
                        "project-x": {"type": "works-on"},
                    },
                },
                "bob": {"name": "Bob", "type": "person", "pages": set(), "connections": {}},
                "project-x": {"name": "Project X", "type": "project", "pages": set(), "connections": {}},
            }
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/entities/Alice/network?depth=1", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"]["center"] == "Alice"
            assert len(data["data"]["nodes"]) > 0
            assert len(data["data"]["edges"]) > 0


class TestPathFinding:
    def test_path_between_entities(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {
                "alice": {
                    "name": "Alice",
                    "type": "person",
                    "pages": set(),
                    "connections": {"bob": {"type": "colleague"}},
                },
                "bob": {
                    "name": "Bob",
                    "type": "person",
                    "pages": set(),
                    "connections": {"carol": {"type": "colleague"}},
                },
                "carol": {
                    "name": "Carol",
                    "type": "person",
                    "pages": set(),
                    "connections": {},
                },
            }
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/path?source=Alice&target=Carol", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert "path" in data["data"]
            assert len(data["data"]["path"]) > 0

    def test_path_not_found_returns_404(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.KnowledgeGraph") as mock_kg_class, \
             patch("memex_api.routers.graph.Wiki") as mock_wiki_class:

            mock_wiki = MagicMock()
            mock_wiki.walk_wiki.return_value = []
            mock_wiki_class.return_value = mock_wiki

            mock_kg = MagicMock()
            mock_kg.graph = {}
            mock_kg_class.return_value = mock_kg

            response = graph_client.get("/api/v1/graph/path?source=Alice&target=Bob", headers=auth_headers)
            assert response.status_code == 404


class TestGraphAnalytics:
    def test_pagerank_returns_ranked_entities(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.GraphAnalytics") as mock_ga_class:
            mock_ga = MagicMock()
            mock_ga.pagerank.return_value = [
                {"entity": "Alice", "score": 0.5},
                {"entity": "Bob", "score": 0.3},
            ]
            mock_ga_class.return_value = mock_ga

            response = graph_client.get("/api/v1/graph/analytics/pagerank?limit=10", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) == 2
            assert data["data"][0]["rank"] == 1

    def test_clusters_returns_entity_clusters(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.GraphAnalytics") as mock_ga_class:
            mock_ga = MagicMock()
            mock_ga.get_clusters.return_value = [
                ["Alice", "Bob", "Carol"],
                ["Project-X", "Project-Y"],
            ]
            mock_ga_class.return_value = mock_ga

            response = graph_client.get("/api/v1/graph/analytics/clusters?min_size=2", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) == 2

    def test_dead_ends_returns_orphan_entities(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.GraphAnalytics") as mock_ga_class:
            mock_ga = MagicMock()
            mock_ga.get_orphan_entities.return_value = ["orphan1", "orphan2"]
            mock_ga_class.return_value = mock_ga

            response = graph_client.get("/api/v1/graph/analytics/dead-ends", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) == 2

    def test_most_referenced_returns_top_entities(self, graph_client, auth_headers):
        with patch("memex_api.routers.graph.GraphAnalytics") as mock_ga_class:
            mock_ga = MagicMock()
            mock_ga.get_most_referenced_entities.return_value = [
                {"entity": "Alice", "frequency": 10},
                {"entity": "Bob", "frequency": 7},
            ]
            mock_ga_class.return_value = mock_ga

            response = graph_client.get("/api/v1/graph/analytics/most-referenced?limit=10", headers=auth_headers)
            assert response.status_code == 200
            data = response.json()
            assert data["data"][0]["rank"] == 1