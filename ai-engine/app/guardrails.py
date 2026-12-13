"""Checks that stop generated or drafted content being repetitive, off-topic, stuffed or copied."""
from collections import Counter

import numpy as np

from .nlp import embed, sentences, words

DUPLICATE_SIMILARITY = 0.92
RELEVANCE_FLOOR = 0.25
MAX_DENSITY = 0.03
MIN_ALLOWED_USES = 3
COPY_SHINGLE = 8


def repetition(headings, body):
    problems = []
    for label, items in (("heading", headings), ("sentence", [s for s in sentences(body) if len(words(s)) > 4])):
        if len(items) < 2:
            continue
        similarity = np.triu(embed(items) @ embed(items).T, k=1)
        for i, j in zip(*np.where(similarity >= DUPLICATE_SIMILARITY)):
            problems.append(f"Repetitive {label}: '{items[i]}' and '{items[j]}' say the same thing.")
    grams = Counter()
    for sentence in sentences(body):
        tokens = words(sentence)
        grams.update(" ".join(tokens[i:i + 4]) for i in range(len(tokens) - 3))
    problems += [f"Phrase '{g}' repeats {c} times." for g, c in grams.most_common(3) if c > 3]
    return problems[:6]


def relevance(sections, keywords):
    """sections: list of (heading, text). Every section must relate to at least one keyword."""
    if not sections or not keywords:
        return []
    similarity = embed([f"{h}. {t}" for h, t in sections]) @ embed(keywords).T
    return [f"Off-topic section: '{heading}' (similarity {row.max():.2f})."
            for (heading, _), row in zip(sections, similarity) if row.max() < RELEVANCE_FLOOR]


def stuffing(text, keywords):
    tokens = words(text)
    if not tokens:
        return []
    joined = f" {' '.join(tokens)} "
    problems = []
    for keyword in keywords:
        phrase = words(keyword)
        uses = joined.count(f" {' '.join(phrase)} ")
        density = uses * len(phrase) / len(tokens)
        if uses > MIN_ALLOWED_USES and density > MAX_DENSITY:
            problems.append(f"Keyword stuffing: '{keyword}' used {uses} times ({density:.1%} of words).")
    return problems


def copying(text, sources):
    """sources: {url: text}. Flags long verbatim runs taken from competitor or existing pages."""
    def shingles(value):
        tokens = words(value)
        return {" ".join(tokens[i:i + COPY_SHINGLE]) for i in range(len(tokens) - COPY_SHINGLE + 1)}

    mine = shingles(text)
    problems = []
    for url, source in sources.items():
        shared = mine & shingles(source)
        if shared:
            problems.append(f"Copied wording from {url}: '{sorted(shared)[0]}...'")
    return problems[:5]


def check(sections, keywords, sources=None):
    headings = [h for h, _ in sections if h]
    body = "\n".join(t for _, t in sections)
    full = "\n".join(f"{h}. {t}" for h, t in sections)
    report = {
        "repetition": repetition(headings, body),
        "relevance": relevance(sections, keywords),
        "stuffing": stuffing(full, keywords),
        "copying": copying(body, sources or {}),
    }
    return {"passed": not any(report.values()), "checks": report}
