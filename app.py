"""Orchard: a block planner served by the standard library.

The arithmetic lives in orchard.py. This file is the HTTP shell: it serves the
page and answers one JSON endpoint with the numbers for a block.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import orchard as O

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "8200"))

# An example season: 210 daily means, a mild winter rising into summer.
# Bundled so the page has something real to compute on; replace it with your
# own station's daily means in the form.
EXAMPLE_SEASON = [round(11 + 12 * (i / 229.0) + 3 * ((i % 7) / 6.0 - 0.5), 1) for i in range(230)]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj).encode(), "application/json")

    def _file(self, name):
        path = os.path.join(ROOT, name)
        if not os.path.isfile(path):
            return self._json({"error": "not found"}, 404)
        ctype = ("text/html; charset=utf-8" if name.endswith(".html") else
                 "text/css" if name.endswith(".css") else
                 "application/javascript" if name.endswith(".js") else
                 "font/ttf" if name.endswith(".ttf") else "application/octet-stream")
        with open(path, "rb") as fh:
            self._send(200, fh.read(), ctype)

    def do_GET(self):
        p = urlparse(self.path).path
        if p in ("/", "/index.html"):
            return self._file("index.html")
        if p == "/api/season":
            return self._json({"daily_means": EXAMPLE_SEASON})
        if p != "/" and os.path.isfile(os.path.join(ROOT, os.path.basename(p))):
            return self._file(os.path.basename(p))
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/plan":
            return self._json({"error": "not found"}, 404)
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        try:
            result = O.plan(
                float(body.get("width_m", 60)),
                float(body.get("length_m", 80)),
                float(body.get("row_spacing_m", 6)),
                float(body.get("tree_spacing_m", 4)),
                float(body.get("mature_radius_m", 1.8)),
                float(body.get("min_kg", 20)),
                float(body.get("max_kg", 35)),
                [float(t) for t in (body.get("daily_means") or EXAMPLE_SEASON)],
                float(body.get("base_c", 10)),
                float(body.get("target_gdd", 1400)),
            )
        except (TypeError, ValueError) as exc:
            return self._json({"error": str(exc)}, 400)
        return self._json(result)


if __name__ == "__main__":
    print("Orchard on http://127.0.0.1:%d" % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
