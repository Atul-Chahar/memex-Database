"""Task Extraction Engine — Extract deadlines, tasks, and reminders from wiki files.

Usage as CLI:   python -m memex_tasks [--today] [--week] [--digest]
Usage as module: from memex_tasks import TaskExtractor
"""

import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path


class TaskExtractor:
    """Extracts tasks, deadlines, and reminders from the Memex wiki."""

    def __init__(self, wiki_path: str):
        self.root = Path(wiki_path)

    def _is_skip(self, path: Path) -> bool:
        """Skip hidden, template, and raw source files."""
        parts = str(path).split("/")
        for skip in [".obsidian", "templates", "_raw-sources"]:
            if skip in parts:
                return True
        return False

    def extract_all(self, days_ahead: int = 7) -> list[dict]:
        """Extract all tasks with deadlines in the next N days."""
        today = date.today()
        cutoff = today + timedelta(days=days_ahead)
        tasks = []

        for md_file in sorted(self.root.rglob("*.md")):
            if self._is_skip(md_file):
                continue
            try:
                content = md_file.read_text(errors="ignore")
                rel = str(md_file.relative_to(self.root))

                # Pattern 1: deadline: or due: YYYY-MM-DD
                for match in re.finditer(
                    r"(?i)(?:deadline|due|submit by)\s*[:：]\s*(\d{4}-\d{2}-\d{2})",
                    content,
                ):
                    task_date = date.fromisoformat(match.group(1))
                    if today <= task_date <= cutoff:
                        # Get context (surrounding line)
                        line_start = max(0, content.rfind("\n", 0, match.start()) + 1)
                        line_end = content.find("\n", match.end())
                        context = content[line_start:line_end].strip()[:200]
                        tasks.append({
                            "file": rel,
                            "date": match.group(1),
                            "type": "deadline",
                            "context": context,
                            "days_left": (task_date - today).days,
                        })

                # Pattern 2: Unchecked tasks with date mentions
                for match in re.finditer(
                    r"-\s*\[ \]\s*(.*?(?:today|tomorrow|next week|by \w+day|"
                    r"\d{4}-\d{2}-\d{2}).*)",
                    content,
                    re.IGNORECASE,
                ):
                    context = match.group(1).strip()[:200]
                    # Try to extract date from context
                    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", context)
                    if date_match:
                        task_date = date.fromisoformat(date_match.group(1))
                        if today <= task_date <= cutoff:
                            tasks.append({
                                "file": rel,
                                "date": date_match.group(1),
                                "type": "task",
                                "context": context,
                                "days_left": (task_date - today).days,
                            })
                    elif "today" in context.lower():
                        tasks.append({
                            "file": rel,
                            "date": str(today),
                            "type": "task",
                            "context": context,
                            "days_left": 0,
                        })
                    elif "tomorrow" in context.lower():
                        tasks.append({
                            "file": rel,
                            "date": str(today + timedelta(days=1)),
                            "type": "task",
                            "context": context,
                            "days_left": 1,
                        })

                # Pattern 3: Action items from meetings
                for match in re.finditer(
                    r"-\s*\[ \]\s*\*\*(.+?)\*\*:\s*(.+?)(?:\(deadline:\s*(\d{4}-\d{2}-\d{2})\))?",
                    content,
                ):
                    who = match.group(1).strip()
                    what = match.group(2).strip()
                    deadline = match.group(3)
                    if deadline:
                        task_date = date.fromisoformat(deadline)
                        if today <= task_date <= cutoff:
                            tasks.append({
                                "file": rel,
                                "date": deadline,
                                "type": "action-item",
                                "context": f"{who}: {what}",
                                "days_left": (task_date - today).days,
                            })

                # Pattern 4: Frontmatter date fields
                for match in re.finditer(
                    r"^(?:deadline|due|target-date)\s*:\s*(\d{4}-\d{2}-\d{2})",
                    content,
                    re.MULTILINE | re.IGNORECASE,
                ):
                    task_date = date.fromisoformat(match.group(1))
                    if today <= task_date <= cutoff:
                        tasks.append({
                            "file": rel,
                            "date": match.group(1),
                            "type": "frontmatter",
                            "context": "(from frontmatter)",
                            "days_left": (task_date - today).days,
                        })

            except Exception:
                continue

        # Sort by days_left (urgent first)
        tasks.sort(key=lambda t: t["days_left"])
        return tasks

    def get_today(self) -> list[dict]:
        """Get tasks due today only."""
        all_tasks = self.extract_all(days_ahead=0)
        return [t for t in all_tasks if t["days_left"] == 0]

    def get_this_week(self) -> list[dict]:
        """Get tasks due this week."""
        return self.extract_all(days_ahead=7)

    def format_daily_digest(self) -> str:
        """Generate a formatted daily digest."""
        today_tasks = self.extract_all(days_ahead=7)
        if not today_tasks:
            return (
                f"## 📅 {date.today().isoformat()}\n\n"
                "No tasks or deadlines in the next 7 days."
            )

        today = date.today()
        lines = [f"## 📅 Daily Digest — {today.isoformat()}\n"]

        # Group by days_left
        by_day = defaultdict(list)
        for t in today_tasks:
            if t["days_left"] == 0:
                by_day["TODAY"].append(t)
            elif t["days_left"] == 1:
                by_day["Tomorrow"].append(t)
            elif t["days_left"] <= 3:
                by_day[f"In {t['days_left']} days"].append(t)
            else:
                by_day["This week"].append(t)

        for group, items in by_day.items():
            emoji = "🔴" if group == "TODAY" else "🟡" if group == "Tomorrow" else "🟢"
            lines.append(f"### {emoji} {group}")
            for item in items:
                lines.append(f"- [{item['type'].upper()}] **{item['context'][:100]}**")
                lines.append(f"  📄 `{item['file']}` | 📅 {item['date']}")
            lines.append("")

        # Summary
        urgent = len(by_day.get("TODAY", []))
        lines.append("---")
        lines.append(f"**{urgent} urgent today** | **{len(today_tasks)} total this week**")

        return "\n".join(lines)

    def format_weekly_digest(self) -> str:
        """Generate a formatted weekly overview."""
        tasks = self.extract_all(days_ahead=7)
        if not tasks:
            return "## Weekly Overview\n\nNo upcoming deadlines this week. 🎉"

        lines = [f"## 📅 Weekly Overview — Week of {date.today().isoformat()}\n"]

        for t in tasks:
            urgency = "🔴" if t["days_left"] == 0 else "🟡" if t["days_left"] <= 2 else "🟢"
            lines.append(f"- {urgency} **{t['date']}** ({t['days_left']}d): {t['context'][:100]}")
            lines.append(f"  📄 `{t['file']}`")

        lines.append(f"\n**{len(tasks)} deadlines this week**")
        return "\n".join(lines)


