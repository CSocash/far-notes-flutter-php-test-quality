"""Bugs for the new tests TC-225, 235, 128, 127, 130 and 223, chosen and run against the suite before those tests existed.

    .venv/bin/python docs/evidence/bugs/extra_sessions_links.py <copy> <results.json> [--aimed-at-new-checks]

Each is checked to be real first, then the whole suite runs (without the device tests). Run it on a clean copy
(git worktree), never on your working folder. The six bugs from run_bugs.py run here too.
"expected" is for the suite without the new tests, or without and with them when two are given."""

import http.client
import json
import subprocess
import sys
import time
from pathlib import Path

from run_bugs import (BUGS, FORGOT_SEND, NEW_PASSWORD, NOTES, PASSWORD, PORT, PROJECT, RESET_SELECT, ROUTER, App, Client, git,
                      reset, run_suite, sections)

ORIGINAL = ("SEC-02-1", "TD-02-2", "TD-04-1", "TD-05-1", "SEC-01-2", "SEC-03-2")
CONTROL = "API-03-1"
LIST = "/api/regulations?part=91"
EXPIRED = "if ($session['expires_at'] <= now_ms()) {"
DELETE_EXPIRED = "        run($db, 'DELETE FROM sessions WHERE token_hash = ?', [hash('sha256', $token)]);\n        return null;"
STORED = "$now + SESSION_MAX_AGE_MS]);"
RESET_AGE = "const RESET_MAX_AGE_MS = 30 * 60 * 1000;"
INVALID = "        if (!$reset) throw new HttpError(400, $invalidLink);\n"
CANCEL = "run($db, 'DELETE FROM password_resets WHERE user_id = ?', [$user['id']]);"
LINK = "/api/auth/forgot-password"


def sign_in(name, **headers):
    client = Client()
    return client, client.call("POST", "/api/auth/login", {"username": name, "password": PASSWORD}, **headers)


def app_token(app, name):
    app.user(name)
    return sign_in(name, X_Far_Notes_Client="app")[1][1]["token"]


def works(name, password):
    return Client().call("POST", "/api/auth/login", {"username": name, "password": password})[0] == 200


def p_app_token(app):
    token = app_token(app, "a")
    app.sql("UPDATE sessions SET expires_at = 1000")
    return Client().call("GET", LIST, Authorization=f"Bearer {token}")[0] == 200


def p_can_save(app):
    client = app.signed_in("a")
    item = sections(client)[0]["subsections"][0]["id"]
    app.sql("UPDATE sessions SET expires_at = 1000")
    return client.call("PATCH", f"/api/subsections/{item}?part=91", {"notes": "n"})[0] == 200


def p_70_days(app):
    app.signed_in("a")
    return app.sql("SELECT expires_at FROM sessions")[0][0] > (time.time() + 60 * 86400) * 1000


def p_signed_out_everywhere(app):
    first = app.signed_in("a")
    app.sql("UPDATE sessions SET expires_at = expires_at - 1")
    second = sign_in("a")[0]
    app.sql("UPDATE sessions SET expires_at = 1000 WHERE expires_at = (SELECT MIN(expires_at) FROM sessions)")
    first.call("GET", LIST)
    return second.call("GET", LIST)[0] == 401


def p_24_hours(app):
    app.user("a")
    Client().call("POST", LINK, {"email": "a@example.test"})
    return app.sql("SELECT expires_at FROM password_resets")[0][0] > (time.time() + 3600) * 1000


def p_expired_changes(app):
    app.user("a")
    return reset(app.token("a", -60_000))[0] == 400 and works("a", NEW_PASSWORD)


def p_all_cancelled(app):
    app.user("a")
    app.user("b")
    token = app.token("b")
    Client().call("POST", LINK, {"email": "a@example.test"})
    return reset(token)[0] == 400


def p_header(app):
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
    connection.request("POST", LINK, '{"email": "nobody@example.test"}')
    res = connection.getresponse()
    res.read()
    return res.getheader("X-Account") == "none"


def p_code(app):
    client = app.signed_in("a")
    path = f"/api/subsections/{sections(client)[0]['subsections'][0]['id']}?part=91"
    return client.call("PATCH", path, {"notes": "n", "code": "zz"})[1]["code"] == "zz"


