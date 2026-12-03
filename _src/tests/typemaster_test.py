#!/usr/bin/env python3
"""Checks CodingCush Type Master's part of the API (api/typemaster.php) against a throwaway
copy of the site under PHP's built-in server: saving progress from two devices, the weekly
league (joining, ranking, promotion and demotion at the week's end), the limits on reported
XP, the shared wallet rules for the game, and signing one device out.

    python3 _src/tests/typemaster_test.py
"""
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(__file__))
import wallet_security_test as w  # noqa: E402  (the same throwaway-server helpers)

WEEK = 604800


def main():
    work = tempfile.mkdtemp(prefix="tmtest-")
    shutil.copytree(os.path.join(w.SITE, "api"), os.path.join(work, "api"))
    config = os.path.join(work, "api", "config.php")
    if os.path.exists(config):
        os.remove(config)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    server = subprocess.Popen(["php", "-S", f"127.0.0.1:{port}", "-t", work], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, env=dict(os.environ, PHP_CLI_SERVER_WORKERS="4"))
    time.sleep(1.0)
    api = w.Api(f"http://127.0.0.1:{port}", work)
    try:
        run(api)
    finally:
        server.terminate()
        shutil.rmtree(api.data_dir(), ignore_errors=True)
        shutil.rmtree(work, ignore_errors=True)
    print()
    print("TYPE MASTER API: " + ("ALL PASS" if not w.FAILS else f"{len(w.FAILS)} FAILED"))
    sys.exit(1 if w.FAILS else 0)


