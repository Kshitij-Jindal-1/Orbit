"""Local bench for the Android TV slice. Bind to loopback only."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from orbit.session import Bench

ROOT = Path(__file__).resolve().parent.parent / "bench"
HOST = "127.0.0.1"
PORT = 8741

_bench = Bench()


def reset_bench() -> None:
    global _bench
    _bench = Bench()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        return

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/state":
            self._json(200, _bench.snapshot())
            return
        if path == "/":
            self._file("index.html", "text/html; charset=utf-8")
            return
        if path == "/app.js":
            self._file("app.js", "text/javascript; charset=utf-8")
            return
        if path == "/app.css":
            self._file("app.css", "text/css; charset=utf-8")
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        self.send_error(404)

    def do_POST(self) -> None:
        site = self.headers.get("Sec-Fetch-Site")
        if site not in (None, "same-origin", "none"):
            self._json(403, {"message": "Cross-site request refused."})
            return
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self._json(400, {"message": "Send JSON."})
            return
        if path == "/api/discover":
            self._json(200, _bench.discover())
            return
        if path == "/api/pair":
            self._json(200, _bench.pair(str(body.get("code", ""))))
            return
        if path == "/api/command":
            self._json(
                200,
                _bench.command(str(body.get("text", "")), bool(body.get("confirmed"))),
            )
            return
        if path == "/api/key":
            self._json(200, _bench.press(str(body.get("key", ""))))
            return
        if path == "/api/reset":
            reset_bench()
            self._json(200, _bench.snapshot())
            return
        self.send_error(404)

    def _json(self, status: int, payload: dict) -> None:
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _file(self, name: str, content_type: str) -> None:
        data = (ROOT / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def serve(host: str = HOST, port: int = PORT) -> None:
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Orbit bench at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    serve()
