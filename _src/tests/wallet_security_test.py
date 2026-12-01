#!/usr/bin/env python3
"""Tries to break the shared CC wallet the way a cheater would, against a throwaway copy of
the API (PHP's built-in server + SQLite). Every check must hold.

    python3 _src/tests/wallet_security_test.py

What it attacks: made-up saves, made-up earnings without a session, a session paying
faster than the game can, more than a mission drops, early or extra diamonds, one-time
rewards twice or made up, other players' sessions and op ids, replays, the guest and
offline allowances, the daily limit, overdrafts, two spends at once, odd JSON types, huge
numbers, too many ops, flooding, no or a bad sign-in, GET instead of POST, banned players,
games without rules, and a deleted account coming back.
"""
import concurrent.futures
import json
import os
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FAILS = []


def check(what, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + what + ("" if ok else "   <- " + str(detail)))
    if not ok:
        FAILS.append(what)


class Api:
    def __init__(self, base, work):
        self.base = base
        self.work = work
        self.pool = []

    def ban(self, email):
        """Bans a player straight in the database, as the admin panel does."""
        mysql = os.environ.get("WALLET_TEST_MYSQL", "")
        if mysql:
            dsn, user, password = mysql.split("|")
            name = dsn.split("dbname=")[1].split(";")[0]
            subprocess.run(["mysql", "-u", user, "-p" + password, name, "-e",
                            "UPDATE games_users SET banned = 1 WHERE email = '%s'" % email.replace("'", "")], check=True)
            return
        db = sqlite3.connect(self.database())
        db.execute("UPDATE games_users SET banned = 1 WHERE email = ?", (email,))
        db.commit()
        db.close()

    def database(self):
        """The SQLite file the throwaway API made (see data_folder() in api/lib.php)."""
        return os.path.join(self.data_dir(), "games.sqlite")

    def data_dir(self):
        name = os.path.basename(self.work)
        outside = os.path.join(os.path.dirname(os.path.dirname(self.work)), name + "-data")
        return outside if os.path.isdir(outside) else os.path.join(self.work, "api", "data")

    def clock(self, seconds):
        """Moves the server's clock (tests only: read by now() under the built-in server)."""
        with open(os.path.join(self.work, ".test-clock"), "w") as f:
            f.write(str(int(seconds)))

    def call(self, action, body=None, token=None, method=None, raw=None, query=""):
        url = f"{self.base}/api/index.php?action={action}{query}"
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(url, data=data, method=method or ("POST" if data is not None else "GET"))
        req.add_header("Content-Type", "application/json")
        if token:
            req.add_header("Authorization", "Bearer " + token)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            text = e.read()
            try:
                return e.code, json.loads(text or b"{}")
            except ValueError:
                return e.code, {"raw": text[:200]}

    def user(self):
        """A fresh account. Sign-ups are limited per address (15 minutes), so the accounts
        are made before the clock-sensitive attacks, moving the clock on when told to wait."""
        if self.pool:
            return self.pool.pop()
        return self._register()

    def make_pool(self, count):
        self.pool = []
        shift = 0
        while len(self.pool) < count:
            email = f"p{secrets.token_hex(5)}@example.com"
            code, r = self.call("register", {"email": email, "password": "password-123", "name": "T"})
            if code == 429:
                shift += 1000
                self.clock(shift)
                continue
            assert code == 200, (code, r)
            self.pool.append((r["token"], email))
        return shift

    def _register(self):
        email = f"p{secrets.token_hex(5)}@example.com"
        code, r = self.call("register", {"email": email, "password": "password-123", "name": "T"})
        assert code == 200, (code, r)
        return r["token"], email

    def sync(self, token, ops, game="vyomastra"):
        return self.call("wallet_sync", {"game": game, "ops": ops}, token)

    def balance(self, token):
        return self.call("wallet_get", token=token)[1]

    def run(self, token, level=1):
        code, r = self.call("run_start", {"game": "vyomastra", "level": level}, token)
        assert code == 200 and "earn" in r, (code, r)
        return r["earn"]


