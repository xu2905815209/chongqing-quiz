#!/usr/bin/env python3
"""Chongqing University quiz site - stdlib only, server-side password gate.

Env: QUIZ_PASSWORD (required), QUIZ_PORT (default 8090), QUIZ_DATA (questions.json path)
"""
import hashlib, hmac, json, os, secrets, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("QUIZ_DATA", os.path.join(BASE, "questions.json"))
PASSWORD = os.environ.get("QUIZ_PASSWORD", "")
SECRET_FILE = os.path.join(BASE, ".secret")
PORT = int(os.environ.get("QUIZ_PORT", "8090"))

if os.path.exists(SECRET_FILE):
    SECRET = open(SECRET_FILE).read().strip()
else:
    SECRET = secrets.token_hex(32)
    with open(SECRET_FILE, "w") as f:
        f.write(SECRET)
    os.chmod(SECRET_FILE, 0o600)

def make_token():
    exp = str(int(time.time()) + 30 * 86400)
    sig = hmac.new(SECRET.encode(), exp.encode(), hashlib.sha256).hexdigest()
    return f"{exp}.{sig}"

def valid_token(tok):
    try:
        exp, sig = tok.split(".", 1)
        if int(exp) < time.time():
            return False
        want = hmac.new(SECRET.encode(), exp.encode(), hashlib.sha256).hexdigest()
        return hmac.compare_digest(sig, want)
    except Exception:
        return False

_cache = {"mtime": None, "data": []}

def load_questions():
    try:
        m = os.path.getmtime(DATA)
    except OSError:
        return []
    if _cache["mtime"] != m:
        try:
            with open(DATA, encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                raw = raw.get("questions") or raw.get("data") or []
            _cache["data"] = raw if isinstance(raw, list) else []
            _cache["mtime"] = m
        except Exception:
            pass
    return _cache["data"]

def load_page():
    with open(os.path.join(BASE, "index.html"), encoding="utf-8") as f:
        return f.read()

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def authed(self):
        c = SimpleCookie(self.headers.get("Cookie", ""))
        return "quiz" in c and valid_token(c["quiz"].value)

    def send_body(self, code, body, ctype="application/json; charset=utf-8", extra=None):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/":
            self.send_body(200, load_page(), "text/html; charset=utf-8")
        elif p == "/api/questions":
            if not self.authed():
                self.send_body(401, '{"error":"unauthorized"}')
            else:
                self.send_body(200, json.dumps(load_questions(), ensure_ascii=False))
        elif p.startswith("/images/"):
            if not self.authed():
                self.send_body(401, '{"error":"unauthorized"}')
            else:
                name = os.path.basename(p)
                fp = os.path.join(BASE, "images", name)
                ext = os.path.splitext(name)[1].lower()
                ctypes = {".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".webp":"image/webp",".gif":"image/gif",".svg":"image/svg+xml"}
                if ext in ctypes and os.path.isfile(fp):
                    with open(fp, "rb") as f:
                        self.send_body(200, f.read(), ctypes[ext])
                else:
                    self.send_body(404, '{"error":"not found"}')
        elif p == "/healthz":
            self.send_body(200, '{"ok":true,"count":%d}' % len(load_questions()))
        else:
            self.send_body(404, '{"error":"not found"}')

    def do_POST(self):
        p = urlparse(self.path).path
        if p != "/login":
            self.send_body(404, '{"error":"not found"}')
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n) or b"{}")
            pw = str(body.get("password", ""))
        except Exception:
            pw = ""
        if PASSWORD and hmac.compare_digest(pw, PASSWORD):
            cookie = f"quiz={make_token()}; Path=/; Max-Age={30*86400}; HttpOnly; Secure; SameSite=Lax"
            self.send_body(200, '{"ok":true}', extra={"Set-Cookie": cookie})
        else:
            time.sleep(0.6)
            self.send_body(401, '{"error":"wrong password"}')

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
