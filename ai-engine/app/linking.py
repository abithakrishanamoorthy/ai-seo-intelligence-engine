"""Internal link suggestions between related pages that are not linked yet."""
from .nlp import embed

SIMILAR_FROM = 0.4
PER_TARGET = 2


def suggest(pages, page_keywords):
    """page_keywords: {url: [keywords]}; the anchor text is the target page's strongest keyword."""
    pages = [p for p in pages if p.get("status", 200) == 200 and "noindex" not in p.get("robots", "")]
    if len(pages) < 2:
        return []
    vectors = embed([f"{p.get('title', '')}. {p.get('text', '')[:800]}" for p in pages])
    similarity = vectors @ vectors.T
    inlinks = {p["url"]: sum(p["url"] in q.get("links", []) for q in pages if q is not p) for p in pages}
    out = []
    for t, target in enumerate(pages):
        sources = [
            (float(similarity[s, t]), source) for s, source in enumerate(pages)
            if s != t and target["url"] not in source.get("links", []) and similarity[s, t] >= SIMILAR_FROM
        ]
        sources.sort(key=lambda item: -item[0])
        anchor = (page_keywords.get(target["url"]) or [target.get("title", target["url"])])[0]
        for score, source in sources[:PER_TARGET]:
            reason = f"Related pages ({score:.0%} similar) with no link; the target has {inlinks[target['url']]} inlink(s)."
            out.append({"from": source["url"], "to": target["url"], "anchor": anchor,
                        "similarity": round(score, 3), "targetInlinks": inlinks[target["url"]], "why": reason})
    return out
