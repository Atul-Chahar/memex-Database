"""Pytest configuration and fixtures for Memex API tests."""

import os
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

MEMEX_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(MEMEX_ROOT / "mcp-server"))
sys.path.insert(0, str(MEMEX_ROOT / "memex-api"))


@pytest.fixture(scope="session")
def wiki_path():
    return str(MEMEX_ROOT / "wiki")


@pytest.fixture(scope="session")
def test_api_key():
    return "test-api-key-12345"


@pytest.fixture(scope="session")
def auth_headers(test_api_key):
    return {"X-API-Key": test_api_key}


@pytest.fixture(scope="session")
def mock_api_key(test_api_key):
    import hashlib
    key_hash = hashlib.sha256(test_api_key.encode()).hexdigest()
    with patch("memex_api.middleware.auth._load_api_key_hash", return_value=key_hash):
        yield


@pytest.fixture(scope="session")
def mock_config(wiki_path):
    config = {"wiki_path": wiki_path, "port": 8080}
    with patch("memex_api.config.load_config", return_value=config):
        with patch("memex_api.routers.pages._load_config", return_value=config):
            with patch("memex_api.routers.search.load_config", return_value=config):
                with patch("memex_api.routers.graph.load_config", return_value=config):
                    yield config


@pytest.fixture(scope="session")
def client(mock_api_key, mock_config):
    from memex_api.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def mock_wiki():
    wiki = MagicMock()
    wiki.search = MagicMock(return_value=[
        {"path": "test-page", "title": "Test Page", "preview": "Test snippet"}
    ])
    wiki.walk_wiki = MagicMock(return_value=[
        Path("test-page.md")
    ])
    return wiki


@pytest.fixture
def mock_semantic_search():
    ss = MagicMock()
    ss.search = MagicMock(return_value=[
        {"page_id": "test-page", "title": "Test Page", "text": "Test content", "score": 0.95}
    ])
    return ss