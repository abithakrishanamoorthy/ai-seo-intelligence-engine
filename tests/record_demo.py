"""Records real results from a running backend for the read-only demo (demo sites must be served)."""
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "http://localhost:8080/api"
OUT = Path(__file__).parents[1] / "frontend" / "src" / "demo" / "data.json"
DRAFT = {"title": "Green tea", "keywords": "green tea", "intent": "transactional",
         "text": "# Green tea\n" + "Buy green tea because our green tea is the green tea for green tea fans. " * 3}


def call(path, body=None, method=None):
    request = urllib.request.Request(API + path, None if body is None else json.dumps(body).encode(),
                                     {"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)


def run():
    started = call("/analyses", {"targetUrl": "http://localhost:8001", "competitorUrl": "http://localhost:8002"})
    while (result := call(f"/analyses/{started['id']}"))["status"] == "running":
        time.sleep(1)
    assert result["status"] == "done" and not result["error"], result["error"]
    return result


run()
analysis = run()
for index in range(3):
    for attempt in range(4):  # the model is sometimes briefly overloaded
        try:
            analysis = call(f"/analyses/{analysis['id']}/recommendations/{index}/brief", method="POST")
            break
        except urllib.error.HTTPError:
            time.sleep(30)
evaluation = call("/evaluate", {**DRAFT, "keywords": [DRAFT["keywords"]]})
history = [r for r in call("/analyses") if r["targetUrl"] == "http://localhost:8001/"][:2]
# only what the dashboard shows
for page in analysis["pages"] + analysis["competitorPages"]:
    page["text"] = ""
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps({"analysis": analysis, "history": history, "draft": DRAFT, "evaluation": evaluation}),
               encoding="utf-8")
print("recorded: health", analysis["health"], "issues", len(analysis["issues"]),
      "briefs", [r["brief"]["status"] for r in analysis["recommendations"] if r.get("brief")], "runs", len(history))
