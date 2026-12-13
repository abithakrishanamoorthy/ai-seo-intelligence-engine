"""Content quality: relevance, search intent, readability and topic coverage, each 0-100 with a reason."""
import textstat

from .gap import Coverage
from .intent import classify
from .nlp import embed


def _scale(similarity, low=0.15, high=0.65):
    return round(100 * min(1.0, max(0.0, (similarity - low) / (high - low))))


def evaluate(page, keywords, intent):
    text = page.get("text", "")
    heading_text = " ".join(h["text"] for h in page.get("headings", []))
    focus = f"{page.get('title', '')} {heading_text}".strip()

    relevance = 0
    if keywords and text:
        relevance = _scale(float((embed([f"{focus}. {text[:1500]}"]) @ embed(keywords).T).max()))

    found, confidence = classify([focus or text[:200]])[0]
    intent_score = 100 if found == intent else round(100 * (1 - confidence))

    flesch = textstat.flesch_reading_ease(text) if text else 0
    readability = round(min(100, max(0, flesch / 60 * 100)))

    covered = []
    if keywords:
        covered = [k for k, (score, _) in zip(keywords, Coverage([page]).score(keywords)) if score >= 0.45]
    coverage = round(100 * len(covered) / len(keywords)) if keywords else 0

    missing = [k for k in keywords if k not in covered]
    scores = {"relevance": relevance, "intent": intent_score, "readability": readability, "coverage": coverage}
    return {
        **scores,
        "overall": round(sum(scores.values()) / 4),
        "reasons": {
            "relevance": "Similarity between the page and its target keywords.",
            "intent": f"Page reads as {found}; target intent is {intent}.",
            "readability": f"Flesch reading ease {flesch:.0f} (60+ is plain English).",
            "coverage": ("All target keywords are addressed." if not missing
                         else "Not addressed: " + ", ".join(missing[:5])),
        },
    }
