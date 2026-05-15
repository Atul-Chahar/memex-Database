"""Embeddings generation for semantic search — lightweight, no heavy GPU deps.

Uses sentence-transformers when available, with a built-in TF-IDF-like
vocabulary-based fallback that always works without any ML dependencies.
"""

import math
import re
from collections import Counter
from typing import Optional

_VOCAB_SIZE = 4096
_PUNCT_RE = re.compile(r"[^\w\s]", re.UNICODE)
_WORD_RE = re.compile(r"\b[a-zA-Z]{3,}\b")
_NGRAM_SIZES = (2, 3, 4)


def _tokenize(text: str) -> list[str]:
    cleaned = _PUNCT_RE.sub(" ", text.lower())
    words = _WORD_RE.findall(cleaned)
    tokens = list(words)
    for n in _NGRAM_SIZES:
        for i in range(len(words) - n + 1):
            tokens.append("_".join(words[i:i + n]))
    return tokens


def _build_vocabulary(texts: list[str]) -> dict[str, int]:
    df = Counter()
    for text in texts:
        unique = set(_tokenize(text))
        df.update(unique)
    top = df.most_common(_VOCAB_SIZE)
    token_to_index = {token: idx for idx, (token, _) in enumerate(top)}
    return token_to_index


def _freq_vector(tokens: list[str], vocab: dict[str, int]) -> list[float]:
    counts = Counter(t for t in tokens if t in vocab)
    total = max(sum(counts.values()), 1)
    idf = {token: 1.0 / max(count, 1) for token, count in counts.items()}
    vec = [0.0] * len(vocab)
    for token, count in counts.items():
        idx = vocab[token]
        tf = count / total
        vec[idx] = tf * math.log(1.0 + idf.get(token, 1.0))
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class EmbeddingsGenerator:
    """Generate text embeddings for semantic search.

    When sentence-transformers is installed, uses transformer embeddings
    (e.g. all-MiniLM-L6-v2). Otherwise falls back to a vocabulary-based
    TF-IDF-like encoding that always works without heavy dependencies.
    """

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        cache_dir: Optional[str] = None,
    ):
        self.model_name = model_name
        self.cache_dir = cache_dir
        self._model = None
        self._vocab: dict[str, int] = {}
        self._use_fallback = False

        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(model_name, cache_folder=cache_dir)
            self._model.encode(["warmup"], show_progress_bar=False)
        except Exception:
            self._use_fallback = True

    def generate(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text."""
        if self._use_fallback:
            tokens = _tokenize(text)
            return _freq_vector(tokens, self._vocab) if self._vocab else [0.0]
        return self._model.encode([text], show_progress_bar=False)[0].tolist()

    def generate_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts at once."""
        if self._use_fallback:
            return [self.generate(t) for t in texts]
        embeddings = self._model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def build_fallback_vocab(self, texts: list[str]) -> None:
        """Build the vocabulary used by the fallback TF-IDF encoder."""
        self._vocab = _build_vocabulary(texts)

    @property
    def dimension(self) -> int:
        """Return the dimension of generated embeddings."""
        if self._use_fallback:
            return len(self._vocab)
        return self._model.get_sentence_embedding_dimension()
