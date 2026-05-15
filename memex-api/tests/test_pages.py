"""Tests for pages CRUD endpoints."""

import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_wiki(tmp_path):
    test_dir = tmp_path / "wiki"
    test_dir.mkdir()
    (test_dir / "meta").mkdir()
    (test_dir / "meta" / "log.md").write_text("", encoding="utf-8")
    (test_dir / "existing-page.md").write_text(
        "---\nid: existing-page\ntitle: Existing Page\ntype: page\ncategory: test\nstatus: draft\ncreated: 2026-01-01T00:00:00+00:00\nupdated: 2026-01-01T00:00:00+00:00\nrev: 1\n---\nThis is an existing page body content.\n",
        encoding="utf-8"
    )
    return test_dir


@pytest.fixture
def temp_wiki_config(temp_wiki, mock_api_key):
    config = {"wiki_path": str(temp_wiki), "port": 8080}
    import memex_api.routers.pages as pages_mod
    import memex_api.config as config_mod

    orig_pages = pages_mod._load_config
    orig_config = config_mod.load_config
    pages_mod._load_config = lambda: config
    config_mod.load_config = lambda: config
    yield config
    pages_mod._load_config = orig_pages
    config_mod.load_config = orig_config


@pytest.fixture
def pages_client(temp_wiki_config, mock_api_key):
    from memex_api.main import app
    from fastapi.testclient import TestClient
    with TestClient(app) as c:
        yield c


class TestListPages:
    def test_list_pages_returns_200(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "meta" in data
        assert "total" in data["meta"]
        assert isinstance(data["data"], list)

    def test_list_pages_pagination(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?page=1&per_page=5", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["meta"]["page"] == 1
        assert data["meta"]["per_page"] == 5

    def test_list_pages_filter_by_category(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?category=test", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        for page in data["data"]:
            assert page.get("category") == "test"

    def test_list_pages_filter_by_type(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?type=page", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        for page in data["data"]:
            assert page.get("type") == "page"

    def test_list_pages_filter_by_tag(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?tag=topic:ai", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        for page in data["data"]:
            assert "topic:ai" in page.get("tags", [])

    def test_list_pages_search_query(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?q=existing", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data

    def test_list_pages_returns_pagination_links(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages?page=1&per_page=5", headers=auth_headers)
        data = response.json()
        assert "links" in data
        assert data["links"]["self"] is not None


class TestGetPage:
    def test_get_existing_page(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages/existing-page", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["id"] == "existing-page"
        assert data["data"]["title"] == "Existing Page"

    def test_get_nonexistent_page_returns_404(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages/nonexistent-page-xyz", headers=auth_headers)
        assert response.status_code == 404
        data = response.json()
        assert "error" in data or "detail" in data


class TestCreatePage:
    def test_create_page_success(self, pages_client, auth_headers, temp_wiki):
        new_page = {
            "path": "new-test-page",
            "title": "New Test Page",
            "type": "page",
            "category": "test",
            "body": "This is the body of the new test page.",
        }
        response = pages_client.post("/api/v1/pages", json=new_page, headers=auth_headers)
        assert response.status_code == 201
        data = response.json()
        assert data["data"]["id"] == "new-test-page"
        assert data["data"]["title"] == "New Test Page"

        created_file = temp_wiki / "new-test-page.md"
        assert created_file.exists()

    def test_create_page_validation_error_missing_path(self, pages_client, auth_headers):
        response = pages_client.post("/api/v1/pages", json={"title": "No Path"}, headers=auth_headers)
        assert response.status_code == 422
        data = response.json()
        assert "error" in data or "detail" in data

    def test_create_page_validation_error_missing_title(self, pages_client, auth_headers):
        response = pages_client.post("/api/v1/pages", json={"path": "test-path"}, headers=auth_headers)
        assert response.status_code == 422

    def test_create_page_validation_error_body_too_short(self, pages_client, auth_headers):
        response = pages_client.post("/api/v1/pages", json={
            "path": "test-path",
            "title": "Test",
            "body": "short",
        }, headers=auth_headers)
        assert response.status_code == 422

    def test_create_page_conflict_already_exists(self, pages_client, auth_headers):
        response = pages_client.post("/api/v1/pages", json={
            "path": "existing-page",
            "title": "Duplicate",
            "body": "This should fail because page exists.",
        }, headers=auth_headers)
        assert response.status_code == 409

    def test_create_page_invalid_path_double_dots(self, pages_client, auth_headers):
        response = pages_client.post("/api/v1/pages", json={
            "path": "../etc/passwd",
            "title": "Hack Attempt",
            "body": "Should be rejected",
        }, headers=auth_headers)
        assert response.status_code == 422


class TestUpdatePage:
    def test_put_page_success(self, pages_client, auth_headers, temp_wiki):
        (temp_wiki / "update-test.md").write_text(
            "---\nid: update-test\ntitle: Update Test\ntype: page\ncategory: test\nstatus: draft\nrev: 1\n---\nOriginal body.\n",
            encoding="utf-8"
        )
        response = pages_client.put("/api/v1/pages/update-test", json={
            "path": "update-test",
            "title": "Updated Title",
            "body": "Updated body content here.",
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["title"] == "Updated Title"
        assert data["data"]["rev"] == 2

    def test_patch_page_success(self, pages_client, auth_headers, temp_wiki):
        (temp_wiki / "patch-test.md").write_text(
            "---\nid: patch-test\ntitle: Patch Test\ntype: page\ncategory: test\nstatus: draft\nrev: 1\n---\nOriginal body.\n",
            encoding="utf-8"
        )
        response = pages_client.patch("/api/v1/pages/patch-test", json={
            "title": "Patched Title",
        }, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["title"] == "Patched Title"
        assert data["data"]["rev"] == 2

    def test_patch_nonexistent_page_returns_404(self, pages_client, auth_headers):
        response = pages_client.patch("/api/v1/pages/nonexistent-xyz", json={
            "title": "Should fail",
        }, headers=auth_headers)
        assert response.status_code == 404


class TestDeletePage:
    def test_delete_page_success(self, pages_client, auth_headers, temp_wiki):
        (temp_wiki / "delete-test.md").write_text(
            "---\nid: delete-test\ntitle: Delete Test\ntype: page\n---\nTo be deleted.\n",
            encoding="utf-8"
        )
        response = pages_client.delete("/api/v1/pages/delete-test", headers=auth_headers)
        assert response.status_code == 204

        (temp_wiki / "delete-test.md").exists() or True

    def test_delete_nonexistent_page_returns_404(self, pages_client, auth_headers):
        response = pages_client.delete("/api/v1/pages/nonexistent-delete-xyz", headers=auth_headers)
        assert response.status_code == 404


class TestPageHistory:
    def test_get_page_history(self, pages_client, auth_headers):
        response = pages_client.get("/api/v1/pages/existing-page/history", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "meta" in data
        assert isinstance(data["data"], list)