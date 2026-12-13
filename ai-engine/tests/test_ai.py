import csv
from pathlib import Path

from fastapi.testclient import TestClient

from app import brief, gemini, guardrails, keywords
from app.gap import Coverage, recommendations, status_of
from app.intent import classify
from app.main import app

client = TestClient(app)

# hand-labelled; deliberately includes phrases with no modifier word
DATASET = Path(__file__).parents[2] / "datasets" / "intent_labels.csv"
LABELLED = {}
for row in csv.DictReader(DATASET.open(encoding="utf-8")):
    LABELLED.setdefault(row["intent"], []).append(row["phrase"])


def test_intent_accuracy():
    phrases = [p for group in LABELLED.values() for p in group]
    expected = [intent for intent, group in LABELLED.items() for _ in group]
    found = [intent for intent, _ in classify(phrases)]
    wrong = [(p, e, f) for p, e, f in zip(phrases, expected, found) if e != f]
    accuracy = 1 - len(wrong) / len(phrases)
    print(f"\nintent accuracy {accuracy:.0%} on {len(phrases)} phrases; wrong: {wrong}")
    assert accuracy >= 0.85


def page(url, title, text, headings=()):
    return {"url": url, "status": 200, "title": title, "text": text, "links": [], "robots": "",
            "headings": [{"level": 2, "text": h} for h in headings]}


OURS = [page("/green", "Green tea guide", "Green tea is heated after picking. Brew green tea with cooler water.")]
THEIRS = [page("/matcha", "Matcha powder and whisk", "Matcha powder is stone ground. Whisk matcha powder in a bowl.")]


def test_gap_finds_missing_topic():
    ours = Coverage(OURS).score(["matcha powder", "green tea"])
    theirs = Coverage(THEIRS).score(["matcha powder", "green tea"])
    assert status_of(ours[0][0], theirs[0][0]) == "missing"
    assert status_of(ours[1][0], theirs[1][0]) == "covered"


def test_missing_topic_gets_a_new_page_not_an_expansion():
    row = {"keyword": "matcha powder", "status": "missing", "intent": "informational", "volume": None,
           "targetCoverage": 0.3, "competitorCoverage": 1.0, "targetUrl": "/green", "competitorUrl": "/matcha"}
    result = recommendations([row], {"/green": "green tea guide"})
    assert result[0]["action"] == "new_page" and result[0]["url"] == "/matcha-powder"
    assert "competitor" in result[0]["why"]


def test_fragments_and_brand_are_filtered():
    found = keywords.extract_page(page("/a", "Buy loose leaf tea", "We sell tea.", ["Buy loose leaf tea online"]))
    assert "buy loose" not in found
    titles = [page("/1", "Matcha | Steepwell", ""), page("/2", "Oolong | Steepwell", "")]
    assert keywords.brand_words(titles) == {"steepwell"}


GOOD = [("Brewing green tea", "Heat water to just under boiling and steep the leaves briefly."),
        ("Storing tea leaves", "Keep the tin closed, dry and away from sunlight so flavour lasts.")]


def test_guardrails_pass_clean_content():
    assert guardrails.check(GOOD, ["green tea", "tea leaves"])["passed"]


def test_guardrails_catch_stuffing():
    text = "Buy green tea. Our green tea is green tea for green tea fans who love green tea. " * 2
    assert guardrails.check([("Green tea", text)], ["green tea"])["checks"]["stuffing"]


def test_guardrails_catch_repetition():
    sections = [("Brewing green tea", "Use water below boiling for green tea."),
                ("Brewing green tea", "Use water below boiling for green tea.")]
    assert guardrails.check(sections, ["green tea"])["checks"]["repetition"]


def test_guardrails_catch_off_topic_section():
    sections = GOOD + [("Car insurance", "Compare premiums for your vehicle before renewing the policy.")]
    assert guardrails.check(sections, ["green tea"])["checks"]["relevance"]


def test_guardrails_catch_copying():
    source = "Ceremonial grade matcha powder is stone ground from shaded green leaves."
    assert guardrails.check([("Matcha", source)], ["matcha"], {"/competitor": source})["checks"]["copying"]


def fake_brief(intro):
    return {"title": "Green tea", "metaDescription": "About green tea.", "h1": "Green tea", "introduction": intro,
            "outline": [{"heading": "Water temperature", "summary": "Keep water below boiling for a sweet cup."}],
            "questions": [], "internalLinks": ["/green", "/invented"]}


def run_brief(llm):
    return brief.generate("green tea", "informational", ["green tea"], {"/green": "Guide"}, [], {}, llm=llm)


def test_bad_brief_is_regenerated_with_feedback():
    prompts = []
    stuffed = "Green tea green tea green tea green tea green tea green tea."

    def llm(prompt, schema):
        prompts.append(prompt)
        return fake_brief(stuffed if len(prompts) == 1 else "A short guide to brewing a gentle cup.")

    result = run_brief(llm)
    assert result["status"] == "passed" and result["attempts"] == 2
    assert "Keyword stuffing" in prompts[1]
    assert result["brief"]["internalLinks"] == ["/green"]


def test_brief_that_keeps_failing_is_marked_for_review():
    result = run_brief(lambda p, s: fake_brief("Green tea green tea green tea green tea green tea."))
    assert result["status"] == "needs review" and result["attempts"] == brief.MAX_ATTEMPTS


def test_missing_key_gives_503(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.post("/brief", json={"topic": "tea", "intent": "informational", "keywords": ["tea"]})
    assert response.status_code == 503
    assert not gemini.available()


def test_analyze_and_evaluate_endpoints():
    result = client.post("/analyze", json={"target": OURS, "competitor": THEIRS}).json()
    assert any(k["status"] == "missing" for k in result["keywords"])
    assert result["recommendations"]
    draft = {"title": "Green tea", "text": "# Brewing\nUse cooler water for green tea.", "keywords": ["green tea"]}
    assert client.post("/evaluate", json=draft).json()["guardrails"]["passed"]
