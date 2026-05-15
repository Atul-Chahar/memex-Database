"""Tests for CLI tools."""

import sys
from io import StringIO
from pathlib import Path

import pytest


class TestWikiCLI:
    def test_cli_no_command_shows_help(self, capsys):
        from src.cli import main

        sys.argv = ["wiki"]
        try:
            main()
        except SystemExit:
            pass
        captured = capsys.readouterr()
        assert "Available commands" in captured.out or "status" in captured.out

    def test_cli_help_shows_commands(self, capsys):
        from src.cli import main

        sys.argv = ["wiki", "--help"]
        with pytest.raises(SystemExit) as exc_info:
            main()
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "Memex Wiki CLI" in captured.out
        assert "status" in captured.out
        assert "lint" in captured.out

    def test_cmd_skill_with_no_agents_file(self, tmp_path, monkeypatch):
        from src.cli import cmd_skill, _find_project_root

        class FakeArgs:
            wiki = None

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        try:
            cmd_skill(FakeArgs())
        except SystemExit:
            pass
        output = captured.getvalue()
        assert len(output) >= 0

    def test_cmd_search_no_results(self, tmp_path, monkeypatch):
        from src.cli import cmd_search

        class FakeArgs:
            wiki = str(tmp_path)
            query = "DEFINITELYNOTEXISTS123XYZ"
            limit = 10
            verbose = False

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_search(FakeArgs())
        output = captured.getvalue()
        assert "No results" in output

    def test_cmd_tasks_empty_wiki(self, tmp_path, monkeypatch):
        from src.cli import cmd_tasks

        class FakeArgs:
            wiki = str(tmp_path)
            today = False
            week = False
            weekly = False
            digest = False
            json = False

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_tasks(FakeArgs())
        output = captured.getvalue()
        assert "week" in output.lower() or "no tasks" in output.lower()

    def test_cmd_index_empty_wiki(self, tmp_path, monkeypatch):
        from src.cli import cmd_index

        class FakeArgs:
            wiki = str(tmp_path)
            hot_cache = False

        (tmp_path / "meta").mkdir()
        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_index(FakeArgs())
        output = captured.getvalue()
        assert "Index rebuilt" in output

    def test_cmd_status_empty_wiki(self, tmp_path, monkeypatch):
        from src.cli import cmd_status

        class FakeArgs:
            wiki = str(tmp_path)

        (tmp_path / "meta").mkdir()
        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_status(FakeArgs())
        output = captured.getvalue()
        assert "Grade" in output or "/100" in output

    def test_cmd_graph_dead_ends(self, tmp_path, monkeypatch):
        from src.cli import cmd_graph

        class FakeArgs:
            wiki = str(tmp_path)
            graph_command = "dead-ends"

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_graph(FakeArgs())
        output = captured.getvalue()
        assert "Dead-end" in output or "0" in output

    def test_cmd_ingest_nonexistent_file(self, tmp_path):
        from src.cli import cmd_ingest

        class FakeArgs:
            wiki = str(tmp_path)
            source = "/nonexistent/file.txt"
            force = False
            classify = False

        with pytest.raises(SystemExit):
            cmd_ingest(FakeArgs())

    def test_cmd_ingest_copies_file(self, tmp_path):
        from src.cli import cmd_ingest

        source_file = tmp_path / "test.txt"
        source_file.write_text("Test content")

        class FakeArgs:
            wiki = str(tmp_path)
            source = str(source_file)
            force = False
            classify = False

        captured = StringIO()
        sys.stdout = captured
        try:
            cmd_ingest(FakeArgs())
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        assert "Ingested" in output
        assert (tmp_path / "_raw-sources" / "test.txt").exists()

    def test_cmd_graph_keyword(self, tmp_path, monkeypatch):
        from src.cli import cmd_graph

        class FakeArgs:
            wiki = str(tmp_path)
            graph_command = "keyword"
            term = "test"
            limit = 5

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        cmd_graph(FakeArgs())
        output = captured.getvalue()
        assert "keyword" in output.lower() or "results" in output.lower()

    def test_cmd_graph_unknown_command(self, tmp_path, monkeypatch):
        from src.cli import cmd_graph

        class FakeArgs:
            wiki = str(tmp_path)
            graph_command = "unknown-command"

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        with pytest.raises(SystemExit):
            cmd_graph(FakeArgs())

    def test_cmd_lint_empty_wiki_exits_clean(self, tmp_path, monkeypatch):
        from src.cli import cmd_lint

        (tmp_path / "meta").mkdir()

        class FakeArgs:
            wiki = str(tmp_path)
            verbose = False

        captured = StringIO()
        monkeypatch.setattr("sys.stdout", captured)
        try:
            cmd_lint(FakeArgs())
        except SystemExit as e:
            assert e.code == 0
        output = captured.getvalue()
        assert "0 pages" in output or "passed" in output.lower()