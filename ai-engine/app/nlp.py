"""Embeddings and text helpers shared by every AI module."""
import re
from functools import lru_cache

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed(texts):
    """Unit-length vectors, so a dot product is the cosine similarity."""
    if not texts:
        return np.zeros((0, 384), dtype=np.float32)
    return _model().encode(list(texts), normalize_embeddings=True, show_progress_bar=False)


def words(text):
    return re.findall(r"[a-z0-9][a-z0-9'\-]*", text.lower())


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def ngrams(text, low=2, high=4):
    """Phrases that neither start nor end with a stop word and stay inside one sentence."""
    for sentence in sentences(text):
        for chunk in re.split(r"[,;:()|–—\"]| - ", sentence):
            tokens = words(chunk)
            for n in range(low, high + 1):
                for i in range(len(tokens) - n + 1):
                    gram = tokens[i:i + n]
                    if gram[0] in ENGLISH_STOP_WORDS or gram[-1] in ENGLISH_STOP_WORDS:
                        continue
                    if any(t.isdigit() for t in (gram[0], gram[-1])):
                        continue
                    yield " ".join(gram)