def p_valid_refused(app):
    app.user("a")
    return reset(app.token("a"))[0] == 400


EXTRA = [
    ("TC-225 new 1: an expired app token still works", "missed", p_app_token, EXPIRED, "if ($session['expires_at'] <= now_ms() && header_value('Authorization') === '') {"),
    ("TC-225 new 2: an expired session can't read, but can save", "missed", p_can_save, EXPIRED, "if ($session['expires_at'] <= now_ms() && $_SERVER['REQUEST_METHOD'] === 'GET') {"),
    ("TC-225 new 3: sessions are stored to last 70 days", "missed", p_70_days, STORED, "$now + 10 * SESSION_MAX_AGE_MS]);"),
    ("TC-225 new 4: finding one expired session signs the person out everywhere", "missed", p_signed_out_everywhere, DELETE_EXPIRED,
        "        run($db, 'DELETE FROM sessions WHERE user_id = ?', [$session['id']]);\n        return null;"),
    ("TC-235 new 1: a reset link lasts 24 hours", "missed", p_24_hours, RESET_AGE, "const RESET_MAX_AGE_MS = 24 * 60 * 60 * 1000;"),
    ("TC-235 new 2: an expired link is refused, but the password changes anyway", "missed", p_expired_changes, INVALID,
        "        if (!$reset && ($late = row($db, 'SELECT user_id FROM password_resets WHERE token_hash = ?', [hash('sha256', $token)]))) {\n"
        "            $salt = new_password_salt();\n            run($db, 'UPDATE users SET password_salt = ?, password_hash = ? WHERE id = ?', "
        "[$salt, hash_password($password, $salt), $late['user_id']]);\n        }\n" + INVALID),
    ("TC-127 new 1: a new link cancels every user's links", "missed", p_all_cancelled, CANCEL, "run($db, 'DELETE FROM password_resets');"),
    ("TC-130 new 1: the answer for an unknown email has an extra header", "missed", p_header, FORGOT_SEND, "        if (!$user) header('X-Account: none');\n" + FORGOT_SEND),
    ("TC-223 new 1: a study item's code can be changed", "missed", p_code, NOTES, NOTES +
        "        if (is_string($body['code'] ?? null)) {\n            $updates[] = 'code = ?';\n            $values[] = $body['code'];\n        }\n"),
    ("Control 1: a valid reset link is refused", "caught", p_valid_refused, RESET_SELECT,
        "'SELECT user_id FROM password_resets WHERE token_hash = ? AND expires_at > ? + 99999999999'"),
]


def p_moves(app):
    client = app.signed_in("a")
    first, second = sections(client)[:2]
    client.call("PATCH", f"/api/subsections/{first['subsections'][0]['id']}?part=91", {"notes": "n", "regulation_id": second["id"]})
    return len(sections(client)[1]["subsections"]) == len(second["subsections"]) + 1


def p_opens_page(app):
    client = app.signed_in("a")
    app.sql("UPDATE sessions SET expires_at = 1000")
    return client.call("GET", "/")[0] == 200


def p_expired_link_signs_out(app):
    client = app.signed_in("a")
    reset(app.token("a", -60_000))
    return client.call("GET", LIST)[0] == 401


def p_logs_unknown(app):
    # The log isn't kept for these throwaway servers, so the bug also leaves a file in the probe's own folder.
    Client().call("POST", LINK, {"email": "nobody@example.test"})
    return (app.db_path.parent / "asked").exists()


def p_sliding(app):
    client = app.signed_in("a")
    soon = int((time.time() + 60) * 1000)
    app.sql("UPDATE sessions SET expires_at = ?", soon)
    client.call("GET", LIST)
    return app.sql("SELECT expires_at FROM sessions")[0][0] > soon


def p_link_grace(app):
    app.user("a")
    return reset(app.token("a", -120_000))[0] == 200


def p_session_grace(app):
    client = app.signed_in("a")
    app.sql("UPDATE sessions SET expires_at = ?", int((time.time() - 10) * 1000))
    return client.call("GET", LIST)[0] == 200


