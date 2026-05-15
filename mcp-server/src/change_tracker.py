"""Track all wiki page modifications for audit trail."""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass
class Change:
    page_id: str
    action: str
    timestamp: str
    checksum: str
    author: str = "system"
    old_content: Optional[str] = None
    new_content: Optional[str] = None
    summary: str = ""


class ChangeTracker:
    def __init__(self, log_path: str):
        self.log_path = Path(log_path)
        self.changes: list[Change] = []
        self._load()

    def _load(self):
        if not self.log_path.exists():
            return
        try:
            data = json.loads(self.log_path.read_text(encoding="utf-8"))
            self.changes = [
                Change(
                    page_id=c["page_id"],
                    action=c["action"],
                    timestamp=c["timestamp"],
                    checksum=c.get("checksum", ""),
                    author=c.get("author", "system"),
                    old_content=c.get("old_content"),
                    new_content=c.get("new_content"),
                    summary=c.get("summary", ""),
                )
                for c in data
            ]
        except (json.JSONDecodeError, KeyError):
            self.changes = []

    def _save(self):
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        data = [
            {
                "page_id": c.page_id,
                "action": c.action,
                "timestamp": c.timestamp,
                "checksum": c.checksum,
                "author": c.author,
                "summary": c.summary,
            }
            for c in self.changes
        ]
        self.log_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _checksum(self, content: str) -> str:
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def track(
        self,
        page_id: str,
        action: str,
        old_content: Optional[str] = None,
        new_content: Optional[str] = None,
        author: str = "system",
    ):
        new_checksum = self._checksum(new_content) if new_content else ""
        old_checksum = self._checksum(old_content) if old_content else ""
        summary = ""
        if action == "updated" and old_content and new_content:
            old_lines = old_content.split("\n")
            new_lines = new_content.split("\n")
            added = len(new_lines) - len(old_lines)
            summary = f"+{added} lines" if added >= 0 else f"{added} lines"
        elif action == "created":
            n_lines = len(new_content.split("\n")) if new_content else 0
            summary = f"{n_lines} lines"
        elif action == "deleted":
            n_lines = len(old_content.split("\n")) if old_content else 0
            summary = f"removed {n_lines} lines"

        change = Change(
            page_id=page_id,
            action=action,
            timestamp=datetime.now(timezone.utc).isoformat(),
            checksum=new_checksum or old_checksum,
            author=author,
            old_content=old_checksum if old_content else None,
            new_content=new_checksum if new_content else None,
            summary=summary,
        )
        self.changes.append(change)
        self._save()

    def get_history(self, page_id: str) -> list[dict]:
        matches = [c for c in self.changes if c.page_id == page_id]
        return [
            {
                "page_id": c.page_id,
                "action": c.action,
                "timestamp": c.timestamp,
                "checksum": c.checksum,
                "author": c.author,
                "summary": c.summary,
            }
            for c in matches
        ]

    def get_recent(self, limit: int = 50) -> list[dict]:
        recent = self.changes[-limit:]
        return [
            {
                "page_id": c.page_id,
                "action": c.action,
                "timestamp": c.timestamp,
                "checksum": c.checksum,
                "author": c.author,
                "summary": c.summary,
            }
            for c in reversed(recent)
        ]

    def get_stats(self) -> dict:
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        total = len(self.changes)
        today_count = sum(1 for c in self.changes if c.timestamp.startswith(today_str))

        author_counts: dict[str, int] = {}
        page_counts: dict[str, int] = {}
        for c in self.changes:
            author_counts[c.author] = author_counts.get(c.author, 0) + 1
            page_counts[c.page_id] = page_counts.get(c.page_id, 0) + 1

        top_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_pages = sorted(page_counts.items(), key=lambda x: x[1], reverse=True)[:5]

        return {
            "total_changes": total,
            "changes_today": today_count,
            "top_authors": [{"author": a, "changes": n} for a, n in top_authors],
            "top_pages": [{"page_id": p, "changes": n} for p, n in top_pages],
        }
