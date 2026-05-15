"""Concept distillation — discover new page ideas from entity clusters.

Analyzes the knowledge graph to find entity clusters that lack dedicated
pages, then suggests new wiki pages to create for under-represented concepts.
"""

import logging
import re
from collections import defaultdict
from pathlib import Path
from typing import Optional

logger = logging.getLogger("memex")


class ConceptDistiller:
    """
    Identify gaps in the wiki and suggest new pages.

    Approach:
    1. Extract named entities from all pages
    2. Build co-occurrence graph (entities appearing in same pages)
    3. Find tight clusters (entities that frequently appear together)
    4. Check if cluster has a dedicated page — if not, suggest creation
    5. Rank by connectivity (high connectivity = important concept)
    """

    ENTITY_PATTERNS = [
        re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}\b"),
        re.compile(r"\b(?:TODO|FIXME|NOTE|WARN|INFO):\s*(.+)"),
    ]

    STOPWORDS = {
        "The", "This", "That", "These", "Those", "A", "An", "And", "Or", "But",
        "In", "On", "At", "To", "For", "Of", "With", "By", "From", "As", "Is",
        "Was", "Are", "Were", "Been", "Be", "Have", "Has", "Had", "Do", "Does",
        "Did", "Will", "Would", "Should", "Could", "May", "Might", "Can",
        "It", "Its", "He", "She", "They", "We", "You", "I", "My", "Your",
        "Our", "Their", "His", "Her", "One", "Two", "Three", "First", "Second",
        "Also", "So", "If", "Then", "When", "Where", "What", "Which", "Who",
        "How", "Why", "Not", "All", "Any", "Each", "Every", "Some", "More",
        "Most", "Less", "Much", "Many", "Such", "Same", "Other", "Another",
        "New", "Old", "Good", "Bad", "Great", "Small", "Large", "Long", "Short",
        "High", "Low", "Fast", "Slow", "Best", "Better", "Worst", "Worse",
    }

    MIN_ENTITY_LEN = 3

    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)
        self._entities_by_page: dict[str, set[str]] = {}
        self._entity_counts: dict[str, int] = defaultdict(int)
        self._page_count = 0

    def _is_meaningful_entity(self, token: str) -> bool:
        if len(token) < self.MIN_ENTITY_LEN:
            return False
        if token in self.STOPWORDS:
            return False
        if all(c.isupper() for c in token.replace(" ", "")):
            return False
        if token[0].isdigit():
            return False
        return True

    def _extract_entities(self, content: str) -> set[str]:
        entities = set()
        for pattern in self.ENTITY_PATTERNS:
            for match in pattern.finditer(content):
                text = match.group(0).strip()
                for word in text.split():
                    if self._is_meaningful_entity(word):
                        entities.add(word.title())
                if self._is_meaningful_entity(text):
                    entities.add(text.title())
        return entities

    def scan(self) -> dict:
        all_entities: set[str] = set()
        self._entities_by_page.clear()
        self._entity_counts.clear()
        self._page_count = 0

        for md_file in self.wiki_path.rglob("*.md"):
            if any(s in str(md_file) for s in ("templates", ".obsidian", "_raw-sources")):
                continue

            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            page_id = str(md_file.relative_to(self.wiki_path)).replace(".md", "").replace("/", "-")
            entities = self._extract_entities(content)
            self._entities_by_page[page_id] = entities
            self._page_count += 1

            for entity in entities:
                self._entity_counts[entity] += 1
                all_entities.add(entity)

        cooccurrence: dict[tuple[str, str], int] = defaultdict(int)
        for page_entities in self._entities_by_page.values():
            entity_list = sorted(page_entities)
            for i, e1 in enumerate(entity_list):
                for e2 in entity_list[i + 1:]:
                    key = tuple(sorted([e1, e2]))
                    cooccurrence[key] += 1

        clusters = self._find_clusters(cooccurrence, min_size=3, min_cooccurrence=2)

        suggestions = []
        for cluster in clusters:
            likely_name = cluster[0]

            existing_page = self._find_existing_page(likely_name)
            if existing_page:
                continue

            pair_count = len(cluster)
            divisor = pair_count * (pair_count - 1) / 2
            avg_cooccurrence = sum(
                cooccurrence.get(tuple(sorted([c1, c2])), 0)
                for i, c1 in enumerate(cluster)
                for c2 in cluster[i + 1 :]
            )
            density = avg_cooccurrence / divisor if pair_count > 1 else 0

            suggestions.append({
                "suggested_page_id": likely_name.lower().replace(" ", "-"),
                "suggested_title": likely_name,
                "cluster_members": cluster,
                "cluster_density": round(density, 3),
                "avg_cooccurrence": round(avg_cooccurrence, 2),
                "total_mentions": sum(self._entity_counts.get(e, 0) for e in cluster),
                "category_hint": self._infer_category(cluster),
            })

        suggestions.sort(key=lambda s: s["total_mentions"], reverse=True)

        return {
            "total_pages_scanned": self._page_count,
            "unique_entities": len(all_entities),
            "clusters_found": len(clusters),
            "page_suggestions": suggestions[:20],
            "scanned_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).isoformat(),
        }

    def _find_clusters(
        self, cooccurrence: dict, min_size: int = 3, min_cooccurrence: int = 2
    ) -> list[list[str]]:
        graph: dict[str, set[str]] = defaultdict(set)
        for (e1, e2), weight in cooccurrence.items():
            if weight >= min_cooccurrence:
                graph[e1].add(e2)
                graph[e2].add(e1)

        visited: set[str] = set()
        clusters: list[list[str]] = []

        for entity in graph:
            if entity in visited:
                continue
            cluster = []
            queue = [entity]
            while queue:
                node = queue.pop(0)
                if node in visited:
                    continue
                visited.add(node)
                cluster.append(node)
                for neighbor in graph[node]:
                    if neighbor not in visited:
                        queue.append(neighbor)

            if len(cluster) >= min_size:
                clusters.append(
                    sorted(
                        cluster,
                        key=lambda e: self._entity_counts.get(e, 0),
                        reverse=True,
                    )
                )

        clusters.sort(key=len, reverse=True)
        return clusters

    def _find_existing_page(self, entity_name: str) -> Optional[str]:
        candidates = [
            self.wiki_path / f"{entity_name.lower().replace(' ', '-')}.md",
            self.wiki_path / entity_name.replace(" ", "/") / ".md",
        ]
        for c in candidates:
            if c.exists():
                return str(c.relative_to(self.wiki_path))
        return None

    def _infer_category(self, cluster: list[str]) -> str:
        topic_hints = {
            "personal": ["life", "health", "family", "personal", "journal", "habit"],
            "research": ["paper", "study", "experiment", "hypothesis", "theory", "arxiv"],
            "business": ["revenue", "customer", "sales", "product", "launch", "growth"],
            "learning": ["course", "book", "lecture", "learn", "study", "note"],
            "projects": ["project", "build", "code", "implement", "feature", "ship"],
            "ideas": ["idea", "concept", "thought", "maybe", "explore"],
        }
        cluster_text = " ".join(cluster).lower()
        for category, hints in topic_hints.items():
            if any(hint in cluster_text for hint in hints):
                return category
        return "general"
