#!/usr/bin/env python3
"""End-to-end test of the invitation (index.html) and the guest manager (admin.html).

It serves the site on a local port, stands in for the Firebase guest book, and drives both
pages in headless Chrome exactly as a host and a guest would use them.

    python3 tests/run_e2e.py

Nothing leaves this computer: the pages are served with the Google addresses pointed back at
the local stand-in, and the real guest list in your own browser is never touched.
"""
import html
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL, PASSWORD, TOKEN = "admin@example.com", "correct-horse", "test-token"
ALLOWED_FIELDS = {"guest", "note", "updatedAt", "events"}   # what the README's rules allow


class Mock:
    docs = {}        # the pretend Firestore collection "rsvps"
    private = False  # True = reading needs the admin sign-in
    fail = False     # True = saving a reply fails (to test the WhatsApp fallback)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def log_message(self, *args):
        pass

    # ---- helpers
    def origin(self):
        return "http://%s:%d" % self.server.server_address

    def send_json(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def send_page(self, name, firebase, as_published=False):
        """index.html / admin.html with the outside world swapped for this server."""
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            text = f.read()
        text = re.sub(r'<link href="https://fonts\.googleapis\.com/css2[^>]*>', "", text)
        if as_published:                             # with the real guest book's address; the test page catches whatever it tries to send
            return self.send_text(text)
        for real in ("https://firestore.googleapis.com", "https://identitytoolkit.googleapis.com"):
            text = text.replace(real, self.origin())
        if name == "index.html":
            pid, key = ("test-project", "test-key") if firebase else ("", "")
            text, n1 = re.subn(r'projectId:\s*"[^"]*"', 'projectId: "%s"' % pid, text, count=1)
            text, n2 = re.subn(r'apiKey:\s*"[^"]*"', 'apiKey: "%s"' % key, text, count=1)
            if n1 != 1 or n2 != 1:
                return self.send_error(500, "CONFIG.firebase not found in index.html")
        self.send_text(text)

    def send_text(self, text):
        body = text.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    # ---- routes
    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(url.path)
        query = urllib.parse.parse_qs(url.query)

        if path == "/__mock/reset":
            Mock.docs, Mock.private, Mock.fail = {}, False, False
            return self.send_json(200, {})
        if path == "/__mock/set":
            if "private" in query:
                Mock.private = query["private"][0] == "1"
            if "fail" in query:
                Mock.fail = query["fail"][0] == "1"
            return self.send_json(200, {})
        if path == "/__mock/docs":
            return self.send_json(200, Mock.docs)

        if path.startswith("/v1/projects/"):
            if not path.endswith("/documents/rsvps"):
                return self.send_json(404, {})
            if Mock.private and self.headers.get("Authorization") != "Bearer " + TOKEN:
                return self.send_json(403, {"error": {"status": "PERMISSION_DENIED"}})
            ids = sorted(Mock.docs)
            start = int((query.get("pageToken") or ["0"])[0])
            out = {"documents": [Mock.docs[i] for i in ids[start:start + 2]]}   # 2 per page
            if start + 2 < len(ids):
                out["nextPageToken"] = str(start + 2)
            return self.send_json(200, out)

        if path.startswith("/published/"):           # /published/... = the site exactly as it goes online
            if path == "/published/":
                return self.send_page("index.html", True, as_published=True)
            self.path = path[len("/published"):]
            return super().do_GET()
        firebase = path.startswith("/fb/")           # /fb/... = the site with the guest book on
        rel = path[3:] if firebase else path
        if rel in ("/", "/index.html"):
            return self.send_page("index.html", firebase)
        if rel == "/admin.html":
            return self.send_page("admin.html", firebase)
        if firebase:
            self.path = rel
        return super().do_GET()

    def do_PATCH(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        body = self.read_body()
        m = re.match(r"^/v1/projects/([^/]+)/databases/\(default\)/documents/rsvps/([^/]+)$", path)
        if not m:
            return self.send_json(404, {})
        if Mock.fail:
            return self.send_json(503, {"error": {"status": "UNAVAILABLE"}})
        fields = json.loads(body).get("fields", {})
        if set(fields) - ALLOWED_FIELDS:
            return self.send_json(403, {"error": {"status": "PERMISSION_DENIED"}})
        doc = {"name": "projects/%s/databases/(default)/documents/rsvps/%s" % m.groups(), "fields": fields}
        Mock.docs[m.group(2)] = doc
        return self.send_json(200, doc)

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        body = self.read_body()
        if path == "/v1/accounts:signInWithPassword":
            data = json.loads(body or b"{}")
            if data.get("email") == EMAIL and data.get("password") == PASSWORD:
                return self.send_json(200, {"idToken": TOKEN, "expiresIn": "3600"})
            return self.send_json(400, {"error": {"message": "INVALID_LOGIN_CREDENTIALS"}})
        return self.send_json(404, {})


def main():
    chrome = next((p for p in map(shutil.which, ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")) if p), None)
    if not chrome:
        sys.exit("Chrome or Chromium is needed to run this test.")

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    profile = tempfile.mkdtemp(prefix="nz-e2e-")
    try:
        run = subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--force-prefers-reduced-motion", "--no-first-run", "--no-default-browser-check",
             "--user-data-dir=" + profile, "--enable-logging=stderr", "--window-size=1500,1000",
             "--virtual-time-budget=180000", "--dump-dom", "http://127.0.0.1:%d/tests/e2e.html" % port],
            capture_output=True, text=True, timeout=420)
    finally:
        server.shutdown()
        shutil.rmtree(profile, ignore_errors=True)

    found = re.search(r'<pre id="out">(.*?)</pre>', run.stdout, re.S)
    if not found or not found.group(1).strip():
        print(run.stdout[:1500])
        sys.exit("The test page did not finish.")
    report = json.loads(html.unescape(found.group(1)))

    failed, group = 0, None
    for c in report["checks"]:
        if c["group"] != group:
            group = c["group"]
            print("\n" + group)
        print("  %s %s" % ("✓" if c["ok"] else "✗", c["name"]) + ("" if c["ok"] else "\n      " + c["detail"]))
        failed += not c["ok"]

    crashes = sorted({line.split("CONSOLE", 1)[1].strip()[:300] for line in run.stderr.splitlines()
                      if "CONSOLE" in line and "Uncaught" in line})
    print("\nScript errors in the pages")
    print("  ✓ none" if not crashes else "".join("  ✗ %s\n" % c for c in crashes).rstrip())

    total = len(report["checks"])
    print("\n%d checks, %d failed, %d script errors" % (total, failed, len(crashes)))
    sys.exit(1 if failed or crashes else 0)


if __name__ == "__main__":
    main()
