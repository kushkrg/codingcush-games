#!/usr/bin/env python3
"""Checks action=google_id (the Android "Choose an account" sign-in) against a throwaway copy
of the API and a stand-in for Google's token check: a good token signs in and makes one
account, and tokens made for another app, expired, unverified or unknown are refused.

    python3 _src/tests/google_id_test.py
"""
import base64
import http.server
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIENT = "test-client.apps.googleusercontent.com"


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def token(claims):
    """A token shaped like a JWT whose middle part carries the claims the stand-in returns."""
    part = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")
    return part({"alg": "none"}) + "." + part(claims) + ".sig"


class FakeGoogle(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        raw = (q.get("id_token") or [""])[0]
        try:
            middle = raw.split(".")[1]
            claims = json.loads(base64.urlsafe_b64decode(middle + "=" * (-len(middle) % 4)))
        except Exception:
            claims = None
        if not claims or claims.get("forged"):
            self.send_response(400)
            body = b'{"error":"invalid_token"}'
        else:
            self.send_response(200)
            body = json.dumps(claims).encode()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


def call(base, action, data=None):
    req = urllib.request.Request(base + "/api/?action=" + action,
                                 data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def main():
    gport, port = free_port(), free_port()
    google = http.server.ThreadingHTTPServer(("127.0.0.1", gport), FakeGoogle)
    threading.Thread(target=google.serve_forever, daemon=True).start()
    work = tempfile.mkdtemp(prefix="gidtest-")
    shutil.copytree(os.path.join(SITE, "api"), os.path.join(work, "api"))
    with open(os.path.join(work, "api", "config.php"), "w") as f:
        f.write("<?php return ['google' => ['id' => '%s', 'secret' => 'x', 'endpoints' => "
                "['tokeninfo' => 'http://127.0.0.1:%d/tokeninfo']]];" % (CLIENT, gport))
    server = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", work], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, env=dict(os.environ, PHP_CLI_SERVER_WORKERS="4"))
    time.sleep(1.0)
    base = f"http://127.0.0.1:{port}"
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS  " if cond else "FAIL  ") + name)
        ok = ok and cond

    try:
        good = {"aud": CLIENT, "iss": "https://accounts.google.com", "exp": int(time.time()) + 600,
                "email": "Learner@Example.com", "email_verified": "true", "name": "Asha Rao"}
        s, b = call(base, "providers")
        check("providers gives the public client id", s == 200 and b.get("google_client_id") == CLIENT)

        s, b = call(base, "google_id", {"id_token": token(good)})
        check("a good token signs in", s == 200 and len(b.get("token", "")) == 64 and b.get("email") == "learner@example.com")
        first = b.get("token", "")
        req = urllib.request.Request(base + "/api/?action=me", headers={"Authorization": "Bearer " + first})
        me = json.loads(urllib.request.urlopen(req, timeout=20).read())
        check("the session works and carries the Google name", me.get("email") == "learner@example.com" and me.get("social_name") == "Asha Rao")

        s, b = call(base, "google_id", {"id_token": token(good)})
        check("signing in again reuses the account", s == 200 and b.get("email") == "learner@example.com" and b.get("token") != first)

        s, b = call(base, "google_id", {"id_token": token(good), "game": "vyomastra"})
        check("Vyomastra signs in to the same account", s == 200 and b.get("email") == "learner@example.com")
        s, b = call(base, "google_id", {"id_token": token(good), "game": "no-such-game"})
        check("an unknown game name does not stop a sign-in", s == 200 and b.get("email") == "learner@example.com")

        s, _ = call(base, "google_id", {"id_token": token(dict(good, aud="someone-else.apps.googleusercontent.com"))})
        check("a token made for another app is refused", s == 401)
        s, _ = call(base, "google_id", {"id_token": token(dict(good, exp=int(time.time()) - 5))})
        check("an expired token is refused", s == 401)
        s, _ = call(base, "google_id", {"id_token": token(dict(good, iss="https://evil.example"))})
        check("a token from another issuer is refused", s == 401)
        s, _ = call(base, "google_id", {"id_token": token(dict(good, email="x@example.com", email_verified="false"))})
        check("an unverified email is refused", s == 403)
        s, _ = call(base, "google_id", {"id_token": token(dict(good, forged=True))})
        check("a token Google does not know is refused", s == 401)
        s, _ = call(base, "google_id", {"id_token": "not a token"})
        check("junk is refused", s == 400)
        req = urllib.request.Request(base + "/api/?action=google_id")
        try:
            urllib.request.urlopen(req, timeout=20)
            got = 200
        except urllib.error.HTTPError as e:
            got = e.code
        check("GET is refused", got == 405)
        for _ in range(12):
            call(base, "google_id", {"id_token": token(dict(good, aud="nope"))})
        s, _ = call(base, "google_id", {"id_token": token(good)})
        check("many bad tries are slowed down", s == 429)
    finally:
        server.terminate()
        google.shutdown()
        shutil.rmtree(work, ignore_errors=True)
    print("ALL PASS" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
