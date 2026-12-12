#!/usr/bin/env python3
"""Checks action=apple_id (Sign in with Apple from the iPhone app) against a throwaway copy of the
API and a stand-in for Apple's public keys: a token signed with the right key, for our app, signs in
and makes one account; a forged signature, another app's token, an expired one, another issuer and a
token with no email are refused. Also checks that a sign-in started from the iPhone app's sign-in
sheet (oauth.php ...&app=vyomastra) ends on vyomastra://signed-in.

    python3 _src/tests/apple_id_test.py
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
import urllib.request

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

SITE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUNDLE = "com.codingcush.vyomastra"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def b64(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def num(n):
    return b64(n.to_bytes((n.bit_length() + 7) // 8, "big"))


def token(claims, key=KEY, kid="k1"):
    head = b64(json.dumps({"alg": "RS256", "kid": kid}).encode())
    body = b64(json.dumps(claims).encode())
    sig = key.sign((head + "." + body).encode(), padding.PKCS1v15(), hashes.SHA256())
    return head + "." + body + "." + b64(sig)


class FakeApple(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        pub = KEY.public_key().public_numbers()
        body = json.dumps({"keys": [{"kty": "RSA", "kid": "k1", "use": "sig", "alg": "RS256",
                                     "n": num(pub.n), "e": num(pub.e)}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def call(base, action, data=None):
    req = urllib.request.Request(base + "/api/?action=" + action,
                                 data=None if data is None else json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def main():
    aport, port = free_port(), free_port()
    apple = http.server.ThreadingHTTPServer(("127.0.0.1", aport), FakeApple)
    threading.Thread(target=apple.serve_forever, daemon=True).start()
    work = tempfile.mkdtemp(prefix="appletest-")
    shutil.copytree(os.path.join(SITE, "api"), os.path.join(work, "api"))
    with open(os.path.join(work, "api", "config.php"), "w") as f:
        f.write("<?php return ['apple' => ['keys_url' => 'http://127.0.0.1:%d/auth/keys'], "
                "'google' => ['id' => 'web.apps.googleusercontent.com', 'secret' => 'x']];" % aport)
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
        good = {"iss": "https://appleid.apple.com", "aud": BUNDLE, "exp": int(time.time()) + 600,
                "sub": "001234.abc", "email": "Pilot@PrivateRelay.AppleID.com", "email_verified": "true"}
        s, b = call(base, "apple_id", {"identity_token": token(good), "name": "Asha", "game": "vyomastra"})
        check("a good Apple token signs in", s == 200 and len(b.get("token", "")) == 64
              and b.get("email") == "pilot@privaterelay.appleid.com")
        first = b.get("token", "")
        req = urllib.request.Request(base + "/api/?action=me", headers={"Authorization": "Bearer " + first})
        me = json.loads(urllib.request.urlopen(req, timeout=20).read())
        check("the session works and keeps the name shared the first time", me.get("email") == "pilot@privaterelay.appleid.com"
              and me.get("social_name") == "Asha")
        s, b = call(base, "apple_id", {"identity_token": token(good)})
        check("signing in again (no name this time) reuses the account", s == 200 and b.get("email") == "pilot@privaterelay.appleid.com"
              and b.get("token") != first)
        s, _ = call(base, "apple_id", {"identity_token": token(good, key=OTHER)})
        check("a token signed with another key is refused", s == 401)
        s, _ = call(base, "apple_id", {"identity_token": token(dict(good, aud="com.someone.else"))})
        check("a token made for another app is refused", s == 401)
        s, _ = call(base, "apple_id", {"identity_token": token(dict(good, exp=int(time.time()) - 5))})
        check("an expired token is refused", s == 401)
        s, _ = call(base, "apple_id", {"identity_token": token(dict(good, iss="https://evil.example"))})
        check("a token from another issuer is refused", s == 401)
        s, _ = call(base, "apple_id", {"identity_token": token(good, kid="nope")})
        check("a token with an unknown key id is refused", s == 401)
        no_mail = dict(good)
        no_mail.pop("email")
        s, _ = call(base, "apple_id", {"identity_token": token(no_mail)})
        check("a token with no email is refused", s == 400)
        s, _ = call(base, "apple_id", {"identity_token": "not-a-token"})
        check("rubbish is refused", s == 401)

        # The iPhone app's Google sign-in sheet: the start keeps app=vyomastra, and a sign-in that
        # does not finish ends on the app's scheme (so the sheet closes) with the reason.
        opener = urllib.request.build_opener(NoRedirect)
        pair = "ab" * 20
        try:
            opener.open(base + "/api/oauth.php?provider=google&pair=%s&app=vyomastra" % pair, timeout=20)
            started = False
        except urllib.error.HTTPError as e:
            started = e.code == 302 and "accounts.google.com" in e.headers.get("Location", "")
            cookie = e.headers.get("Set-Cookie", "").split(";")[0]
        check("the app's Google sign-in starts at Google", started)
        req = urllib.request.Request(base + "/api/oauth.php?state=wrong&code=x", headers={"Cookie": cookie})
        try:
            opener.open(req, timeout=20)
            back = ""
        except urllib.error.HTTPError as e:
            back = e.headers.get("Location", "") if e.code == 302 else ""
        check("a failed sign-in from the app's sheet goes back to vyomastra://", back.startswith("vyomastra://signed-in?ok=0"))
        try:
            opener.open(base + "/api/oauth.php?provider=google&pair=%s&app=evil" % pair, timeout=20)
        except urllib.error.HTTPError as e:
            cookie = e.headers.get("Set-Cookie", "").split(";")[0]
        req = urllib.request.Request(base + "/api/oauth.php?state=wrong&code=x", headers={"Cookie": cookie})
        try:
            page = opener.open(req, timeout=20).read().decode()
            plain = "Sign-in did not finish" in page
        except urllib.error.HTTPError:
            plain = False
        check("an unknown app scheme gets the plain page, never a redirect", plain)
    finally:
        server.terminate()
        apple.shutdown()
        shutil.rmtree(work, ignore_errors=True)
    print("ALL PASS" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