def run(api):
    check = w.check
    shift = api.make_pool(8)
    a, _ = api.user()
    b, _ = api.user()

    # ---- sign-in is needed
    code, r = api.call("tm_sync", {"rev": 0})
    check("tm_sync needs a sign-in", code == 401, (code, r))
    code, r = api.call("tm_league")
    check("tm_league needs a sign-in", code == 401, (code, r))
    code, r = api.call("tm_sync", token=a, method="GET")
    check("tm_sync refuses GET", code == 405, (code, r))

    # ---- progress: one account, two devices
    code, r = api.call("tm_sync", {"rev": -1}, a)
    check("a new learner has no save and revision 0", code == 200 and r["rev"] == 0 and r.get("save") is None, r)
    check("the answer carries the wallet", r.get("wallet") == {"coins": 0, "diamonds": 0}, r)
    code, r = api.call("tm_sync", {"rev": 0, "save": {"xp": 40, "done": ["u1l1"]}}, a)
    check("device 1 saves at revision 0", code == 200 and r["saved"] and r["rev"] == 1 and "save" not in r, r)
    code, r = api.call("tm_sync", {"rev": 0, "save": {"xp": 10, "done": ["u1l2"]}}, a)
    check("device 2, a revision behind, is not saved and gets the newer save",
          code == 200 and not r["saved"] and r["rev"] == 1 and r["save"] == {"xp": 40, "done": ["u1l1"]}, r)
    code, r = api.call("tm_sync", {"rev": 1, "save": {"xp": 50, "done": ["u1l1", "u1l2"]}}, a)
    check("device 2 saves the joined progress", code == 200 and r["saved"] and r["rev"] == 2, r)
    code, r = api.call("tm_sync", {"rev": 1}, a)
    check("device 1 asks later and receives it", r["rev"] == 2 and r["save"]["done"] == ["u1l1", "u1l2"], r)
    code, r = api.call("tm_sync", {"rev": 2}, a)
    check("nothing is sent when the device is up to date", code == 200 and "save" not in r, r)
    code, r = api.call("save_get", token=a, query="&game=typemaster")
    check("the save is an ordinary games_saves row", code == 200 and r["save"]["xp"] == 50, r)
    code, r = api.call("tm_sync", {"rev": 2, "save": {"blob": "x" * 70000}}, a)
    check("a huge save is never stored", code == 413 or (code == 200 and not r["saved"] and r["rev"] == 2), (code, r))
    code, r = api.call("tm_sync", {"rev": 2, "save": "not an object"}, a)
    check("a save that is not an object is ignored", code == 200 and not r["saved"] and r["rev"] == 2, r)
    code, r = api.call("tm_sync", {"rev": -1}, b)
    check("another account sees none of it", r["rev"] == 0 and r.get("save") is None, r)

    # ---- league: XP limits
    code, r = api.call("tm_league", token=a)
    check("before any XP the learner is in Bronze and not in a group",
          code == 200 and r["tier"] == 1 and r["tier_name"] == "Bronze" and not r["joined"] and r["rows"] == [], r)
    code, r = api.call("tm_sync", {"rev": 2, "xp": 50, "name": "Asha <b>", "avatar": "seal|3|none|cap|1"}, a)
    check("the first XP counts", r["xp_taken"] == 50 and r["week_xp"] == 50, r)
    code, r = api.call("tm_sync", {"rev": 2, "xp": 5000}, a)
    check("XP faster than a learner can earn is cut down", 0 <= r["xp_taken"] <= 70 and r["week_xp"] <= 120, r)
    code, r = api.call("tm_sync", {"rev": 2, "xp": -500}, a)
    check("negative XP does nothing", r["xp_taken"] == 0, r)
    code, r = api.call("tm_sync", {"rev": 2, "xp": "999"}, a)
    check("XP that is not a number does nothing", r["xp_taken"] == 0, r)
    code, r = api.call("tm_league", token=a)
    me = [row for row in r["rows"] if row["me"]]
    check("the learner is on the board with name and avatar",
          r["joined"] and len(me) == 1 and me[0]["name"] == "Asha b" and me[0]["avatar"] == "seal|3|none|cap|1" and not me[0]["bot"], me)
    crew_names = [row["name"] for row in r["rows"] if row["bot"]]
    check("no two practice partners share a name", len(set(crew_names)) == len(crew_names), crew_names)
    check("the group is filled to 20 with marked practice partners",
          len(r["rows"]) == 20 and sum(1 for row in r["rows"] if row["bot"]) == 19, len(r["rows"]))
    check("the board is in XP order", [row["xp"] for row in r["rows"]] == sorted((row["xp"] for row in r["rows"]), reverse=True), r["rows"])
    check("the rank matches the board", r["rows"][r["rank"] - 1]["me"], r["rank"])
    check("the week ends within seven days", 0 < r["ends_at"] - r["now"] <= WEEK, (r["ends_at"], r["now"]))
    code, r = api.call("tm_sync", {"rev": 2, "avatar": "<script>", "name": ""}, a)
    code, r = api.call("tm_league", token=a)
    check("a bad avatar is not stored", [row for row in r["rows"] if row["me"]][0]["avatar"] == "seal|3|none|cap|1", r["rows"][:2])

    # a second learner joins the same group
    api.call("tm_sync", {"rev": 0, "xp": 20, "name": "Ravi"}, b)
    code, r = api.call("tm_league", token=b)
    names = [row["name"] for row in r["rows"] if not row["bot"]]
    check("two learners of one tier share a group", sorted(names) == ["Asha b", "Ravi"] and len(r["rows"]) == 20, names)

    # ---- a day's worth of XP, honestly earned, puts A at the top
    first_week = r["week"]
    for i in range(1, 8):
        api.clock(shift + i * 400)
        api.call("tm_sync", {"rev": 2, "xp": 600}, a)
    code, r = api.call("tm_league", token=a)
    check("steady XP over time adds up", r["xp"] >= 3000, r["xp"])
    check("the daily limit holds", r["xp"] <= 4000, r["xp"])
    check("with that A leads the group", r["rank"] == 1, (r["rank"], r["rows"][:3]))

    # ---- the week turns over
    api.clock(shift + WEEK + 4000)
    code, r = api.call("tm_league", token=a)
    check("a new week: the leader moved up to Silver",
          r["week"] == first_week + 1 and r["tier"] == 2 and r["tier_name"] == "Silver" and not r["joined"], r)
    check("the result of last week is reported once settled",
          r["last"] and r["last"]["week"] == first_week and r["last"]["result"] == "up" and r["last"]["rank"] == 1, r["last"])
    code, r2 = api.call("tm_league", token=a)
    check("asking again changes nothing", r2["tier"] == 2 and r2["last"] == r["last"], r2)
    code, r = api.call("tm_league", token=b)
    check("the learner with 20 XP did not move up", r["tier"] == 1 and r["last"]["result"] in ("stay", "down") and r["last"]["rank"] > 5, r["last"])
    code, r = api.call("tm_sync", {"rev": 2, "xp": 30}, a)
    code, r = api.call("tm_league", token=a)
    check("the new week starts from the XP earned in it", r["joined"] and r["xp"] == 30 and len(r["rows"]) == 20, r["xp"])

    # ---- practice partners are the same for everyone and only ever gain
    c, _ = api.user()
    api.call("tm_sync", {"rev": 0, "xp": 10}, c)
    code, early = api.call("tm_league", token=c)
    api.clock(shift + WEEK + 4000 + 3 * 86400)
    code, late = api.call("tm_league", token=c)
    crew = lambda r: sorted((row["name"], row["xp"]) for row in r["rows"] if row["bot"])  # noqa: E731
    check("practice partners gain XP as the week goes on", sum(x for _, x in crew(late)) > sum(x for _, x in crew(early)), (crew(early)[:3], crew(late)[:3]))

    # ---- a learner at the bottom of a higher tier moves down
    api.clock(shift + 2 * WEEK + 8000)
    code, r = api.call("tm_league", token=a)
    check("30 XP in Silver was near the bottom: back down to Bronze",
          r["tier"] == 1 and r["last"]["result"] == "down", (r["tier"], r["last"]))
    code, r = api.call("tm_league", token=b)
    check("a week without playing changes nothing in Bronze", r["tier"] == 1, r["tier"])

    # ---- the shared wallet takes Type Master's coins by its rules
    d, _ = api.user()
    code, r = api.call("play_start", {"game": "typemaster"}, d)
    check("a play session opens", code == 200 and len(r.get("earn", "")) == 64, r)
    earn = r["earn"]
    r = api.sync(d, [w.op(coins=40, earn=earn)], game="typemaster")[1]
    check("a lesson's coins are paid", r["coins"] == 40, r)
    r = api.sync(d, [w.op(coins=5000, earn=earn)], game="typemaster")[1]
    check("a made-up heap of coins is refused", r["coins"] == 40 and r["refused"], r)
    r = api.sync(d, [w.op(diamonds=2, earn=earn)], game="typemaster")[1]
    check("diamonds in the first seconds are refused", r["diamonds"] == 0, r)
    r = api.sync(d, [w.op(coins=300, reason="guest"), w.op(diamonds=8, reason="guest")], game="typemaster")[1]
    check("a guest's savings join the account", r["coins"] == 340 and r["diamonds"] == 8, r)
    r = api.sync(d, [w.op(coins=600, reason="guest")], game="typemaster")[1]
    check("but only up to the guest allowance", r["coins"] == 340, r)
    r = api.sync(d, [w.op(coins=120, diamonds=8, key="welcome:1")], game="typemaster")[1]
    check("the starting balance is paid", r["coins"] == 460 and r["diamonds"] == 16, r)
    r = api.sync(d, [w.op(coins=120, diamonds=8, key="welcome:1")], game="typemaster")[1]
    check("but only once per account, whatever the device", r["coins"] == 460 and r["refused"], r)
    r = api.sync(d, [w.op(coins=120, key="welcome:2")], game="typemaster")[1]
    check("and there is no second welcome", r["coins"] == 460, r)
    r = api.sync(d, [w.op(coins=-220, diamonds=-8, reason="shop")], game="typemaster")[1]
    check("(back to 240 coins and 8 diamonds)", r["coins"] == 240 and r["diamonds"] == 8, r)
    r = api.sync(d, [w.op(coins=-100, reason="shop")], game="typemaster")[1]
    check("spending works", r["coins"] == 140, r)
    r = api.sync(d, [w.op(coins=-1000, reason="shop")], game="typemaster")[1]
    check("spending more than the balance is refused", r["coins"] == 140, r)
    code, r = api.call("tm_sync", {"rev": 0}, d)
    check("tm_sync reports the same wallet", r["wallet"] == {"coins": 140, "diamonds": 8}, r)
    code, r = api.call("wallet_get", token=d)
    check("and so does every other game", r == {"coins": 140, "diamonds": 8}, r)

    # ---- signing out one device
    e, email = api.user()
    code, r = api.call("login", {"email": email, "password": "password-123"})
    e2 = r["token"]
    code, r = api.call("logout_this", {}, e)
    check("logout_this answers", code == 200, (code, r))
    check("that device is signed out", api.call("tm_sync", {"rev": 0}, e)[0] == 401)
    check("the other device stays signed in", api.call("tm_sync", {"rev": 0}, e2)[0] == 200)

    # ---- deleting the account removes the league rows too
    api.call("tm_sync", {"rev": 0, "xp": 10, "save": {"x": 1}}, e2)
    code, r = api.call("account_delete", {}, e2)
    check("an account with Type Master data can be deleted", code == 200, (code, r))


if __name__ == "__main__":
    main()