def main():
    """CLI entry point for task extraction."""
    import argparse

    parser = argparse.ArgumentParser(description="Memex Task Extractor")
    parser.add_argument("--wiki", default="wiki", help="Path to wiki directory")
    parser.add_argument("--today", action="store_true", help="Show today's tasks only")
    parser.add_argument("--week", action="store_true", help="Show this week's tasks")
    parser.add_argument("--digest", action="store_true", help="Generate daily digest")
    parser.add_argument("--weekly-digest", action="store_true", help="Generate weekly digest")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()
    wiki_path = Path(args.wiki)
    if not wiki_path.exists():
        print(f"Wiki not found: {wiki_path}")
        sys.exit(1)

    extractor = TaskExtractor(str(wiki_path))

    if args.digest:
        print(extractor.format_daily_digest())
    elif args.weekly_digest:
        print(extractor.format_weekly_digest())
    elif args.today:
        tasks = extractor.get_today()
        if args.json:
            import json
            print(json.dumps(tasks, indent=2))
        else:
            for t in tasks:
                print(f"[{t['type'].upper()}] {t['context'][:100]}")
                print(f"  File: {t['file']} | Due: {t['date']}")
    elif args.week:
        tasks = extractor.get_this_week()
        if args.json:
            import json
            print(json.dumps(tasks, indent=2))
        else:
            for t in tasks:
                print(f"[{t['days_left']}d] [{t['type'].upper()}] {t['context'][:100]}")
                print(f"  File: {t['file']} | Due: {t['date']}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
