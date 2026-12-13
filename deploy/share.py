"""Password gate for showing the app through a temporary tunnel.

Serves the built dashboard and forwards /api to the backend. Because the demo backend may crawl localhost,
only the two bundled demo sites can be analysed through this gate.
"""
import base64
import hmac
import json
import os
import time
import urllib.error
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DIST = Path(__file__).parents[1] / "frontend" / "dist"
BACKEND = "http://localhost:8080"
ALLOWED = {"http://localhost:8001", "http://localhost:8002", ""}
MAX_BODY = 1_000_000
MAX_COSTLY_PER_MINUTE = 6  # analyses and AI briefs, for all visitors together
recent = []


class Gate(SimpleHTTPRequestHandler):
    server_version, sys_version = "gate", ""

    def authorised(self):
        given = self.headers.get("Authorization", "")
        expected = "Basic " + base64.b64encode(f"demo:{os.environ['DEMO_PASSWORD']}".encode()).decode()
        if hmac.compare_digest(given.encode(), expected.encode()):
            return True
        time.sleep(1)  # slows password guessing
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="SEO demo"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def reply(self, status, message):
        body = json.dumps({"message": message}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def forward(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 <= length <= MAX_BODY:
            return self.reply(413, "Request too large")
        body = self.rfile.read(length) if length else None
        path = self.path.split("?")[0]
        if self.command == "POST":
            if path.rstrip("/") == "/api/analyses":
                try:
                    data = json.loads(body)
                    urls = [str(data.get(k) or "").rstrip("/") for k in ("targetUrl", "competitorUrl")]
                except (ValueError, TypeError, AttributeError):
                    return self.reply(400, "Invalid request")
                if not set(urls) <= ALLOWED:
                    return self.reply(403, "This demo only analyses http://localhost:8001 "
                                           "with competitor http://localhost:8002")
            now = time.time()
            recent[:] = [t for t in recent if now - t < 60]
            if len(recent) >= MAX_COSTLY_PER_MINUTE:
                return self.reply(429, "Demo limit reached, try again in a minute")
            recent.append(now)
        request = urllib.request.Request(BACKEND + self.path, body, method=self.command,
                                         headers={"Content-Type": "application/json"})
        try:
            response = urllib.request.urlopen(request, timeout=600)
        except urllib.error.HTTPError as error:
            response = error
        except urllib.error.URLError:
            return self.reply(502, "The backend is not running")
        data = response.read()
        self.send_response(response.status)
        self.send_header("Content-Type", response.headers.get("Content-Type", "application/json"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.authorised():
            return
        if self.path.startswith("/api/"):
            return self.forward()
        super().do_GET()

    def do_POST(self):
        if self.authorised() and self.path.startswith("/api/"):
            self.forward()

    do_PUT = do_POST

    def do_HEAD(self):
        if self.authorised():
            super().do_HEAD()


if __name__ == "__main__":
    if len(os.environ.get("DEMO_PASSWORD", "")) < 12:
        raise SystemExit("Set DEMO_PASSWORD (12 characters or more)")
    ThreadingHTTPServer(("127.0.0.1", 8090), partial(Gate, directory=str(DIST))).serve_forever()
