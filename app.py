import os, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

KEY = "bayram38-relay"
state = {"upstream": ""}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == "/":
            body = b"relay ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.startswith("/set"):
            q = parse_qs(urlparse(self.path).query)
            if q.get("key", [""])[0] != KEY:
                self.send_response(403); self.end_headers(); return
            state["upstream"] = q.get("url", [""])[0]
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
            return
        if self.path == "/stream":
            up = state["upstream"]
            if not up:
                self.send_response(503); self.end_headers(); return
            try:
                req = urllib.request.Request(up, headers={"User-Agent": "relay"})
                src = urllib.request.urlopen(req, timeout=15)
            except Exception:
                self.send_response(502); self.end_headers(); return
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            try:
                while True:
                    chunk = src.read(8192)
                    if not chunk: break
                    self.wfile.write(chunk)
            except Exception:
                pass
            return
        self.send_response(404); self.end_headers()

port = int(os.environ.get("PORT", "7860"))
ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
