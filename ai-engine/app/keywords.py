"""Keyword extraction from crawled pages and clustering on semantic embeddings."""
import re
from collections import Counter

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from .nlp import embed, ngrams, words

PER_PAGE = 8
# a phrase containing one of these is a slice of a sentence, not something people search for
VERBS = {"is", "are", "was", "were", "be", "been", "has", "have", "had", "can", "will", "run", "runs", "does"}


def is_fragment(phrase, counts):
    """True when the phrase only ever appears as part of one longer phrase."""
    padded = f" {phrase} "
    return any(other != phrase and padded in f" {other} " and counts[other] >= counts[phrase] for other in counts)


def page_text(page):
    headings = " . ".join(h["text"] for h in page.get("headings", []))
    return f"{page.get('title', '')} . {headings} . {page.get('text', '')}"


def extract_page(page, per_page=PER_PAGE):
    """Top phrases of one page: close to the page's meaning, preferring title and heading wording."""
    prominent = " . ".join([page.get("title", "")] + [h["text"] for h in page.get("headings", [])])
    heading_counts = Counter(ngrams(prominent))
    in_headings = set(heading_counts)
    counts = Counter(ngrams(page.get("text", "")))
    repeated = {g for g, c in counts.items() if c >= 2}
    candidates = [g for g in sorted(in_headings | repeated)
                  if not VERBS & set(g.split()) and not is_fragment(g, counts + heading_counts)]
    if not candidates:
        return []
    candidates = sorted(candidates, key=lambda g: (g not in in_headings, -counts[g], g))[:300]
    vectors = embed(candidates)
    page_vector = embed([page_text(page)[:1500]])[0]
    scores = vectors @ page_vector + np.array([0.15 if g in in_headings else 0.0 for g in candidates])
    chosen = []
    for i in np.argsort(-scores):
        # drop near-duplicates of an already chosen phrase
        if all(float(vectors[i] @ vectors[j]) < 0.8 for j in chosen):
            chosen.append(i)
        if len(chosen) == per_page:
            break
    return [candidates[i] for i in chosen]


def brand_words(pages):
    """Words of the site name that titles end with, e.g. 'Matcha guide | Acme'."""
    suffixes = Counter(parts[-1].lower() for page in pages
                       if len(parts := re.split(r"\s[|\-–]\s|\s\|", page.get("title", ""))) > 1)
    return {w for name, count in suffixes.items() if count >= 2 for w in words(name)}


def extract_site(pages):
    """keyword -> list of page URLs it was extracted from."""
    found = {}
    for page in pages:
        for keyword in extract_page(page):
            found.setdefault(keyword, []).append(page["url"])
    return found


def cluster(keywords, max_k=12):
    """K-Means with k picked by silhouette score. Returns (labels, {cluster id: most central keyword})."""
    if not keywords:
        return [], {}
    vectors = embed(keywords)
    n = len(keywords)
    if n < 4:
        labels = np.zeros(n, dtype=int)
    else:
        best_score, labels = -2.0, None
        for k in range(2, min(max_k, n - 1) + 1):
            candidate = KMeans(n_clusters=k, n_init=10, random_state=42).fit_predict(vectors)
            score = silhouette_score(vectors, candidate, metric="cosine")
            if score > best_score:
                best_score, labels = score, candidate
    names = {}
    for c in sorted(set(int(x) for x in labels)):
        members = [i for i in range(n) if labels[i] == c]
        centroid = vectors[members].mean(axis=0)
        names[c] = keywords[max(members, key=lambda i: float(vectors[i] @ centroid))]
    return [int(x) for x in labels], names
