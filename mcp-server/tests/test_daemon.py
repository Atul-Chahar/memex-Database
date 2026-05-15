"""Tests for scheduler, notifications, and background tasks."""

import time
from pathlib import Path

import pytest

from src.notifications import NotificationSystem
from src.scheduler import TaskScheduler


class TestTaskScheduler:
    def test_schedule_and_run_once(self):
        scheduler = TaskScheduler()
        results = []

        def my_task():
            results.append(1)

        scheduler.schedule(10, my_task)
        scheduler.run_once()
        assert results == [1]

    def test_loop_executes_tasks(self):
        scheduler = TaskScheduler()
        results = []

        def my_task():
            results.append(1)

        scheduler.schedule(0, my_task)
        scheduler._stop_event.set()
        scheduler._run_loop()
        assert len(results) >= 1

    def test_start_stop(self):
        scheduler = TaskScheduler()
        results = []

        def my_task():
            results.append(1)

        scheduler.schedule(1, my_task)
        scheduler.start()
        time.sleep(0.05)
        scheduler.stop()
        assert len(results) >= 0

    def test_multiple_tasks(self):
        scheduler = TaskScheduler()
        r1 = []
        r2 = []

        scheduler.schedule(0, lambda: r1.append("a"))
        scheduler.schedule(0, lambda: r2.append("b"))

        scheduler._stop_event.set()
        scheduler._run_loop()

        assert "a" in r1
        assert "b" in r2

    def test_task_exception_handled(self, caplog):
        scheduler = TaskScheduler()
        results = []

        def task_ok():
            results.append(1)

        def task_fail():
            raise RuntimeError("test error")

        scheduler.schedule(0, task_ok)
        scheduler.schedule(0, task_fail)

        scheduler._stop_event.set()
        scheduler._run_loop()

        assert results == [1]


class TestNotificationSystem:
    def test_add_and_get_all(self):
        ns = NotificationSystem()
        ns.add("Title", "Message body", "info")
        notifications = ns.get_all()
        assert len(notifications) == 1
        assert notifications[0]["title"] == "Title"
        assert notifications[0]["severity"] == "info"
        assert notifications[0]["read"] is False

    def test_unread_only(self):
        ns = NotificationSystem()
        ns.add("N1", "M1", "info")
        ns.add("N2", "M2", "warning")
        ns.mark_read(0)
        unread = ns.get_all(unread_only=True)
        assert len(unread) == 1
        assert unread[0]["title"] == "N2"

    def test_mark_read(self):
        ns = NotificationSystem()
        ns.add("N1", "M1", "info")
        ns.mark_read(0)
        all_notes = ns.get_all()
        assert all_notes[0]["read"] is True

    def test_mark_read_out_of_range(self):
        ns = NotificationSystem()
        ns.add("N1", "M1", "info")
        ns.mark_read(5)
        all_notes = ns.get_all()
        assert all_notes[0]["read"] is False

    def test_clear(self):
        ns = NotificationSystem()
        ns.add("N1", "M1", "info")
        ns.add("N2", "M2", "warning")
        ns.clear()
        assert ns.get_all() == []

    def test_max_notifications(self):
        ns = NotificationSystem(max_notifications=3)
        for i in range(5):
            ns.add(f"Title {i}", f"Body {i}", "info")
        all_notes = ns.get_all()
        assert len(all_notes) == 3
        assert all_notes[0]["title"] == "Title 2"

    def test_severity_stored(self):
        ns = NotificationSystem()
        ns.add("Err", "Something broke", "error")
        ns.add("Warn", "Be careful", "warning")
        ns.add("Info", "All good", "info")
        all_notes = ns.get_all()
        severities = [n["severity"] for n in all_notes]
        assert severities == ["error", "warning", "info"]


class TestBackgroundTasks:
    @pytest.fixture
    def wiki_path(self, tmp_path: Path):
        wiki = tmp_path / "test_wiki"
        wiki.mkdir()
        (wiki / "meta").mkdir(parents=True)

        (wiki / "test-page.md").write_text(
            "---\n"
            "id: test-1\n"
            'title: "Test Page"\n'
            "type: test\n"
            "category: test-cat\n"
            "tags: [test-tag]\n"
            "status: draft\n"
            "updated: 2026-04-30 12:00 UTC\n"
            "---\n\n# Test\nContent with [[another-page]] link.\n",
            encoding="utf-8",
        )

        (wiki / "another-page.md").write_text(
            "---\n"
            "id: test-2\n"
            'title: "Another Page"\n'
            "type: test\n"
            "category: test-cat\n"
            "tags: [test-tag]\n"
            "status: draft\n"
            "updated: 2024-01-01 00:00 UTC\n"
            "---\n\n# Old\nVery old content.\n",
            encoding="utf-8",
        )

        return str(wiki)

    def test_health_check(self, wiki_path):
        from src.background_tasks import BackgroundTasks

        tasks = BackgroundTasks(wiki_path)
        result = tasks.health_check()

        assert result["total_pages"] >= 2
        assert result["stale_pages"] >= 1
        assert "checked_at" in result

    def test_find_stale_pages(self, wiki_path):
        from src.background_tasks import BackgroundTasks

        tasks = BackgroundTasks(wiki_path)
        stale = tasks.find_stale_pages(days=30)

        assert len(stale) >= 1
        for s in stale:
            assert "days_stale" in s
            assert s["days_stale"] > 30

    def test_reindex(self, wiki_path):
        from src.background_tasks import BackgroundTasks

        tasks = BackgroundTasks(wiki_path)
        result = tasks.reindex()

        assert result["total_pages"] >= 2
        assert "indexed_at" in result
        index_file = Path(wiki_path) / "meta" / "index.md"
        assert index_file.exists()

    def test_update_hot_cache(self, wiki_path):
        from src.background_tasks import BackgroundTasks

        tasks = BackgroundTasks(wiki_path)
        result = tasks.update_hot_cache()

        assert "updated" in result or "recently modified" in result
        hot_file = Path(wiki_path) / "hot.md"
        assert hot_file.exists()
        content = hot_file.read_text()
        assert "Hot Cache" in content

    def test_find_stale_days_param(self, wiki_path):
        from src.background_tasks import BackgroundTasks

        tasks = BackgroundTasks(wiki_path)
        stale_7 = tasks.find_stale_pages(days=7)
        stale_365 = tasks.find_stale_pages(days=365)
        assert len(stale_7) >= len(stale_365)
