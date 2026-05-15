"""Tests for health and root endpoints."""

import pytest


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "memex-api"

    def test_root_returns_service_info(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Memex API"
        assert data["version"] == "1.0.0"
        assert "docs" in data


class TestAuthRequired:
    def test_search_requires_api_key(self, client):
        response = client.get("/api/v1/search?q=test")
        assert response.status_code == 401

    def test_pages_requires_api_key(self, client):
        response = client.get("/api/v1/pages")
        assert response.status_code == 401

    def test_graph_requires_api_key(self, client):
        response = client.get("/api/v1/graph")
        assert response.status_code == 401

    def test_quality_requires_api_key(self, client):
        response = client.get("/api/v1/quality/score")
        assert response.status_code == 401

    def test_health_does_not_require_api_key(self, client):
        response = client.get("/health")
        assert response.status_code == 200