"""Entity extraction from wiki pages using regex patterns."""

import re
from dataclasses import dataclass, field
from typing import ClassVar


@dataclass
class Entity:
    name: str
    type: str
    page_id: str
    mentions: int
    contexts: list[str] = field(default_factory=list)


class EntityExtractor:
    ORGANIZATION_SUFFIXES: ClassVar[list[str]] = [
        "Inc", "LLC", "Ltd", "Corp", "Corporation", "GmbH", "SA", "SAS",
        "Co", "Company", "Group", "Holdings", "Ventures", "Capital",
        "Labs", "Institute", "University", "College", "School",
    ]

    def __init__(self):
        self.patterns: dict[str, list[str]] = {
            "person": [r"\b(?:Dr\.?|Mr\.?|Mrs\.?|Ms\.?)\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b"],
            "date": [
                r"\b\d{4}-\d{2}-\d{2}\b",
                r"\b(?:January|February|March|April|May|June|July|August|"
                r"September|October|November|December)\s+\d{1,2},\s+\d{4}\b",
            ],
            "wikilink": [r"\[\[([^\]|#]+)(?:\|[^\]]+)?\]\]"],
            "hashtag": [r"#(\w+)"],
            "url": [r"https?://[^\s\]]+"],
        }

    def extract(self, content: str, page_id: str) -> list[Entity]:
        stripped = re.sub(r"^---.*?---", "", content, flags=re.DOTALL)
        entity_map: dict[str, Entity] = {}
        lines = stripped.split("\n")

        for entity_type, patterns in self.patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, stripped):
                    if entity_type == "wikilink":
                        name = match.group(1).strip()
                    elif entity_type == "hashtag":
                        name = match.group(1).strip()
                    elif entity_type == "url":
                        name = match.group(0).strip()
                    else:
                        name = match.group(0).strip()

                    key = name.lower()
                    if key not in entity_map:
                        entity_map[key] = Entity(
                            name=name,
                            type=entity_type,
                            page_id=page_id,
                            mentions=0,
                        )
                    entity_map[key].mentions += 1

                    if entity_map[key].mentions <= 3 and entity_type == "wikilink":
                        for line in lines:
                            if f"[[{name}" in line or f"[[{name}|" in line:
                                ctx = line.strip()
                                if ctx and len(ctx) < 300:
                                    entity_map[key].contexts.append(ctx)
                                    break

        entity_map = self._classify_unknown_types(entity_map, stripped)
        return sorted(entity_map.values(), key=lambda e: e.mentions, reverse=True)

    def _classify_unknown_types(
        self, entity_map: dict[str, Entity], content: str,
    ) -> dict[str, Entity]:
        for key, entity in list(entity_map.items()):
            if entity.type == "wikilink":
                classified = self.classify_entity(entity.name, content)
                if classified != "wikilink":
                    entity_map[key].type = classified
        return entity_map

    def classify_entity(self, name: str, context: str = "") -> str:
        if re.match(r"^\d{4}(-\d{2}){0,2}$", name):
            return "date"
        if "." in name and any(
            tld in name.lower() for tld in [".com", ".io", ".org", ".net", ".ai", ".dev"]
        ):
            return "url"
        if re.match(r"^[A-Z][a-z]+\s+[A-Z][a-z]+$", name) and " " in name:
            return "person"
        for suffix in self.ORGANIZATION_SUFFIXES:
            if re.search(rf"\b{suffix}\b", name):
                return "organization"
        context_lower = context.lower()
        if name.lower() in context_lower:
            pos = context_lower.find(name.lower())
            window = context_lower[max(0, pos - 50) : pos + len(name) + 80]
            org_hints = [
                "company", "startup", "founded", "ceo of", "cto of",
                "works at", "worked at",
            ]
            person_hints = [
                "said", "worked on", "wrote", "built",
                "created", "author", "researcher",
            ]
            loc_hints = ["located in", "city of", "country", "based in"]
            if any(h in window for h in org_hints):
                return "organization"
            if any(h in window for h in person_hints):
                return "person"
            if any(h in window for h in loc_hints):
                return "location"
        return "concept"