def p_slow(app):
    app.user("a")
    start = time.time()
    Client().call("POST", LINK, {"email": "a@example.test"})
    return time.time() - start > 0.5


# Extra bugs aimed at the new checks, chosen after they were written. Expected: without / with the new tests.
AIMED_AT_NEW_CHECKS = [
    ("Extra 1: an extra field can move a study item to another section", "missed / caught", p_moves, NOTES, NOTES +
        "        if (is_int($body['regulation_id'] ?? null)) {\n            $updates[] = 'regulation_id = ?';\n            $values[] = $body['regulation_id'];\n"
        "            $updates[] = \"code = 'moved'\";\n        }\n"),
    ("Extra 2: an expired session still opens the tracker page", "missed / caught", p_opens_page, EXPIRED,
        "if ($session['expires_at'] <= now_ms() && ($_SERVER['REQUEST_URI'] ?? '') !== '/') {"),
    ("Extra 3: an expired reset link is refused, but signs the person out", "missed / caught", p_expired_link_signs_out, INVALID,
        "        if (!$reset) run($db, 'DELETE FROM sessions WHERE user_id IN (SELECT user_id FROM password_resets WHERE token_hash = ?)', [hash('sha256', $token)]);\n" + INVALID),
    ("Extra 4: asking for a link prints an unknown email in the server's output", "missed / caught", p_logs_unknown, FORGOT_SEND,
        "        if (!$user) { log_line('No account for ' . text_field($body, 'email')); touch(dirname(DATABASE_PATH) . '/asked'); }\n" + FORGOT_SEND),
    ("Extra 5: every use of a session makes it last another 7 days", "missed / missed", p_sliding, "    return $session;\n}",
        "    run($db, 'UPDATE sessions SET expires_at = ? WHERE token_hash = ?', [now_ms() + SESSION_MAX_AGE_MS, hash('sha256', $token)]);\n    return $session;\n}"),
    ("Extra 6: a reset link works for 5 minutes after it expires", "missed / caught", p_link_grace, RESET_SELECT,
        "'SELECT user_id FROM password_resets WHERE token_hash = ? AND expires_at > ? - 300000'"),
    ("Extra 7: a session works for 30 seconds after it expires", "missed / missed", p_session_grace, EXPIRED, "if ($session['expires_at'] <= now_ms() - 30000) {"),
    ("Extra 8: asking for a link takes half a second longer for a known email", "missed / missed", p_slow, FORGOT_SEND,
        "        if ($user) usleep(600000);\n" + FORGOT_SEND),
]


def main():
    copy, results_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not git(copy, "status", "--porcelain"), "The copy has changes."
    by_id = {b[0]: b for b in BUGS}
    bugs = [(b, "missed", by_id[b][3], *by_id[b][4][0][1:]) for b in ORIGINAL] + EXTRA
    bugs.append(("Control 2: " + CONTROL + ", a reset doesn't save the new password", "caught", by_id[CONTROL][3], *by_id[CONTROL][4][0][1:]))
    if "--aimed-at-new-checks" in sys.argv:
        bugs = AIMED_AT_NEW_CHECKS
    failed, summary = run_suite(copy)
    print("Control: no bug |", summary, failed, flush=True)
    results = [{"bug": "none", "failed_tests": failed, "summary": summary}]
    router = copy / ROUTER
    source = router.read_text()
    for name, expected, probe, old, new in bugs:
        assert source.count(old) == 1, (name, source.count(old))
        with App(copy) as app:
            before = probe(app)
        try:
            router.write_text(source.replace(old, new))
            subprocess.run(["php", "-l", str(router)], capture_output=True, check=True)
            with App(copy) as app:
                after = probe(app)
            failed, summary = run_suite(copy)
        finally:
            router.write_text(source)
        results.append({"bug": name, "probe_without_bug": before, "probe_with_bug": after, "expected": expected,
                        "result": "caught" if failed else "missed", "failed_tests": failed, "summary": summary})
        print(name, f"| probe {before}->{after} |", results[-1]["result"], f"(expected {expected}) |", summary, [f.split("::")[1][:11] for f in failed], flush=True)
    results_path.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
