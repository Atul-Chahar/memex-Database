"""Contradiction detection — find conflicting claims across wiki pages.

Runs as a background task on idle/daily triggers to scan for statements
that contradict each other across different source pages.
"""

import logging
import re
from collections import defaultdict
from pathlib import Path

logger = logging.getLogger("memex")


class ContradictionDetector:
    """
    Scan wiki pages for contradictory claims.

    Detection approach:
    1. Extract structured claims from pages (statements with source refs)
    2. Group by topic/entity
    3. Identify pages making conflicting claims about the same entity
    4. Flag with [CONTRADICTION: ...] markers and return report

    A contradiction is detected when two pages cite the same entity/topic
    and make claims with opposing sentiment or mutually exclusive facts.
    """

    CONTRADICTION_MARKER = "[CONTRADICTION:"
    _PAT_IS = re.compile(
        r"(?P<entity>[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+is\s+(?P<predicate>[^\.]+)"
    )
    _PAT_ISNT = re.compile(
        r"(?P<entity>[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+"
        r"(?:isn't|is not|wasn't|was not)\s+(?P<predicate>[^\.]+)"
    )
    _PAT_HAS = re.compile(
        r"(?P<entity>[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+"
        r"(?:has|have|had)\s+(?P<predicate>[^\.]+)"
    )
    _PAT_DOESNT = re.compile(
        r"(?P<entity>[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+"
        r"(?:doesn't|does not|don't|do not)\s+(?P<predicate>[^\.]+)"
    )

    POSITIVE_WORDS = {
        "good", "great", "excellent", "amazing", "wonderful", "fantastic",
        "best", "better", "improved", "successful", "positive", "pro",
        "useful", "helpful", "beneficial", "effective", "reliable",
    }
    NEGATIVE_WORDS = {
        "bad", "terrible", "awful", "horrible", "worst", "worse",
        "failed", "unsuccessful", "negative", "con", "useless",
        "harmful", "detrimental", "ineffective", "unreliable",
    }
    NEUTRAL_WORDS = {
        "unknown", "unclear", "undetermined", "varies", "mixed",
    }

    def __init__(self, wiki_path: str):
        self.wiki_path = Path(wiki_path)

    def _classify_sentiment(self, text: str) -> str:
        text_lower = text.lower()
        pos = sum(1 for w in self.POSITIVE_WORDS if w in text_lower)
        neg = sum(1 for w in self.NEGATIVE_WORDS if w in text_lower)
        if pos > neg:
            return "positive"
        elif neg > pos:
            return "negative"
        return "neutral"

    def _extract_claims(self, content: str, page_id: str) -> list[dict]:
        claims = []

        claim_blocks = re.split(r"\n(?=\d+\.|•|-|\[[\dCFAB]\])", content)

        for block in claim_blocks:
            block = block.strip()
            if len(block) < 20:
                continue

            for pattern in (
                self._PAT_IS, self._PAT_ISNT, self._PAT_HAS, self._PAT_DOESNT,
            ):
                match = pattern.search(block)
                if match:
                    entity = match.group("entity").strip()
                    predicate = match.group("predicate").strip()
                    sentiment = self._classify_sentiment(predicate)
                    claims.append({
                        "entity": entity,
                        "predicate": predicate,
                        "sentiment": sentiment,
                        "page_id": page_id,
                        "text": block[:200],
                    })
                    break

        date_matches = re.findall(
            r"(?P<entity>[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:deadline|due|target|schedule)[s]?\s*[:：]\s*(?P<date>\d{4}-\d{2}-\d{2})",
            content,
            re.IGNORECASE,
        )
        for entity, date in date_matches:
            claims.append({
                "entity": entity,
                "predicate": f"deadline {date}",
                "sentiment": "neutral",
                "date_value": date,
                "page_id": page_id,
                "text": content[:200],
            })

        return claims

    def scan(self) -> dict:
        all_claims: dict[str, list[dict]] = defaultdict(list)
        pages_by_id: dict[str, str] = {}

        for md_file in self.wiki_path.rglob("*.md"):
            if any(s in str(md_file) for s in ("templates", ".obsidian", "_raw-sources")):
                continue

            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            page_id = str(md_file.relative_to(self.wiki_path)).replace(".md", "").replace("/", "-")
            pages_by_id[page_id] = str(md_file)

            if "CONTRADICTION" in content:
                continue

            claims = self._extract_claims(content, page_id)
            for claim in claims:
                key = claim["entity"].lower()
                all_claims[key].append(claim)

        contradictions = []

        for entity, claims in all_claims.items():
            by_sentiment: dict[str, list[dict]] = defaultdict(list)
            for claim in claims:
                by_sentiment[claim["sentiment"]].append(claim)

            sentiments = list(by_sentiment.keys())
            if "positive" in sentiments and "negative" in sentiments:
                pos_pages = list({c["page_id"] for c in by_sentiment["positive"]})
                neg_pages = list({c["page_id"] for c in by_sentiment["negative"]})

                if len(set(pos_pages) & set(neg_pages)) == 0:
                    contradictions.append({
                        "entity": entity,
                        "type": "sentiment_conflict",
                        "positive_claims": [
                            {"page": c["page_id"], "predicate": c["predicate"]}
                            for c in by_sentiment["positive"]
                        ],
                        "negative_claims": [
                            {"page": c["page_id"], "predicate": c["predicate"]}
                            for c in by_sentiment["negative"]
                        ],
                        "positive_pages": pos_pages,
                        "negative_pages": neg_pages,
                    })

            date_by_page: dict[str, str] = {}
            for claim in claims:
                if "date_value" in claim:
                    date_by_page[claim["page_id"]] = claim["date_value"]
            if len(set(date_by_page.values())) > 1 and len(date_by_page) > 1:
                contradictions.append({
                    "entity": entity,
                    "type": "date_conflict",
                    "dates": date_by_page,
                    "pages": list(date_by_page.keys()),
                })

        return {
            "total_pages_scanned": len(pages_by_id),
            "total_entities_found": len(all_claims),
            "contradictions_found": len(contradictions),
            "contradictions": contradictions,
            "scanned_at": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).isoformat(),
        }

    def add_contradiction_markers(self, contradiction: dict) -> dict:
        affected_pages = set()

        if contradiction["type"] == "sentiment_conflict":
            for p in contradiction.get("positive_pages", []):
                affected_pages.add(p)
            for p in contradiction.get("negative_pages", []):
                affected_pages.add(p)
        elif contradiction["type"] == "date_conflict":
            for p in contradiction.get("pages", []):
                affected_pages.add(p)

        marked_pages = []
        for page_id in affected_pages:
            page_path = self.wiki_path / page_id.replace("-", "/") + ".md"
            if not page_path.exists():
                page_path = self.wiki_path / page_id + ".md"
            if not page_path.exists():
                continue

            try:
                content = page_path.read_text(encoding="utf-8")
                marker = (
                    f"\n{self.CONTRADICTION_MARKER} "
                    f"{contradiction['entity']}: {contradiction['type']} — "
                    f"Review needed. "
                    f"Positive: {contradiction.get('positive_pages', [])}, "
                    f"Negative: {contradiction.get('negative_pages', [])}]\n"
                )
                content += marker
                page_path.write_text(content, encoding="utf-8")
                marked_pages.append(page_id)
            except Exception:
                continue

        return {"pages_marked": marked_pages}
