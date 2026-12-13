"""Search intent: modifier rules first, embedding similarity as the fallback."""
import re
from functools import lru_cache

import numpy as np

from .nlp import embed

INTENTS = ["informational", "navigational", "commercial", "transactional"]
LOW_CONFIDENCE = 0.5

RULES = {
    "transactional": r"\b(buy|order|price|pricing|cheap|discount|coupon|deal|shop|sale|subscribe|subscription|"
                     r"delivery|shipping|purchase|checkout|for sale)\b",
    "commercial": r"\b(best|top|review|reviews|vs|versus|compare|comparison|alternative|alternatives|rated|"
                  r"recommended)\b",
    "informational": r"\b(how|what|why|when|where|who|guide|tutorial|benefits|tips|meaning|ideas|learn|"
                     r"history|difference)\b",
    "navigational": r"\b(login|log in|sign in|account|contact|about us|careers|official|website|store locator|"
                    r"opening hours)\b",
}

PROTOTYPES = {
    "informational": ["how to do something", "what is this", "guide explaining a topic", "health benefits and facts"],
    "navigational": ["sign in to my account", "company contact page", "about our company", "official website of a brand"],
    "commercial": ["best products compared", "product reviews and ratings", "which one should I choose"],
    "transactional": ["buy online now", "order with free delivery", "product price and subscription", "shop for products"],
}


@lru_cache(maxsize=1)
def _prototypes():
    return {name: embed(examples) for name, examples in PROTOTYPES.items()}


def classify(phrases):
    """Returns (intent, confidence 0..1) for each phrase."""
    vectors = embed(phrases)
    results = []
    for phrase, vector in zip(phrases, vectors):
        matched = [name for name, pattern in RULES.items() if re.search(pattern, phrase.lower())]
        scores = {name: float(np.max(proto @ vector)) for name, proto in _prototypes().items()}
        if matched:
            best = max(matched, key=scores.get)
            results.append((best, 0.9 if len(matched) == 1 else 0.7))
        else:
            ordered = sorted(scores, key=scores.get, reverse=True)
            margin = scores[ordered[0]] - scores[ordered[1]]
            results.append((ordered[0], round(min(0.75, 0.3 + margin * 3), 2)))
    return results
