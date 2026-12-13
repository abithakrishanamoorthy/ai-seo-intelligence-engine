"""Competitor keyword gap: how well does each site cover each keyword, and what should be built."""
import re
from collections import Counter

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from .nlp import embed, words

MISSING_BELOW = 0.45   # target coverage under this: the topic is absent
WEAK_MARGIN = 0.12     # competitor covers it this much better: weak
EXPAND_WORD_SHARE = 0.6  # expand a page only if it already uses this share of the topic's distinctive words
SAME_TOPIC_DISTANCE = 0.5
MODIFIERS = {"buy", "order", "online", "shop", "best", "review", "reviews", "compared", "price", "cheap", "guide"}


def chunks(page, size=80):
    """Passages of a page: its title, headings and body windows."""
    heading_text = [h["text"] for h in page.get("headings", [])]
    out = [t for t in [page.get("title", "")] + heading_text if t]
    tokens = page.get("text", "").split()
    for i in range(0, len(tokens), size):
        out.append(" ".join(tokens[i:i + size]))
    return out


class Coverage:
    """Best match of a keyword against every passage of a site, plus an exact-phrase bonus."""

    def __init__(self, pages):
        self.passages, self.urls, self.titles = [], [], {}
        for page in pages:
            self.titles[page["url"]] = page.get("title", "")
            for passage in chunks(page):
                self.passages.append(passage)
                self.urls.append(page["url"])
        self.vectors = embed(self.passages)
        self.normalised = [" ".join(words(p)) for p in self.passages]

    def score(self, keywords):
        if not self.passages:
            return [(0.0, None) for _ in keywords]
        similarity = embed(keywords) @ self.vectors.T
        results = []
        for row, keyword in zip(similarity, keywords):
            phrase = re.compile(rf"\b{re.escape(keyword)}\b")
            row = row + np.array([0.2 if phrase.search(p) else 0.0 for p in self.normalised])
            best = int(np.argmax(row))
            results.append((round(float(min(row[best], 1.0)), 3), self.urls[best]))
        return results


def status_of(target_score, competitor_score):
    if target_score < MISSING_BELOW:
        return "missing"
    if competitor_score - target_score >= WEAK_MARGIN:
        return "weak"
    return "covered"


def group_by_topic(rows):
    """Average-linkage clustering with a distance cut, so one topic is not split across several pages."""
    if len(rows) < 2:
        return [rows] if rows else []
    labels = AgglomerativeClustering(n_clusters=None, metric="cosine", linkage="average",
                                     distance_threshold=SAME_TOPIC_DISTANCE
                                     ).fit_predict(embed([r["keyword"] for r in rows]))
    return [[r for r, label in zip(rows, labels) if label == c] for c in sorted(set(labels))]


def central(rows):
    vectors = embed([r["keyword"] for r in rows])
    return rows[int(np.argmax(vectors @ vectors.mean(axis=0)))]


def recommendations(rows, page_texts):
    """Group missing/weak keywords by intent, then by topic, into pages to create or expand."""
    out = []
    gaps = [r for r in rows if r["status"] in ("missing", "weak")]
    # words found in many keywords (the site's general subject, e.g. "tea") do not identify a topic
    frequency = Counter(w for r in rows for w in set(words(r["keyword"])))
    common = {w for w, count in frequency.items() if count > max(3, 0.15 * len(rows))}
    for intent in sorted({r["intent"] for r in gaps}):
        group = [r for r in gaps if r["intent"] == intent]
        for members in group_by_topic(group):
            lead = central(members)
            name = lead["keyword"]
            target_cov = float(np.mean([r["targetCoverage"] for r in members]))
            comp_cov = float(np.mean([r["competitorCoverage"] for r in members]))
            distinctive = {w for r in members for w in words(r["keyword"])} - common - ENGLISH_STOP_WORDS - MODIFIERS
            page = set(words(page_texts.get(lead["targetUrl"], "")))
            expand = bool(distinctive) and len(distinctive & page) / len(distinctive) >= EXPAND_WORD_SHARE
            action = "expand_page" if expand else "new_page"
            slug = "-".join(words(name))
            volume = sum(r["volume"] or 0 for r in members)
            why = (
                f"The competitor covers '{name}' at {comp_cov:.0%} similarity against your {target_cov:.0%} "
                f"across {len(members)} related {intent} keyword(s). "
                + (f"Your page {lead['targetUrl']} already touches the topic, so expanding it avoids two pages "
                   "competing for the same query."
                   if expand else "No existing page is close enough, so this needs its own page.")
            )
            out.append({
                "action": action,
                "title": name.title(),
                "url": lead["targetUrl"] if expand else f"/{slug}",
                "intent": intent,
                "keywords": [r["keyword"] for r in members],
                "targetCoverage": round(target_cov, 3),
                "competitorCoverage": round(comp_cov, 3),
                "volume": volume or None,
                "competitorUrl": lead["competitorUrl"],
                "why": why,
            })
    return out
