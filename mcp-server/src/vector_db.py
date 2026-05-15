"""Vector database for semantic search using JSON file storage.

Uses a simple JSON-file-backed store. No external vector DB needed.
"""

import json
import math
import os
from pathlib import Path
from threading import Lock


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError(
            f"Vectors must have the same length, got {len(a)} and {len(b)}"
        )
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    denom = norm_a * norm_b
    if denom == 0.0:
        return 0.0
    return dot / denom


class VectorDatabase:
    """Simple JSON-file-backed vector store with cosine similarity search.

    Stores vectors in {page_id: {embedding: [...], metadata: {...}}} format.
    Thread-safe via a lock.
    """

    def __init__(self, db_path: str):
        self.db_path = Path(db_path)
        self._lock = Lock()
        self._ensure_file()

    def _ensure_file(self) -> None:
        if not self.db_path.exists():
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._write({})

    def _read(self) -> dict:
        try:
            with open(self.db_path, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _write(self, data: dict) -> None:
        tmp = self.db_path.with_suffix(self.db_path.suffix + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        os.replace(tmp, self.db_path)

    def insert(self, page_id: str, embedding: list[float], metadata: dict = None) -> None:
        """Insert or update a vector entry for a page."""
        with self._lock:
            data = self._read()
            data[page_id] = {
                "embedding": embedding,
                "metadata": metadata or {},
            }
            self._write(data)

    def search(self, query_embedding: list[float], limit: int = 10) -> list[dict]:
        """Search for top-k most similar vectors by cosine similarity.

        Returns list of {page_id, score, metadata}.
        """
        with self._lock:
            data = self._read()

        scored = []
        for page_id, entry in data.items():
            embedding = entry.get("embedding")
            if not embedding:
                continue
            score = _cosine_similarity(query_embedding, embedding)
            scored.append({
                "page_id": page_id,
                "score": score,
                "metadata": entry.get("metadata", {}),
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def size(self) -> int:
        """Return the number of stored vectors."""
        data = self._read()
        return len(data)

    def clear(self) -> None:
        """Remove all vectors from the database."""
        with self._lock:
            self._write({})
