"""Drives the running application on the demo sites and saves real output for the documentation.

Needs: demo sites, AI service, backend (MONGODB_URI ending /seo_demo), frontend, and a GEMINI_API_KEY.
    pip install playwright pillow pymongo && playwright install chromium
    python tests/capture_evidence.py
"""
import json
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright
from pymongo import MongoClient

ROOT = Path(__file__).parents[1]
SHOTS, EXAMPLES = ROOT / "screenshots", ROOT / "docs" / "examples"
API, UI = "http://localhost:8080/api", "http://localhost:5173"
EXAMPLES.mkdir(parents=True, exist_ok=True)
SHOTS.mkdir(exist_ok=True)


def call(path, body=None, method=None, raw=False):
    request = urllib.request.Request(API + path, None if body is None else json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(request, timeout=600) as response:
        text = response.read().decode()
    return text if raw else json.loads(text)


def save(name, value):
    (EXAMPLES / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def trim(value, items=3, chars=160):
    """Shortens long lists and strings so samples stay readable."""
    if isinstance(value, dict):
        return {k: trim(v, items, chars) for k, v in value.items()}
    if isinstance(value, list):
        more = [f"... {len(value) - items} more"] if len(value) > items else []
        return [trim(v, items, chars) for v in value[:items]] + more
    if isinstance(value, str) and len(value) > chars:
        return value[:chars] + "..."
    return value


volumes = {}
for line in (ROOT / "datasets" / "sample_keyword_volumes.csv").read_text().splitlines()[1:]:
    keyword, volume = line.rsplit(",", 1)
    volumes[keyword] = int(volume)

request = {"targetUrl": "http://localhost:8001", "competitorUrl": "http://localhost:8002", "volumes": volumes}
started = call("/analyses", request)
while (analysis := call(f"/analyses/{started['id']}"))["status"] == "running":
    time.sleep(1)
assert analysis["status"] == "done" and not analysis["error"], analysis["error"]

briefed = call(f"/analyses/{started['id']}/recommendations/0/brief", method="POST")["recommendations"][0]
draft = {"title": "Green tea", "keywords": ["green tea"], "intent": "transactional",
         "text": "# Green tea\n" + "Buy green tea because our green tea is the green tea for green tea fans. " * 3}

save("api_start_analysis.json", {"request": {"method": "POST", "path": "/api/analyses", "body": request},
                                 "response": started})
save("api_check_draft.json", {"request": {"method": "POST", "path": "/api/evaluate", "body": draft},
                              "response": call("/evaluate", draft)})
save("crawler_output.json", trim(analysis["pages"][0], items=5))
save("audit_issues.json", analysis["issues"][:5])
save("keyword_clusters.json", analysis["clusters"])
save("competitor_gap.json", {"gapKeywords": [k for k in analysis["keywords"] if k["status"] != "covered"][:8],
                             "recommendations": [{k: v for k, v in r.items() if k != "brief"}
                                                 for r in analysis["recommendations"][:3]]})
save("content_brief.json", {"topic": briefed["title"], **briefed["brief"]})
(ROOT / "reports" / "sample_audit_report.md").write_text(
    call(f"/analyses/{started['id']}/report", raw=True), encoding="utf-8")

database = MongoClient("mongodb://localhost:27017")["seo_demo"]
call(f"/analyses/{started['id']}/issues", {"key": analysis["issues"][0]["key"], "status": "fixed"}, "PUT")
document = database.analyses.find_one({"_id": started["id"]})
document["createdAt"] = document["createdAt"].isoformat()
save("mongodb_analysis.json", trim(document, items=1, chars=100))
save("mongodb_issue_status.json", database.issueStatus.find_one())

# a second run gives the History tab something to compare
second = call("/analyses", request)
while call(f"/analyses/{second['id']}")["status"] == "running":
    time.sleep(1)

frames = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 860})

    def shot(name):
        page.wait_for_timeout(900)
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=SHOTS / f"{name}.png")
        frames.append(SHOTS / f"{name}.png")

    page.goto(UI)
    page.fill("input[placeholder^='Your website']", request["targetUrl"])
    page.fill("input[placeholder^='Competitor']", request["competitorUrl"])
    page.click("text=Analyse")
    page.wait_for_selector("text=Do these first", timeout=300000)
    shot("01-overview")
    for index, tab in enumerate(["Issues", "Keywords", "Competitor Gap", "Links", "History"], start=2):
        page.click(f"nav >> text={tab}")
        shot(f"0{index}-{tab.lower().replace(' ', '-')}")
    page.click("nav >> text=Content Studio")
    page.locator("button:has-text('Generate brief')").first.click()
    page.wait_for_selector("text=attempt(s)", timeout=300000)
    shot("07-content-brief")
    page.fill("input[placeholder='Page title']", draft["title"])
    page.fill("input[placeholder^='Target keywords']", "green tea")
    page.fill("textarea", draft["text"])
    page.click("text=Check quality")
    page.wait_for_selector("text=Overall")
    page.locator("text=Overall").scroll_into_view_if_needed()
    page.screenshot(path=SHOTS / "08-guardrails.png")
    frames.append(SHOTS / "08-guardrails.png")
    browser.close()

images = [Image.open(f).convert("RGB").resize((960, 645)) for f in frames]
images[0].save(ROOT / "demo" / "demo.gif", save_all=True, append_images=images[1:], duration=2500, loop=0,
               optimize=True)
print("captured", len(frames), "screenshots; health", analysis["health"], "issues", len(analysis["issues"]),
      "keywords", len(analysis["keywords"]), "recommendations", len(analysis["recommendations"]))
