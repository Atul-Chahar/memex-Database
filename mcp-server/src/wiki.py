"""Core wiki operations — reading, writing, searching markdown files."""

import os
import re
import subprocess
from datetime import date
from pathlib import Path

import frontmatter


class Wiki:
    def __init__(self, wiki_path: str):
        self.root = Path(wiki_path).resolve()
        if not self.root.exists():
            raise FileNotFoundError(f"Wiki root not found: {self.root}")

    def resolve_path(self, section: str) -> Path:
        safe_section = os.path.normpath(section).lstrip("/")
        target = self.root / safe_section
        resolved = str(target.resolve())
        root_str = str(self.root)
        if not resolved.startswith(root_str + os.sep) and resolved != root_str:
            raise ValueError(f"Path traversal detected: {section}")
        md_path = target.with_suffix(".md")
        if md_path.exists() and md_path.is_file():
            return md_path
        return target

    def read_section(self, section: str) -> str:
        path = self.resolve_path(section)
        if path.is_file():
            return path.read_text(encoding="utf-8")
        elif path.is_dir():
            files = sorted(
                f for f in path.iterdir() if f.suffix == ".md" and not f.name.startswith(".")
            )
            if not files:
                return f"Directory is empty: {section}"
            lines = [f"- {f.relative_to(self.root)}" for f in files]
            return "\n".join(lines)
        raise FileNotFoundError(f"Section not found: {section}")

    def read_summary(self) -> str:
        summary_path = self.root / "meta" / "summary.md"
        if not summary_path.exists():
            return "No summary.md found in meta/."
        return summary_path.read_text(encoding="utf-8")

    def read_index(self) -> str:
        index_path = self.root / "meta" / "index.md"
        if not index_path.exists():
            index_path = self.root / "index.md"
        if not index_path.exists():
            return "No index.md found."
        return index_path.read_text(encoding="utf-8")

    def read_hot_cache(self) -> str:
        hot = self.root / "hot.md"
        if hot.exists():
            return hot.read_text(encoding="utf-8")
        return ""

    def write_section(self, section: str, content: str) -> None:
        safe_section = os.path.normpath(section).lstrip("/")
        target = self.root / safe_section
        resolved = str(target.resolve())
        root_str = str(self.root)
        if resolved == root_str or not resolved.startswith(root_str + os.sep):
            raise ValueError(f"Cannot write to: {section}")
        if target.is_dir():
            raise ValueError(f"Target is a directory, not a file: {section}")
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(content, encoding="utf-8")
        tmp.rename(target)

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        skip_names = {".obsidian", "templates"}

        def _is_skip(path_str: str) -> bool:
            return any(f"/{s}/" in path_str or f"\\{s}\\" in path_str for s in skip_names)

        try:
            result = subprocess.run(
                [
                    "rg", "-i", "-l", query, str(self.root), "--type", "md",
                    "--glob", "!.obsidian/*", "--glob", "!templates/*",
                ],
                capture_output=True, text=True, timeout=30,
            )
            files = [f for f in result.stdout.strip().split("\n") if f]
            results = []
            for f in files[:max_results]:
                path = Path(f)
                preview = ""
                try:
                    preview = path.read_text(encoding="utf-8")[:200]
                except Exception:
                    pass
                results.append({
                    "path": str(path.relative_to(self.root)),
                    "title": path.stem,
                    "preview": preview,
                })
            return results
        except (subprocess.TimeoutExpired, FileNotFoundError):
            results = []
            for md_file in self.root.rglob("*.md"):
                if any(s in str(md_file) for s in skip_names):
                    continue
                try:
                    content = md_file.read_text(encoding="utf-8", errors="ignore")
                    if query.lower() in content.lower():
                        results.append({
                            "path": str(md_file.relative_to(self.root)),
                            "title": md_file.stem,
                            "preview": content[:200],
                        })
                        if len(results) >= max_results:
                            break
                except Exception:
                    continue
            return results

    def get_today_tasks(self) -> str:
        today = date.today().isoformat()
        tasks = []
        for md_file in self.root.rglob("*.md"):
            if "templates" in str(md_file):
                continue
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                lines = content.split("\n")
                for line in lines:
                    if re.search(r"(?i)(deadline|due)\s*[:：]\s*\d{4}-\d{2}-\d{2}", line):
                        match = re.search(r"(\d{4}-\d{2}-\d{2})", line)
                        if match and match.group(1) == today:
                            tasks.append(f"- {md_file.relative_to(self.root)}: {line.strip()}")
                    if "- [ ]" in line and ("today" in line.lower() or today in line):
                        tasks.append(f"- {md_file.relative_to(self.root)}: {line.strip()}")
            except Exception:
                continue
        if not tasks:
            return f"No tasks found for {today}."
        return f"## Tasks for {today}\n\n" + "\n".join(tasks)

    def get_recent_activity(self, days: int = 7) -> str:
        log_path = None
        if (self.root / "meta" / "log.md").exists():
            log_path = self.root / "meta" / "log.md"
        elif (self.root / "log.md").exists():
            log_path = self.root / "log.md"
        if log_path is None:
            return "No log.md found."
        content = log_path.read_text(encoding="utf-8")
        lines = content.strip().split("\n")
        return "\n".join(lines[-60:])

    def list_categories(self) -> str:
        categories = []
        for item in sorted(self.root.iterdir()):
            if (item.is_dir() and not item.name.startswith(".")
                    and item.name not in ("templates", "meta")):
                md_count = len(list(item.rglob("*.md")))
                categories.append(f"- {item.name}/ ({md_count} pages)")
        if not categories:
            return "No wiki categories found."
        return "\n".join(categories)

    def walk_wiki(self) -> list[dict]:
        skip_names = {".obsidian", "templates"}
        entries = []
        for md_file in sorted(self.root.rglob("*.md")):
            if any(s in str(md_file) for s in skip_names):
                continue
            rel = str(md_file.relative_to(self.root))
            try:
                post = frontmatter.load(str(md_file))
                entries.append({
                    "path": rel,
                    "title": post.get("title", md_file.stem),
                    "type": post.get("type", ""),
                    "category": post.get("category", ""),
                    "tags": post.get("tags", []),
                    "status": post.get("status", ""),
                    "updated": str(post.get("updated", "")),
                })
            except Exception:
                entries.append({
                    "path": rel,
                    "title": md_file.stem,
                    "type": "",
                    "category": "",
                    "tags": [],
                    "status": "",
                    "updated": "",
                })
        return entries
