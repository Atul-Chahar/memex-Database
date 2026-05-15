"""In-memory inverted token index for O(1) keyword search."""

import re
from pathlib import Path


class TokenIndex:
    def __init__(self, wiki_path: str | None = None):
        self.wiki_path = wiki_path
        self._term_to_pages: dict[str, set[str]] = {}
        self._page_to_terms: dict[str, set[str]] = {}
        self._page_to_content: dict[str, str] = {}
        self._page_mtimes: dict[str, float] = {}
        self._last_build_mtime: float = 0

    def build_from_wiki(self, wiki_path: str | None = None) -> None:
        if wiki_path:
            self.wiki_path = wiki_path

        if not self.wiki_path:
            raise ValueError("wiki_path is required")

        wiki_root = Path(self.wiki_path)
        skip_names = {".obsidian", "templates"}

        self._term_to_pages.clear()
        self._page_to_terms.clear()
        self._page_to_content.clear()
        self._page_mtimes.clear()

        max_mtime = 0.0

        for md_file in sorted(wiki_root.rglob("*.md")):
            if any(s in str(md_file) for s in skip_names):
                continue

            rel = str(md_file.relative_to(wiki_root))
            mtime = md_file.stat().st_mtime
            max_mtime = max(max_mtime, mtime)
            self._page_mtimes[rel] = mtime

            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            self._page_to_content[rel] = content[:2000]
            tokens = self._tokenize(content)

            self._page_to_terms[rel] = tokens

            for token in tokens:
                if token not in self._term_to_pages:
                    self._term_to_pages[token] = set()
                self._term_to_pages[token].add(rel)

        self._last_build_mtime = max_mtime

    def _needs_rebuild(self) -> bool:
        if not self.wiki_path:
            return False

        wiki_root = Path(self.wiki_path)
        current_max_mtime = 0.0

        skip_names = {".obsidian", "templates"}
        for md_file in wiki_root.rglob("*.md"):
            if any(s in str(md_file) for s in skip_names):
                continue
            current_max_mtime = max(current_max_mtime, md_file.stat().st_mtime)

        return current_max_mtime > self._last_build_mtime

    def _tokenize(self, text: str) -> set[str]:
        text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        tokens = text.split()
        return {t for t in tokens if len(t) > 2}

    def search(self, query: str, max_results: int = 10) -> list[dict]:
        if self._needs_rebuild() and self.wiki_path:
            self.build_from_wiki()

        terms = self._tokenize(query)
        if not terms:
            return []

        matching_pages: dict[str, int] = {}
        for term in terms:
            pages_with_term = self._term_to_pages.get(term, set())
            for page in pages_with_term:
                matching_pages[page] = matching_pages.get(page, 0) + 1

        sorted_pages = sorted(
            matching_pages.items(), key=lambda x: x[1], reverse=True
        )

        results = []
        for page_id, score in sorted_pages[:max_results]:
            results.append({
                "page_id": page_id,
                "path": page_id,
                "title": Path(page_id).stem,
                "score": score,
                "preview": self._page_to_content.get(page_id, "")[:150],
            })

        return results

    def search_or(self, query: str, max_results: int = 10) -> list[dict]:
        if self._needs_rebuild() and self.wiki_path:
            self.build_from_wiki()

        terms = self._tokenize(query)
        if not terms:
            return []

        all_pages: set[str] = set()
        for term in terms:
            all_pages.update(self._term_to_pages.get(term, set()))

        results = []
        for page_id in sorted(all_pages)[:max_results]:
            content_lower = self._page_to_content.get(page_id, "").lower()
            score = sum(1 for term in terms if term in content_lower)

            results.append({
                "page_id": page_id,
                "path": page_id,
                "title": Path(page_id).stem,
                "score": score,
                "preview": self._page_to_content.get(page_id, "")[:150],
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:max_results]

    def get_terms_for_page(self, page_id: str) -> set[str]:
        return self._page_to_terms.get(page_id, set())
