"""Tests for change tracker and audit export."""

import json
from pathlib import Path

import pytest

from src.audit_export import AuditExporter
from src.change_tracker import ChangeTracker


class TestChangeTracker:
    @pytest.fixture
    def tracker_path(self, tmp_path: Path):
        return str(tmp_path / "audit-log.json")

    def test_track_created(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("test-page", "created", new_content="hello world\n", author="agent1")

        assert len(tracker.changes) == 1
        c = tracker.changes[0]
        assert c.page_id == "test-page"
        assert c.action == "created"
        assert c.author == "agent1"
        assert c.checksum != ""

    def test_track_updated_with_diff_summary(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        old = "line1\nline2\n"
        new = "line1\nline2\nline3\nline4\nline5\n"
        tracker.track("test-page", "updated", old_content=old, new_content=new)

        assert tracker.changes[0].summary == "+3 lines"

    def test_track_deleted(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("test-page", "deleted", old_content="lots of old content\n" * 10)

        c = tracker.changes[0]
        assert c.action == "deleted"
        assert "removed" in c.summary

    def test_get_history(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("page-a", "created", new_content="a")
        tracker.track("page-a", "updated", old_content="a", new_content="b")
        tracker.track("page-b", "created", new_content="x")

        history = tracker.get_history("page-a")
        assert len(history) == 2
        assert all(h["page_id"] == "page-a" for h in history)

    def test_get_recent(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        for i in range(10):
            tracker.track(f"page-{i}", "created", new_content=f"content {i}")

        recent = tracker.get_recent(limit=5)
        assert len(recent) == 5
        assert recent[0]["page_id"] == "page-9"

    def test_get_stats(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("page-a", "created", new_content="a", author="alice")
        tracker.track("page-a", "updated", old_content="a", new_content="b", author="alice")
        tracker.track("page-b", "created", new_content="x", author="bob")

        stats = tracker.get_stats()
        assert stats["total_changes"] == 3
        assert len(stats["top_authors"]) >= 2
        assert stats["top_pages"][0]["page_id"] == "page-a"
        assert stats["top_pages"][0]["changes"] == 2

    def test_persistence(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("page-a", "created", new_content="hello")
        tracker.track("page-b", "updated", old_content="a", new_content="b")

        tracker2 = ChangeTracker(tracker_path)
        assert len(tracker2.changes) == 2
        assert tracker2.changes[0].page_id == "page-a"
        assert tracker2.changes[1].page_id == "page-b"

    def test_checksum_deterministic(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        cs1 = tracker._checksum("same content")
        cs2 = tracker._checksum("same content")
        cs3 = tracker._checksum("different content")
        assert cs1 == cs2
        assert cs1 != cs3

    def test_empty_log_persistence(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        assert len(tracker.changes) == 0
        tracker._save()
        tracker2 = ChangeTracker(tracker_path)
        assert len(tracker2.changes) == 0

    def test_get_history_empty(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        assert tracker.get_history("nonexistent") == []

    def test_get_history_no_match(self, tracker_path):
        tracker = ChangeTracker(tracker_path)
        tracker.track("page-a", "created", new_content="a")
        history = tracker.get_history("page-b")
        assert history == []


class TestAuditExporter:
    @pytest.fixture
    def tracker_with_data(self, tmp_path: Path):
        path = str(tmp_path / "audit-log.json")
        tracker = ChangeTracker(path)
        tracker.track("page-a", "created", new_content="# Hello\n\nContent", author="alice")
        tracker.track("page-b", "updated", old_content="old", new_content="new", author="bob")
        return tracker

    def test_to_json(self, tracker_with_data):
        exporter = AuditExporter(tracker_with_data)
        result = exporter.to_json()
        data = json.loads(result)
        assert len(data) == 2
        assert data[0]["page_id"] == "page-a"
        assert data[1]["page_id"] == "page-b"

    def test_to_csv(self, tracker_with_data):
        exporter = AuditExporter(tracker_with_data)
        csv_str = exporter.to_csv()
        lines = csv_str.strip().split("\n")
        assert len(lines) == 3
        assert "page_id,action,timestamp" in lines[0]
        assert "page-a,created" in lines[1]

    def test_to_markdown(self, tracker_with_data):
        exporter = AuditExporter(tracker_with_data)
        md = exporter.to_markdown()
        assert "# Audit Trail" in md
        assert "page-a" in md
        assert "Total changes" in md.lower() or "2 total changes" in md

    def test_export_empty(self, tmp_path):
        path = str(tmp_path / "empty-log.json")
        tracker = ChangeTracker(path)
        exporter = AuditExporter(tracker)

        csv_str = exporter.to_csv()
        assert csv_str.strip() == "page_id,action,timestamp,checksum,author,summary"

        json_str = exporter.to_json()
        assert json.loads(json_str) == []

        md = exporter.to_markdown()
        assert "0 total changes" in md
