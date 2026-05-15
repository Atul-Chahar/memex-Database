"""Relationship extraction from wiki content."""

import re
from dataclasses import dataclass


@dataclass
class Relationship:
    source: str
    target: str
    type: str
    page_id: str
    confidence: float
    sentence: str


class RelationshipExtractor:
    def __init__(self):
        self.patterns: list[tuple[str, str, float]] = [
            (r"(\w+)\s+(?:is|are|was|were)\s+(?:a|an|the)?\s+(\w+)", "is_a", 0.4),
            (r"(\w+)\s+(?:has|have|had|owns|own)\s+(?:a|an|the)?\s+(\w+)", "has", 0.5),
            (r"(\w+)\s+(?:works|worked)\s+(?:at|for|with)\s+(\w+)", "works_for", 0.6),
            (r"(\w+)\s+(?:located|situated|based)\s+(?:in|at|near)\s+(\w+)", "located_in", 0.6),
            (
                r"(\w+)\s+(?:is|are|was|were|has been)\s+"
                r"(?:located|situated|based)\s+(?:in|at|near)\s+(\w+)",
                "located_in", 0.6,
            ),
            (r"(\w+)\s+(?:part|member)\s+(?:of|in)\s+(\w+)", "part_of", 0.5),
            (r"(\w+)\s+(?:created|built|developed|made|wrote)\s+(\w+)", "created", 0.6),
            (r"(\w+)\s+(?:uses|used|utilizes|depends on)\s+(\w+)", "uses", 0.5),
        ]

    def extract(self, content: str, page_id: str, entities: list[str]) -> list[Relationship]:
        stripped = re.sub(r"^---.*?---", "", content, flags=re.DOTALL)
        sentences = re.split(r"(?<=[.!?])\s+", stripped)
        relationships: dict[tuple[str, str, str], Relationship] = {}

        for sentence in sentences:
            if len(sentence) < 10 or len(sentence) > 500:
                continue
            sentence_clean = sentence.replace("\n", " ").strip()
            found_entities = [e for e in entities if e.lower() in sentence_clean.lower()]
            if len(found_entities) < 2:
                continue

            for pattern, rel_type, base_confidence in self.patterns:
                m = re.search(pattern, sentence_clean, re.IGNORECASE)
                if not m:
                    continue
                src_raw = m.group(1).strip()
                tgt_raw = m.group(2).strip()

                src_match = self._match_entity(src_raw, entities)
                tgt_match = self._match_entity(tgt_raw, entities)
                if not src_match or not tgt_match or src_match.lower() == tgt_match.lower():
                    continue

                confidence = base_confidence
                if len(found_entities) == 2:
                    confidence += 0.2
                if src_match.lower() in sentence_clean.lower().split():
                    confidence += 0.1

                key = (src_match.lower(), tgt_match.lower(), rel_type)
                if key not in relationships or relationships[key].confidence < confidence:
                    relationships[key] = Relationship(
                        source=src_match,
                        target=tgt_match,
                        type=rel_type,
                        page_id=page_id,
                        confidence=min(confidence, 1.0),
                        sentence=sentence_clean[:200],
                    )

        return sorted(relationships.values(), key=lambda r: r.confidence, reverse=True)

    def _match_entity(self, word: str, entities: list[str]) -> str | None:
        word_lower = word.lower()
        for e in entities:
            e_lower = e.lower()
            if e_lower == word_lower or e_lower.startswith(word_lower) or word_lower in e_lower:
                return e
        return None
