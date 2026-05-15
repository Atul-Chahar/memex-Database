"""Export audit trail to various formats."""

import csv
import json
from io import StringIO


class AuditExporter:
    def __init__(self, change_tracker):
        self.tracker = change_tracker

    def _all_changes(self) -> list[dict]:
        return [
            {
                "page_id": c.page_id,
                "action": c.action,
                "timestamp": c.timestamp,
                "checksum": c.checksum,
                "author": c.author,
                "summary": c.summary,
            }
            for c in self.tracker.changes
        ]

    def to_csv(self) -> str:
        output = StringIO()
        writer = csv.DictWriter(
            output,
            fieldnames=["page_id", "action", "timestamp", "checksum", "author", "summary"],
        )
        writer.writeheader()
        for row in self._all_changes():
            writer.writerow(row)
        return output.getvalue()

    def to_json(self) -> str:
        return json.dumps(self._all_changes(), indent=2)

    def to_markdown(self) -> str:
        changes = self._all_changes()
        recent = list(reversed(changes))[:50]

        lines = ["# Audit Trail\n", "| # | Page ID | Action | Timestamp | Author | Summary |"]
        lines.append("|---|---------|--------|-----------|--------|---------|")

        for i, c in enumerate(recent, 1):
            ts = c["timestamp"][:19]
            lines.append(
                f"| {i} | {c['page_id']} | {c['action']} | {ts} | {c['author']} | {c['summary']} |"
            )

        lines.append(f"\n*{len(changes)} total changes recorded*")
        return "\n".join(lines) + "\n"
