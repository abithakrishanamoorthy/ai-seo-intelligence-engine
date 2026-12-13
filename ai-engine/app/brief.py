"""SEO brief and outline generation with a generate -> check -> regenerate loop."""
from pydantic import BaseModel

from . import gemini, guardrails

MAX_ATTEMPTS = 3


class Section(BaseModel):
    heading: str
    summary: str


class Brief(BaseModel):
    title: str
    metaDescription: str
    h1: str
    introduction: str
    outline: list[Section]
    questions: list[str]
    internalLinks: list[str]


def build_prompt(topic, intent, keywords, existing_pages, competitor_headings, feedback):
    prompt = f"""You are an SEO content strategist. Write a content brief for one web page.

Topic: {topic}
Search intent: {intent}
Keywords to cover naturally: {', '.join(keywords)}

Existing pages on this website (suggest internalLinks only from these URLs, do not duplicate their content):
{chr(10).join(f'- {u}: {t}' for u, t in existing_pages.items())}

Topics a competitor covers (cover them in your own words, never copy wording):
{chr(10).join('- ' + h for h in competitor_headings[:15])}

Rules:
- title at most 60 characters, metaDescription 120-155 characters.
- 4 to 7 outline sections, each with a distinct purpose and a 2-3 sentence summary.
- Plain, specific language. Do not repeat a keyword more than twice.
- Do not invent prices, statistics, awards or medical claims.
"""
    if feedback:
        prompt += "\nYour previous attempt failed these checks. Fix every one:\n" + "\n".join(feedback)
    return prompt


def generate(topic, intent, keywords, existing_pages, competitor_headings, sources, llm=gemini.generate_json):
    feedback = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        brief = llm(build_prompt(topic, intent, keywords, existing_pages, competitor_headings, feedback), Brief)
        sections = [(brief["h1"], brief["introduction"])]
        sections += [(s["heading"], s["summary"]) for s in brief["outline"]]
        report = guardrails.check(sections, keywords + [topic], sources)
        feedback = [p for problems in report["checks"].values() for p in problems]
        if report["passed"]:
            break
    brief["internalLinks"] = [u for u in brief["internalLinks"] if u in existing_pages]
    return {"brief": brief, "guardrails": report, "attempts": attempt,
            "status": "passed" if report["passed"] else "needs review"}
