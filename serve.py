#!/usr/bin/env python3
"""Serve the Sanjai Katari portfolio locally.

Root comes from this file's own location, so any clone path works.

    python3 serve.py          # http://localhost:4182
    python3 serve.py 8080

Paths in the page are root-relative, so this runs on any port. Falls back to the
query-encoded filename for vendored CDN assets whose URL included a query string.
"""
import os, re, sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4182


def encoded_name(path, query):
    parts = [re.sub(r'[^A-Za-z0-9._@=~-]', '_', p)[:150]
             for p in unquote(path).strip("/").split("/") if p]
    if not parts:
        return None
    base, ext = os.path.splitext(parts[-1])
    parts[-1] = f"{base}__{re.sub(r'[^A-Za-z0-9._@=~-]', '_', query)[:150]}{ext}"
    return os.path.join(ROOT, *parts)


class Handler(SimpleHTTPRequestHandler):
    def send_response(self, *a, **k):
        super().send_response(*a, **k)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")

    def translate_path(self, path):
        u = urlparse(path)
        clean = unquote(u.path)
        if u.query:
            cand = encoded_name(clean, u.query)
            if cand and os.path.isfile(cand):
                return cand
        local = os.path.join(ROOT, clean.lstrip("/"))
        if os.path.isdir(local) and os.path.isfile(os.path.join(local, "index.html")):
            return os.path.join(local, "index.html")
        if os.path.isfile(local):
            return local
        if not os.path.splitext(local)[1] and os.path.isfile(local + ".html"):
            return local + ".html"
        return local


Handler.extensions_map.update({
    ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
    ".json": "application/json", ".svg": "image/svg+xml", ".webp": "image/webp",
    ".avif": "image/avif", ".woff": "font/woff", ".woff2": "font/woff2",
    ".m3u8": "application/vnd.apple.mpegurl", ".m4s": "video/iso.segment",
    ".mp4": "video/mp4", ".ts": "video/mp2t", ".ico": "image/x-icon",
})

with ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=ROOT)) as s:
    print(f"Sanjai Katari portfolio -> http://localhost:{PORT}", flush=True)
    s.serve_forever()
