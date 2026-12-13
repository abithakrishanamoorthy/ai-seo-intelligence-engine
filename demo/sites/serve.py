"""Serves the demo target on :8001 and the competitor on :8002 (localhost only)."""
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent


def serve(folder, port):
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT / folder))
    ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve, args=("competitor", 8002), daemon=True).start()
    print("target http://localhost:8001  competitor http://localhost:8002", flush=True)
    serve("target", 8001)
