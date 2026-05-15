"""Semantic search orchestration over the wiki."""

import json
from pathlib import Path

from .embeddings import EmbeddingsGenerator
from .vector_db import VectorDatabase
from .wiki import Wiki


class SemanticSearch:
    """Orchestrates embedding generation, vector storage, and search over the wiki."""

    def __init__(self, wiki_path: str, db_path: str = None):
        self.wiki = Wiki(wiki_path)
        self.embeddings = EmbeddingsGenerator()
        if db_path is None:
            db_path = str(Path(wiki_path) / ".obsidian" / "vectors.json")
        self.vector_db = VectorDatabase(db_path)

    def index_wiki(self) -> dict:
        """Index all wiki pages into the vector database.

        Returns:
            dict with pages_indexed count and errors list.
        """
        pages = self.wiki.walk_wiki()
        texts = []
        page_ids = []

        for page in pages:
            path = page["path"]
            page_id = path.replace(".md", "").replace("/", "-")
            try:
                content = self.wiki.read_section(path.replace(".md", ""))
                texts.append(content)
                page_ids.append((page_id, page))
            except Exception:
                continue

        if not texts:
            return {"pages_indexed": 0, "errors": ["No indexable pages found."]}

        if self.embeddings._use_fallback:
            self.embeddings.build_fallback_vocab(texts)

        embeddings = self.embeddings.generate_batch(texts)
        errors = []

        for (page_id, page), embedding in zip(page_ids, embeddings):
            try:
                self.vector_db.insert(
                    page_id=page_id,
                    embedding=embedding,
                    metadata={
                        "path": page["path"],
                        "title": page["title"],
                        "type": page.get("type", ""),
                        "category": page.get("category", ""),
                        "tags": page.get("tags", []),
                        "status": page.get("status", ""),
                        "updated": page.get("updated", ""),
                    },
                )
            except Exception as e:
                errors.append(f"Failed to index {page_id}: {e}")

        return {"pages_indexed": len(page_ids), "errors": errors}

    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Search wiki semantically using embedding similarity.

        Returns list of {page_id, score, path, title, type, category, tags}.
        """
        query_embedding = self.embeddings.generate(query)
        results = self.vector_db.search(query_embedding, limit=limit)

        enriched = []
        for r in results:
            meta = r.get("metadata", {})
            enriched.append({
                "page_id": r["page_id"],
                "score": round(r["score"], 4),
                "path": meta.get("path", r["page_id"]),
                "title": meta.get("title", r["page_id"]),
                "type": meta.get("type", ""),
                "category": meta.get("category", ""),
                "tags": meta.get("tags", []),
            })
        return enriched

    def hybrid_search(self, query: str, limit: int = 10) -> list[dict]:
        """Combine keyword and semantic search for better results.

        Runs both keyword (ripgrep) and semantic search, then ranks
        results with a blended score. Pages that appear in both are boosted.

        Returns list of {page_id, score, path, title, ...} with combined ranking.
        """
        kw_results = self.wiki.search(query, max_results=limit * 2)
        sem_results = self.search(query, limit=limit * 2)

        seen = {}
        for r in sem_results:
            pid = r["page_id"]
            seen[pid] = r
            seen[pid]["_sem_score"] = r["score"]
            seen[pid]["_kw_score"] = 0.0

        for i, r in enumerate(kw_results):
            pid = r["path"].replace(".md", "").replace("/", "-")
            kw_rank = 1.0 - (i / max(len(kw_results), 1))
            if pid in seen:
                seen[pid]["_kw_score"] = kw_rank
                seen[pid]["score"] = round(seen[pid]["_sem_score"] * 0.6 + kw_rank * 0.4, 4)
            else:
                seen[pid] = {
                    "page_id": pid,
                    "score": round(kw_rank * 0.4, 4),
                    "path": r["path"],
                    "title": r["title"],
                    "type": "",
                    "category": "",
                    "tags": [],
                    "_sem_score": 0.0,
                    "_kw_score": kw_rank,
                }

        results = sorted(seen.values(), key=lambda x: x["score"], reverse=True)[:limit]
        for r in results:
            r.pop("_sem_score", None)
            r.pop("_kw_score", None)

        return results

    def to_json(self, results: list[dict]) -> str:
        """Format search results as a JSON string."""
        return json.dumps(results, ensure_ascii=False, indent=2)

    def to_markdown(self, results: list[dict]) -> str:
        """Format search results as readable markdown text."""
        if not results:
            return "No results found."

        lines = ["## Semantic Search Results\n"]
        for i, r in enumerate(results, 1):
            lines.append(f"### {i}. {r['title']} (score: {r['score']:.3f})")
            lines.append(f"- Path: `{r['path']}`")
            if r.get("type"):
                lines.append(f"- Type: {r['type']}")
            if r.get("category"):
                lines.append(f"- Category: {r['category']}")
            if r.get("tags"):
                tags_str = ", ".join(r["tags"])
                lines.append(f"- Tags: {tags_str}")
            lines.append("")
        return "\n".join(lines)
