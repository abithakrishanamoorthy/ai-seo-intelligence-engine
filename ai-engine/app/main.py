"""Stateless AI service. Only the Spring Boot backend calls it."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import brief, gemini, guardrails, keywords, linking, quality
from .gap import Coverage, recommendations, status_of
from .intent import LOW_CONFIDENCE, INTENTS, classify
from .nlp import words

app = FastAPI(title="SEO AI service")


class AnalyzeRequest(BaseModel):
    target: list[dict]
    competitor: list[dict] = []
    volumes: dict[str, int] = {}


class BriefRequest(BaseModel):
    topic: str
    intent: str
    keywords: list[str]
    existingPages: dict[str, str] = {}
    competitorHeadings: list[str] = []
    sources: dict[str, str] = {}


class EvaluateRequest(BaseModel):
    title: str = ""
    text: str
    keywords: list[str]
    intent: str = "informational"


class Label(BaseModel):
    keyword: str
    intent: str


class Labels(BaseModel):
    labels: list[Label]


def refine_intents(rows):
    """Ask Gemini only about the keywords the rules and embeddings were unsure of. Optional."""
    unsure = [r for r in rows if r["intentConfidence"] < LOW_CONFIDENCE][:60]
    if not unsure or not gemini.available():
        return
    prompt = (f"Classify the search intent of each keyword as one of {INTENTS}.\n"
              + "\n".join(r["keyword"] for r in unsure))
    try:
        answers = {a["keyword"]: a["intent"] for a in gemini.generate_json(prompt, Labels)["labels"]}
    except gemini.LlmUnavailable:
        return
    for row in unsure:
        if answers.get(row["keyword"]) in INTENTS:
            row["intent"], row["intentConfidence"] = answers[row["keyword"]], 0.8


@app.get("/health")
def health():
    return {"status": "ok", "gemini": gemini.available()}


@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    target = [p for p in request.target if p.get("status") == 200]
    competitor = [p for p in request.competitor if p.get("status") == 200]
    ours = keywords.extract_site(target)
    theirs = keywords.extract_site(competitor)
    volumes = {k.lower().strip(): v for k, v in request.volumes.items()}
    # nobody should chase a competitor's brand name
    brand = keywords.brand_words(competitor) - {w for p in target for w in words(keywords.page_text(p))}
    theirs = {k: v for k, v in theirs.items() if not brand & set(words(k))}
    names = sorted(set(ours) | set(theirs) | set(volumes))

    labels, cluster_names = keywords.cluster(names)
    intents = classify(names) if names else []
    target_cov = Coverage(target).score(names)
    comp_cov = Coverage(competitor).score(names)

    rows = []
    for i, name in enumerate(names):
        (t_score, t_url), (c_score, c_url) = target_cov[i], comp_cov[i]
        rows.append({
            "keyword": name, "cluster": labels[i], "intent": intents[i][0], "intentConfidence": intents[i][1],
            "volume": volumes.get(name), "targetCoverage": t_score, "targetUrl": t_url,
            "competitorCoverage": c_score, "competitorUrl": c_url,
            # a gap only exists for keywords the competitor targets (or the user imported)
            "status": status_of(t_score, c_score) if competitor and (name in theirs or name in volumes)
            else "covered",
        })
    refine_intents(rows)

    clusters = [{"id": c, "label": label, "keywords": [r["keyword"] for r in rows if r["cluster"] == c]}
                for c, label in cluster_names.items()]

    scores = {}
    for page in target:
        mine = [k for k, urls in ours.items() if page["url"] in urls]
        intent = next((r["intent"] for r in rows if mine and r["keyword"] == mine[0]), "informational")
        scores[page["url"]] = quality.evaluate(page, mine[:5], intent)

    page_keywords = {p["url"]: [k for k, urls in ours.items() if p["url"] in urls] for p in target}
    return {
        "keywords": rows,
        "clusters": clusters,
        "recommendations": recommendations(rows, {p["url"]: keywords.page_text(p) for p in target})
        if competitor else [],
        "links": linking.suggest(target, page_keywords),
        "quality": [{"url": url, **value} for url, value in scores.items()],
    }


@app.post("/brief")
def make_brief(request: BriefRequest):
    try:
        return brief.generate(request.topic, request.intent, request.keywords, request.existingPages,
                              request.competitorHeadings, request.sources)
    except gemini.LlmUnavailable as error:
        raise HTTPException(status_code=503, detail=str(error))


@app.post("/evaluate")
def evaluate(request: EvaluateRequest):
    """Score a pasted draft and run the guardrails on it. Lines starting with # are headings."""
    sections, heading, body = [], request.title, []
    for line in request.text.splitlines():
        if line.startswith("#"):
            if body:
                sections.append((heading, " ".join(body)))
            heading, body = line.lstrip("# ").strip(), []
        elif line.strip():
            body.append(line.strip())
    if body:
        sections.append((heading, " ".join(body)))
    page = {"url": "draft", "title": request.title, "text": "\n".join(t for _, t in sections),
            "headings": [{"level": 2, "text": h} for h, _ in sections if h]}
    return {"quality": quality.evaluate(page, request.keywords, request.intent),
            "guardrails": guardrails.check(sections, request.keywords)}