def op(coins=0, diamonds=0, reason="play", **extra):
    o = {"id": secrets.token_hex(16), "coins": coins, "diamonds": diamonds, "reason": reason}
    o.update(extra)
    return o


def ok_ids(r):
    return set(r.get("applied", []))


def main():
    work = tempfile.mkdtemp(prefix="walletsec-")
    shutil.copytree(os.path.join(SITE, "api"), os.path.join(work, "api"))
    for f in ("config.php",):
        p = os.path.join(work, "api", f)
        if os.path.exists(p):
            os.remove(p)
    # WALLET_TEST_MYSQL="mysql:host=127.0.0.1;dbname=games_test|user|password": run against an
    # empty MySQL / MariaDB database instead of SQLite (load api/schema.sql into it first).
    mysql = os.environ.get("WALLET_TEST_MYSQL", "")
    if mysql:
        dsn, user, password = mysql.split("|")
        with open(os.path.join(work, "api", "config.php"), "w") as f:
            f.write("<?php\nreturn ['dsn' => %r, 'user' => %r, 'password' => %r];\n" % (dsn, user, password))
        print("(against MySQL: %s)" % dsn)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    env = dict(os.environ, PHP_CLI_SERVER_WORKERS="4")
    server = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", work], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    time.sleep(1.0)
    api = Api(f"http://127.0.0.1:{port}", work)
    try:
        attack(api)
    finally:
        server.terminate()
        shutil.rmtree(api.data_dir(), ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
    print()
    print("WALLET SECURITY: " + ("ALL PASS" if not FAILS else f"{len(FAILS)} FAILED"))
    sys.exit(1 if FAILS else 0)


def attack(api):
    day = 86400
    api.make_pool(20)
    # Live from "after the wallet existed": saves written now are only saves.
    api.clock(2 * day)

    # --- signing in -------------------------------------------------------------------
    code, _ = api.call("wallet_get")
    check("no sign-in: wallet_get refused", code == 401, code)
    code, _ = api.call("wallet_sync", {"game": "vyomastra", "ops": [op(100)]}, token="a" * 64)
    check("made-up session token: refused", code == 401, code)
    code, _ = api.call("wallet_sync", {"game": "vyomastra", "ops": [op(100)]}, token="' OR 1=1 --")
    check("SQL in the token: refused", code == 401, code)
    tok, email = api.user()
    code, _ = api.call("wallet_sync", token=tok, method="GET")
    check("GET for wallet_sync: refused", code == 405, code)

    # --- a made-up save does not print money --------------------------------------------
    api.call("save_put", {"game": "vyomastra", "name": "T", "save": {"coins": 9_000_000, "diamonds": 9_000}}, tok)
    api.call("save_put", {"game": "devbhoomi", "name": "T", "save": {"journey": {"wallet": {"earned": 5_000_000, "owned": {}}}}}, tok)
    b = api.balance(tok)
    check("a save written after the wallet launched is not counted", b == {"coins": 0, "diamonds": 0}, b)

    # --- earnings with no session: only the small offline allowance ------------------------
    code, r = api.sync(tok, [op(20000)])
    check("20,000 coins with no session: refused", code == 200 and not ok_ids(r), r)
    code, r = api.sync(tok, [op(1000), op(500), op(1)])
    check("offline allowance: 1,500 a day, not one more", len(ok_ids(r)) == 2 and api.balance(tok)["coins"] == 1500, r)
    code, r = api.sync(tok, [op(0, 1)])
    check("diamonds with no session: refused", not ok_ids(r), r)

    # --- a session pays at the game's rate, no faster ------------------------------------
    t2, _ = api.user()
    earn = api.run(t2, level=1)
    code, r = api.sync(t2, [op(401, earn=earn)])
    check("401 coins the moment a mission starts (burst is 400): refused", not ok_ids(r), r)
    code, r = api.sync(t2, [op(400, earn=earn)])
    check("400 at once (a boss shower): paid", len(ok_ids(r)) == 1, r)
    api.clock(2 * day + 30)
    code, r = api.sync(t2, [op(1400, earn=earn)])
    check("1,400 more after 30 s (at most 30/s x 1.5 = 1,350 + 400 - 400 paid): refused", not ok_ids(r), r)
    code, r = api.sync(t2, [op(1000, earn=earn)])
    check("1,000 more after 30 s: paid", len(ok_ids(r)) == 1, r)
    api.clock(2 * day + 600)
    code, r = api.sync(t2, [op(1400, earn=earn)])
    check("mission 1 drops ~950 a run (x1.5 x1.8 = 2,565): 2,800 in one run refused", not ok_ids(r), r)

    # --- diamonds: not early, not more than a run gives --------------------------------
    t3, _ = api.user()
    e3 = api.run(t3, level=2)
    code, r = api.sync(t3, [op(0, 3, earn=e3)])
    check("diamonds in the first 40 s of a run: refused", not ok_ids(r), r)
    api.clock(2 * day + 1000)
    code, r = api.sync(t3, [op(0, 10, earn=e3), op(0, 4, earn=e3), op(0, 1, earn=e3)])
    check("14 diamonds a run, not 15", len(ok_ids(r)) == 2 and api.balance(t3)["diamonds"] == 14, r)
    t3b, _ = api.user()
    e3b = api.run(t3b, level=14)
    api.clock(2 * day + 1100)
    code, r = api.sync(t3b, [op(0, 20, earn=e3b), op(0, 4, earn=e3b), op(0, 1, earn=e3b)])
    check("mission 14's boss: 24 diamonds a run, not 25", len(ok_ids(r)) == 2 and api.balance(t3b)["diamonds"] == 24, r)
    code, r = api.call("run_start", {"game": "vyomastra", "level": 15}, t3b)
    check("a run of mission 15 (not built): refused", code == 400, r)

    # --- one-time rewards -------------------------------------------------------------------
    t4, _ = api.user()
    code, r = api.sync(t4, [op(0, 5, key="clear:3")])
    check("first-clear bonus (5 diamonds): paid", len(ok_ids(r)) == 1, r)
    code, r = api.sync(t4, [op(0, 5, key="clear:3")])
    check("the same first-clear bonus again (new op id): refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 5, key="clear:15")])
    check("a mission that does not exist: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 6, key="clear:4")])
    check("more than the bonus: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 15, key="medal:war_ender"), op(0, 15, key="medal:war_ender")])
    check("a medal pays once even twice in one call", len(ok_ids(r)) == 1, r)
    code, r = api.sync(t4, [op(0, 50, key="medal:made_up")])
    check("a made-up medal: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(1000, key="place:Bhowali")], game="devbhoomi")
    check("a place visit pays 50, not 1,000", not ok_ids(r), r)
    code, r = api.sync(t4, [op(50, key="place:Bhowali")], game="devbhoomi")
    check("a place visit (50): paid", len(ok_ids(r)) == 1, r)
    today = int(time.time() + 2 * day + 1000) // day   # the server's day (its clock is shifted)
    code, r = api.sync(t4, [op(150, key=f"daily:{today + 30}")], game="devbhoomi")
    check("a daily bonus for a day a month away: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(150, key=f"daily:{today}")], game="devbhoomi")
    check("today's daily bonus: paid", len(ok_ids(r)) == 1, r)
    code, r = api.sync(t4, [op(0, 5, key="clear:3")], game="devbhoomi")
    check("one game's reward kind in another game: refused", not ok_ids(r), r)
    # The daily wheel: three spins a day, each at most 500 coins or 5 diamonds, each once.
    code, r = api.sync(t4, [op(250, key=f"wheel:{today}.1")])
    check("today's first wheel spin (250 coins): paid", len(ok_ids(r)) == 1, r)
    code, r = api.sync(t4, [op(250, key=f"wheel:{today}.1")])
    check("the same wheel spin again: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 5, key=f"wheel:{today}.2"), op(100, key=f"wheel:{today}.3")])
    check("spins 2 and 3 of the day: paid", len(ok_ids(r)) == 2, r)
    code, r = api.sync(t4, [op(100, key=f"wheel:{today}.4")])
    check("a fourth spin in a day: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(100, key=f"wheel:{today}.0"), op(100, key=f"wheel:{today}"), op(100, key=f"wheel:{today}.1.2")])
    check("wheel keys without a proper spin number: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(501, key=f"wheel:{today + 1}.1")])
    check("a spin paying more than 500 coins: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 6, key=f"wheel:{today + 1}.1")])
    check("a spin paying more than 5 diamonds: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(500, key=f"wheel:{today + 20}.1")])
    check("a spin for a day weeks away: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(500, key=f"wheel:{today}.2")], game="devbhoomi")
    check("Vyomastra's wheel in another game: refused", not ok_ids(r), r)
    code, r = api.sync(t4, [op(0, 12, key="medal:eclipse"), op(0, 5, key="clear:9")])
    check("mission 9's medal and first clear: paid", len(ok_ids(r)) == 2, r)
    places = [op(50, key=f"place:Spot {i}") for i in range(100)]
    code, r = api.sync(t4, places, game="devbhoomi")
    check("at most 80 different places can pay", len(ok_ids(r)) == 79, len(ok_ids(r)))
    code, r = api.sync(t4, [op(50, key="place:<script>alert(1)</script>")], game="devbhoomi")
    check("a key with markup: refused", not ok_ids(r), r)

    # --- someone else's session and op ids ---------------------------------------------------
    t5, _ = api.user()
    t6, _ = api.user()
    e5 = api.run(t5, level=5)
    api.clock(2 * day + 1300)
    code, r = api.sync(t6, [op(300, earn=e5)])
    check("another player's session token: refused", not ok_ids(r), r)
    code, r = api.sync(t5, [op(300, earn=e5)], game="devbhoomi")
    check("a Vyomastra session used for Devbhoomi: refused", not ok_ids(r), r)
    shared = op(300, earn=e5)
    api.sync(t5, [shared])
    before = api.balance(t6)
    code, r = api.sync(t6, [shared])
    check("replaying another player's op id pays nothing", api.balance(t6) == before, r)
    code, r = api.sync(t5, [shared, shared, shared])
    check("replaying one's own op id pays once", api.balance(t5)["coins"] == 300, api.balance(t5))

    # --- guest savings: once, capped ----------------------------------------------------------
    t7, _ = api.user()
    code, r = api.sync(t7, [op(6000, 25, reason="guest")])
    check("guest savings up to 6,000 / 25: paid", len(ok_ids(r)) == 1, r)
    code, r = api.sync(t7, [op(1, reason="guest")])
    check("a second guest top-up: refused", not ok_ids(r), r)
    t8, _ = api.user()
    code, r = api.sync(t8, [op(6001, reason="guest")])
    check("guest savings over the cap: refused", not ok_ids(r), r)

    # --- types and sizes ------------------------------------------------------------------
    t9, _ = api.user()
    odd = [op("500"), op(500.0), op([500]), op({"$gt": 0}), op(True), op(10**30), op(-(10**30)),
           op(5, -5), {"id": "../../etc", "coins": 5}, {"id": 12345, "coins": 5}, op(0, 0)]
    code, r = api.sync(t9, odd)
    check("strings, floats, arrays, objects, booleans, huge and mixed amounts: none paid",
          code == 200 and not ok_ids(r) and api.balance(t9) == {"coins": 0, "diamonds": 0}, r)
    code, r = api.sync(t9, [op(1)] * 101)
    check("more than 100 ops in a call: refused", code == 400, code)
    code, r = api.call("wallet_sync", raw=b"{not json", token=t9)
    check("broken JSON: refused", code == 400, code)
    code, r = api.call("wallet_sync", {"game": "vyomastra", "ops": {"a": op(1)}}, t9)
    check("ops not in a list: refused", code == 400, code)
    code, r = api.call("wallet_sync", {"game": "space-race", "ops": [op(1)]}, t9)
    check("a game the site does not have: refused", code == 400, code)

    # --- overdraft and two spends at once ---------------------------------------------
    t10, _ = api.user()
    api.sync(t10, [op(1000)])   # the offline allowance
    code, r = api.sync(t10, [op(-1001)])
    check("spending more than the balance: refused", not ok_ids(r), r)

    def spend():
        return api.sync(t10, [op(-600)])

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: spend(), range(8)))
    paid = sum(len(ok_ids(r)) for _, r in results if isinstance(r, dict))
    b = api.balance(t10)
    check("8 spends of 600 at once from 1,000: one goes through, no overdraft", paid == 1 and b["coins"] == 400, (paid, b))

    # --- flooding ------------------------------------------------------------------------
    t11, _ = api.user()
    codes = [api.sync(t11, [])[0] for _ in range(45)]
    check("more than 40 wallet calls a minute: refused with 429", codes.count(429) >= 5, codes[-6:])

    # --- the daily limit -----------------------------------------------------------------
    t12, _ = api.user()
    api.clock(10 * day)
    total = 0
    for i in range(12):
        e = api.run(t12, level=5)
        api.clock(10 * day + (i + 1) * 3600)
        _, r = api.sync(t12, [op(5000, earn=e), op(5000, earn=e)])
        total += 5000 * len(ok_ids(r))
    check("Devbhoomi-free daily limit for Vyomastra holds (no more than 120,000 in a day)", api.balance(t12)["coins"] <= 120000, api.balance(t12))

    # --- many sessions at once do not multiply the rate --------------------------------------
    t13, _ = api.user()
    api.clock(20 * day)
    sessions = [api.run(t13, level=lv) for lv in (5, 6, 7)]
    api.clock(20 * day + 300)
    got = 0
    for e in sessions:
        _, r = api.sync(t13, [op(2000, earn=e), op(1500, earn=e)])
        got += sum(o for o, i in ((2000, 0), (1500, 1)) if i < len(ok_ids(r)))
    b = api.balance(t13)["coins"]
    check("three sessions together are held to one rate over 10 minutes (<= 30x1.5x600 + 800)", b <= 30 * 1.5 * 600 + 800, b)

    # --- old sessions die ---------------------------------------------------------------------
    t14, _ = api.user()
    api.clock(30 * day)
    old = api.run(t14, level=8)
    api.clock(30 * day + 13 * 3600)
    _, r = api.sync(t14, [op(100, earn=old)])
    check("a session older than 12 hours: refused", not ok_ids(r), r)

    # --- Devbhoomi rate --------------------------------------------------------------------
    t15, _ = api.user()
    api.clock(40 * day)
    _, s = api.call("play_start", {"game": "devbhoomi"}, t15)
    e15 = s.get("earn", "")
    api.clock(40 * day + 120)
    _, r = api.sync(t15, [op(1000, earn=e15)], game="devbhoomi")
    check("Devbhoomi: 1,000 coins in 2 minutes (3/s + 500): refused", not ok_ids(r), r)
    _, r = api.sync(t15, [op(250, earn=e15)], game="devbhoomi")
    check("Devbhoomi: a 250 fare after 2 minutes: paid", len(ok_ids(r)) == 1, r)
    _, r = api.sync(t15, [op(0, 1, earn=e15)], game="devbhoomi")
    check("Devbhoomi pays no diamonds", not ok_ids(r), r)
    code, _ = api.call("play_start", {"game": "devbhoomi"}, method="POST")
    check("play_start without sign-in: refused", code == 401, code)

    # --- banned players -------------------------------------------------------------------------
    tb, email_b = api.user()
    api.sync(tb, [op(100)])
    api.ban(email_b)
    code, r = api.sync(tb, [op(100)])
    check("a banned player's wallet takes no changes", code == 403, (code, r))

    # --- a deleted account starts from nothing ------------------------------------------------
    t16, email16 = api.user()
    api.clock(50 * day)
    api.sync(t16, [op(1000)])
    api.call("account_delete", {}, t16)
    code, r = api.call("register", {"email": email16, "password": "password-123", "name": "T"})
    t16b = r.get("token")
    b = api.balance(t16b)
    check("a deleted account comes back with an empty wallet", b == {"coins": 0, "diamonds": 0}, b)

    # --- what the server says it refused ------------------------------------------------------
    _, r = api.sync(t16b, [op(0, 9, key="medal:hunter")])
    check("a refusal says why", isinstance(r.get("why"), dict) and "more than the reward" in r["why"].values(), r)


if __name__ == "__main__":
    main()
