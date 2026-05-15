"""Tests for calendar sync module."""

from unittest.mock import MagicMock, patch

from src.tools.calendar_sync import CalendarEvent, CalendarSync


class TestCalendarSync:
    def test_init_disabled_by_default(self):
        config = {"wiki_path": "/tmp/wiki"}
        cal = CalendarSync(config)
        assert cal.provider == "none"
        assert not cal.is_enabled()

    def test_init_google_provider(self):
        config = {
            "wiki_path": "/tmp/wiki",
            "calendar": {
                "provider": "google",
                "calendar_id": "primary",
                "api_key": "test-key",
            },
        }
        cal = CalendarSync(config)
        assert cal.provider == "google"
        assert cal.is_enabled()

    def test_push_deadline_invalid_format(self):
        config = {"wiki_path": "/tmp/wiki", "calendar": {"provider": "none"}}
        cal = CalendarSync(config)
        result = cal.push_wiki_deadline("Test", "not-a-date", "test-page")
        assert "error" in result

    def test_push_deadline_disabled(self):
        config = {"wiki_path": "/tmp/wiki", "calendar": {"provider": "none"}}
        cal = CalendarSync(config)
        result = cal.push_wiki_deadline("Test", "2026-05-10", "test-page")
        assert "error" in result

    def test_pull_calendar_events_disabled(self):
        config = {"wiki_path": "/tmp/wiki", "calendar": {"provider": "none"}}
        cal = CalendarSync(config)
        events = cal.pull_calendar_events()
        assert events == []

    def test_get_upcoming_with_calendar_no_calendar(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as d:
            wiki_path = Path(d) / "wiki"
            wiki_path.mkdir()
            (wiki_path / "meta").mkdir(parents=True)
            (wiki_path / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")
            (wiki_path / "meta" / "log.md").write_text("", encoding="utf-8")

            config = {"wiki_path": str(wiki_path), "calendar": {"provider": "none"}}
            cal = CalendarSync(config)
            result = cal.get_upcoming_with_calendar()
            assert result["count"] == 0

    def test_get_upcoming_with_calendar_wiki_deadlines(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as d:
            wiki_path = Path(d) / "wiki"
            wiki_path.mkdir()
            (wiki_path / "meta").mkdir(parents=True)

            page = wiki_path / "test-deadline.md"
            page.write_text(
                "---\ntitle: Test\ntype: task\ndeadline: 2026-05-15\n---\n# Test\nSome task.\n",
                encoding="utf-8",
            )
            (wiki_path / "meta" / "index.md").write_text("# Index\n", encoding="utf-8")
            (wiki_path / "meta" / "log.md").write_text("", encoding="utf-8")

            config = {"wiki_path": str(wiki_path), "calendar": {"provider": "none"}}
            cal = CalendarSync(config)
            result = cal.get_upcoming_with_calendar()
            assert result["count"] == 1
            assert result["items"][0]["source"] == "wiki"
            assert result["items"][0]["date"] == "2026-05-15"

    @patch(
        "src.tools.calendar_sync.CalendarSync._get_client"
    )
    def test_pull_calendar_events_with_mock(self, mock_get_client):
        mock_service = MagicMock()
        mock_get_client.return_value = mock_service

        mock_events = MagicMock()
        mock_events.execute.return_value = {
            "items": [
                {
                    "id": "event-1",
                    "summary": "Team Meeting",
                    "description": "Weekly sync",
                    "start": {"dateTime": "2026-05-15T10:00:00+05:30"},
                    "end": {"dateTime": "2026-05-15T11:00:00+05:30"},
                }
            ]
        }
        mock_service.events.return_value.list.return_value = mock_events

        config = {
            "wiki_path": "/tmp/wiki",
            "calendar": {"provider": "google", "calendar_id": "primary"},
        }
        cal = CalendarSync(config)
        cal._client = mock_service

        events = cal.pull_calendar_events()
        assert len(events) == 1
        assert events[0]["title"] == "Team Meeting"
        assert events[0]["id"] == "event-1"


class TestCalendarEvent:
    def test_calendar_event_creation(self):
        event = CalendarEvent(
            id="evt-1",
            title="Test Event",
            description="Description",
            start="2026-05-15T10:00:00Z",
            end="2026-05-15T11:00:00Z",
        )
        assert event.id == "evt-1"
        assert event.source == "wiki"
        assert event.status == "confirmed"

    def test_calendar_event_with_calendar_source(self):
        event = CalendarEvent(
            id="evt-2",
            title="Cal Event",
            description="From calendar",
            start="2026-05-16T14:00:00Z",
            end="2026-05-16T15:00:00Z",
            source="calendar",
            wiki_page_id="some-page",
        )
        assert event.source == "calendar"
        assert event.wiki_page_id == "some-page"
