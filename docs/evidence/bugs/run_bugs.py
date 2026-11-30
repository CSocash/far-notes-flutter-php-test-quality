"""Runs each deliberate bug against a copy of the project and records which tests fail.

    git worktree add --detach ../baseline-copy baseline
    .venv/bin/python docs/evidence/bugs/run_bugs.py ../baseline-copy docs/evidence/bugs/results-baseline.json

For each bug: the probe must say "no" on the unchanged copy and "yes" with the bug (so the bug is real),
then the whole suite runs (without the device tests) and the failed tests are recorded. The bug is also saved as a
.patch file next to this script. The copy is restored after every bug. Never run it on your working folder."""

import http.client
import json
import os
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
PYTEST = PROJECT / ".venv/bin/pytest"
PORT = 3400
ROUTER = "backend/router.php"
PASSWORD, NEW_PASSWORD = "a long enough password", "a brand new long password"


class Client:
    """A minimal HTTP client with a cookie. It sends paths exactly as given."""

    def __init__(self):
        self.cookie = None

    def call(self, method, path, body=None, **headers):
        connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
        send = {"Content-Type": "application/json", **{k.replace("_", "-"): v for k, v in headers.items()}}
        if self.cookie:
            send["Cookie"] = self.cookie
        connection.request(method, path, None if body is None else json.dumps(body), send)
        res = connection.getresponse()
        text = res.read().decode("utf-8", "replace")
        cookie = res.getheader("Set-Cookie")
        if cookie and not cookie.startswith("study_session=;"):
            self.cookie = cookie.split(";")[0]
        try:
            return res.status, json.loads(text)
        except ValueError:
            return res.status, text


class App:
    """A throwaway server started from the copy, with its own database."""

    def __init__(self, copy):
        self.copy = copy

    def __enter__(self):
        with socket.socket() as s:
            assert s.connect_ex(("127.0.0.1", PORT)) != 0, f"port {PORT} is in use"
        self.dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.dir.name) / "probe.sqlite"
        env = {"PATH": f"{Path.home()}/.config/herd-lite/bin:/usr/bin:/bin:/usr/sbin:/sbin", "HOME": str(Path.home()),
               "PORT": str(PORT), "FAR_NOTES_DB": str(self.db_path), "FAR_NOTES_DISABLE_RATE_LIMIT": "1",
               "PHP_CLI_SERVER_WORKERS": "1"}
        self.process = subprocess.Popen(["sh", "backend/start.sh"], cwd=self.copy, env=env,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", PORT)) == 0:
                    return self
            time.sleep(0.1)
        raise RuntimeError("the throwaway server did not start")

    def __exit__(self, *exc):
        self.process.terminate()
        self.process.wait(timeout=10)
        self.dir.cleanup()

    def sql(self, statement, *values):
        connection = sqlite3.connect(self.db_path, timeout=5)
        with connection:
            rows = connection.execute(statement, values).fetchall()
        connection.close()
        return rows

    def user(self, name):
        client = Client()
        assert client.call("POST", "/api/auth/register", {"username": name, "email": f"{name}@example.test", "password": PASSWORD})[0] == 201
        return client

    def signed_in(self, name):
        client = self.user(name)
        assert client.call("POST", "/api/auth/login", {"username": name, "password": PASSWORD})[0] == 200
        return client

    def token(self, name, expires_in_ms=600_000):
        import hashlib
        import secrets
        token = secrets.token_hex(32)
        self.sql("INSERT INTO password_resets (token_hash, user_id, expires_at) SELECT ?, id, ? FROM users WHERE username = ?",
                 hashlib.sha256(token.encode()).hexdigest(), int(time.time() * 1000) + expires_in_ms, name)
        return token


def reset(token, password=NEW_PASSWORD):
    return Client().call("POST", "/api/auth/reset-password", {"token": token, "password": password})


def sections(client):
    return client.call("GET", "/api/regulations?part=91")[1]


# Probes: True means "the bug happens".
def p_utc(app):
    script = "const c=require(process.argv[1]);process.stdout.write(c.localDate(new Date('2026-06-02T03:30Z')))"
    out = subprocess.run(["node", "-e", script, str(app.copy / "app-core.js")], capture_output=True, text=True, check=True,
                         env={"TZ": "America/New_York", "PATH": os.environ["PATH"]})
    return out.stdout == "2026-06-02"          # the local date is 2026-06-01


def p_min(app):
    return Client().call("POST", "/api/auth/register", {"username": "u", "email": "u@example.test", "password": "a" * 14})[0] == 201


def p_expired_link(app):
    app.user("a")
    return reset(app.token("a", -60_000))[0] == 200


def p_bearer(app):
    app.user("a")
    token = Client().call("POST", "/api/auth/login", {"username": "a", "password": PASSWORD}, X_Far_Notes_Client="app")[1]["token"]
    return Client().call("GET", "/api/regulations?part=91", Authorization=f"Bearer {token}")[0] == 401


def p_bearer_no_origin(app):
    """Refused with no Origin, but still accepted from an app origin and from another website."""
    app.user("a")
    token = Client().call("POST", "/api/auth/login", {"username": "a", "password": PASSWORD}, X_Far_Notes_Client="app")[1]["token"]

    def status(**headers):
        return Client().call("GET", "/api/regulations?part=91", Authorization=f"Bearer {token}", **headers)[0]

    return (status(), status(Origin="capacitor://localhost"), status(Origin="http://evil.example")) == (401, 200, 200)


def p_reuse(app):
    app.user("a")
    token = app.token("a")
    return reset(token)[0] == 200 and reset(token, PASSWORD + " again")[0] == 200


def p_old_link(app):
    app.user("a")
    token = app.token("a")
    Client().call("POST", "/api/auth/forgot-password", {"email": "a@example.test"})
    return reset(token)[0] == 200


def p_email_session(app):
    client = app.user("a")
    client.call("POST", "/api/auth/login", {"username": "a@example.test", "password": PASSWORD})
    return client.call("GET", "/api/regulations?part=91")[0] == 401


def p_user_id(app):
    return "user_id" in sections(app.signed_in("a"))[0]


def p_not_saved(app):
    app.user("a")
    assert reset(app.token("a"))[0] == 200
    return Client().call("POST", "/api/auth/login", {"username": "a", "password": NEW_PASSWORD})[0] == 401


def p_forgot_origin(app):
    app.user("a")
    token = app.token("a")
    status = Client().call("POST", "/api/auth/forgot-password", {"email": "a@example.test"}, Origin="http://evil.example")[0]
    return status == 403 and reset(token)[0] == 400


def p_date_erased(app):
    client = app.signed_in("a")
    path = f"/api/subsections/{sections(client)[0]['subsections'][0]['id']}?part=91"
    client.call("PATCH", path, {"date": "2026-01-02"})
    return client.call("PATCH", path, {"notes": "n"})[1]["date"] == ""


def p_bad_date(app):
    client = app.signed_in("a")
    path = f"/api/subsections/{sections(client)[0]['subsections'][0]['id']}?part=91"
    return client.call("PATCH", path, {"date": "2026-04-31"})[0] == 200


def p_cookie_401(app):
    client = app.user("a")
    status = client.call("POST", "/api/auth/login", {"username": "a", "password": "definitely wrong password"})[0]
    return status == 401 and client.call("GET", "/api/regulations?part=91")[0] == 200


def p_forgot_reveals(app):
    app.user("a")
    known = Client().call("POST", "/api/auth/forgot-password", {"email": "a@example.test"})
    return known != Client().call("POST", "/api/auth/forgot-password", {"email": "nobody@example.test"})


def p_expired_session(app):
    client = app.signed_in("a")
    app.sql("UPDATE sessions SET expires_at = 1000")
    return client.call("GET", "/api/regulations?part=91")[0] == 200


def p_everyone_out(app):
    other = app.signed_in("b")
    app.user("a")
    reset(app.token("a"))
    return other.call("GET", "/api/regulations?part=91")[0] == 401


def p_locked_403(app):
    owner, attacker = app.signed_in("a"), app.signed_in("b")
    locked = next(s for s in sections(owner) if s["isLocked"])
    return attacker.call("PATCH", f"/api/regulations/{locked['id']}?part=91", {"regulation": "x"})[0] == 403


def p_title(app):
    client = app.signed_in("a")
    path = f"/api/subsections/{sections(client)[0]['subsections'][0]['id']}?part=91"
    return client.call("PATCH", path, {"notes": "n", "title": "pwned"})[1]["title"] == "pwned"


def p_other_item(app):
    owner, attacker = app.signed_in("a"), app.signed_in("b")
    item = sections(owner)[0]["subsections"][0]
    return attacker.call("PATCH", f"/api/subsections/{item['id']}?part=91", {"notes": "pwned"})[0] == 200


def p_traversal(app):
    return "declare(strict_types=1)" in str(Client().call("GET", "/../backend/router.php")[1])


def _page(app, heading, fail_saves):
    from playwright.sync_api import sync_playwright
    client = app.signed_in("a")
    created = client.call("POST", "/api/regulations?part=91", {"regulation": heading})[1]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        context.add_cookies([{"name": "study_session", "value": client.cookie.split("=")[1], "url": f"http://127.0.0.1:{PORT}"}])
        context.route(lambda url: not url.startswith(f"http://127.0.0.1:{PORT}/"), lambda route: route.abort())
        page = context.new_page()
        if fail_saves:
            page.route(re.compile(r"/api/subsections/"), lambda r: r.fulfill(status=500, json={"error": "<img class='probe' src=x>"}))
        page.goto(f"http://127.0.0.1:{PORT}/")
        page.get_by_text("Connected to SQLite").wait_for()
        if fail_saves:
            page.get_by_role("button", name="Expand all").click()
            page.get_by_role("checkbox").first.check(force=True)
            page.wait_for_timeout(800)
        found = page.locator("img.probe").count() > 0
        browser.close()
    assert created["regulation"] == heading
    return found


def p_toast(app):
    return _page(app, "91.998 - Probe", True)


def p_heading(app):
    return _page(app, "<img class='probe' src=x> 91.998", False)


BAD_LOGIN = "if (!$user || !hash_equals($stored, $supplied)) throw new HttpError(401, 'Username or password is incorrect.');"
SESSION_INSERT = "run($db, 'INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', [hash('sha256', $token), $user['id'], $now + SESSION_MAX_AGE_MS]);"
FORGOT_ORIGIN = "if ($path === '/api/auth/forgot-password' && $method === 'POST') {\n        require_allowed_origin();\n"
FORGOT_SEND = "        send_json(200, ['message' => 'If an account"
RESET_SELECT = "'SELECT user_id FROM password_resets WHERE token_hash = ? AND expires_at > ?'"
SUB_WHERE = "            WHERE s.id = ? AND r.part = ? AND r.user_id = ?\n        ', [(int) $m[1], $part, $userId]);"
EXISTING = "        $existing = find_regulation($db, $id, $part, $userId);\n"
NOTES = "            $updates[] = 'notes = ?';\n            $values[] = $body['notes'];\n        }\n"
STATIC = "    if (!in_array($path, PUBLIC_PATHS, true) && !in_array($path, TRACKER_PATHS, true)) throw new HttpError(404, 'Not found.');"

# (id, what the bug does, what it's expected to show, probe, [(file, old text, new text)])
BUGS = [
    ("TD-01-1", "Today's date is taken from UTC instead of the user's time zone", "missed", p_utc, [("app-core.js",
        "return new Date(now.getTime() - offset * 60_000).toISOString().slice(0, 10);", "return new Date(now.getTime() - offset * 0).toISOString().slice(0, 10);")]),
    ("TD-02-1", "A 14-character password is accepted", "missed", p_min, [("backend/validation.php",
        "if (char_length($password) < PASSWORD_MIN_LENGTH)", "if (char_length($password) < PASSWORD_MIN_LENGTH - 1)")]),
    ("TD-02-2", "A reset link never expires", "missed", p_expired_link, [(ROUTER, RESET_SELECT,
        "'SELECT user_id FROM password_resets WHERE token_hash = ? AND ? > 0'")]),
    ("TD-03-1", "A bearer token is refused when there is no Origin header, which is what the Flutter app sends", "missed", p_bearer, [(ROUTER,
        "header_value('Authorization'), $m)) return $m[1];", "header_value('Authorization'), $m) && is_app_origin(header_value('Origin'))) return $m[1];")]),
    # Added after TD-03-1 was caught, because TD-03-1 also refuses tokens sent from other websites.
    ("TD-03-2", "A bearer token is refused only when there is no Origin header", "missed", p_bearer_no_origin, [(ROUTER,
        "header_value('Authorization'), $m)) return $m[1];", "header_value('Authorization'), $m) && header_value('Origin') !== '') return $m[1];")]),
    ("TD-04-1", "A reset link can be used more than once", "missed", p_reuse, [(ROUTER,
        "        run($db, 'DELETE FROM password_resets WHERE user_id = ?', [$reset['user_id']]);\n", "")]),
    ("TD-05-1", "Asking for a new reset link doesn't cancel the old one", "missed", p_old_link, [(ROUTER,
        "            run($db, 'DELETE FROM password_resets WHERE user_id = ?', [$user['id']]);\n", "")]),
    ("TD-06-1", "Signing in with an email address answers normally but creates no session", "missed", p_email_session, [(ROUTER,
        SESSION_INSERT, "if (!str_contains($identifier, '@')) " + SESSION_INSERT)]),
    ("API-02-1", "Every section the server returns includes user_id", "missed", p_user_id, [(ROUTER,
        "        'id' => $regulation['id'],\n        'regulation'", "        'id' => $regulation['id'],\n        'user_id' => row($db, 'SELECT user_id FROM regulations WHERE id = ?', [$regulation['id']])['user_id'],\n        'regulation'")]),
    ("API-03-1", "Resetting a password says it worked but doesn't save the new password", "missed", p_not_saved, [(ROUTER,
        "        run($db, 'UPDATE users SET password_salt = ?, password_hash = ? WHERE id = ?', [$salt, hash_password($password, $salt), $reset['user_id']]);\n", "")]),
    ("API-03-2", "Asking for a reset link from another website is refused, but the existing link has already been replaced", "missed", p_forgot_origin, [
        (ROUTER, FORGOT_ORIGIN, FORGOT_ORIGIN.replace("        require_allowed_origin();\n", "")),
        (ROUTER, FORGOT_SEND, "        require_allowed_origin();\n" + FORGOT_SEND)]),
    ("API-03-3", "Saving a note also erases the item's date", "missed", p_date_erased, [(ROUTER, NOTES, NOTES.replace("        }\n",
        "            if (!array_key_exists('date', $body)) {\n                $updates[] = 'date = ?';\n                $values[] = '';\n            }\n        }\n"))]),
    ("API-04-1", "An impossible date is saved", "missed", p_bad_date, [(ROUTER,
        "if (!is_iso_date($body['date'])) throw", "if (!is_string($body['date'])) throw")]),
    ("SEC-01-1", "A wrong password gets 401, but a working session cookie too", "missed", p_cookie_401, [(ROUTER, BAD_LOGIN,
        "if (!$user || !hash_equals($stored, $supplied)) {\n            if ($user) {\n                $token = bin2hex(random_bytes(32));\n                "
        "run($db, 'INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', [hash('sha256', $token), $user['id'], now_ms() + SESSION_MAX_AGE_MS]);\n"
        "                set_session_cookie($token);\n            }\n            throw new HttpError(401, 'Username or password is incorrect.');\n        }")]),
    ("SEC-01-2", "Asking for a reset link answers differently for an unknown email", "missed", p_forgot_reveals, [(ROUTER,
        FORGOT_SEND, "        if (!$user) throw new HttpError(404, 'No account uses that email address.');\n" + FORGOT_SEND)]),
    ("SEC-02-1", "An expired session still works", "missed", p_expired_session, [(ROUTER,
        "if ($session['expires_at'] <= now_ms()) {", "if (false) {")]),
    ("SEC-02-2", "Resetting one password signs out every user", "missed", p_everyone_out, [(ROUTER,
        "run($db, 'DELETE FROM sessions WHERE user_id = ?', [$reset['user_id']]);", "run($db, 'DELETE FROM sessions');")]),
    ("SEC-03-1", "Another user's locked section answers 403 instead of 404", "missed", p_locked_403, [(ROUTER, EXISTING,
        EXISTING + "        $any = row($db, 'SELECT is_locked FROM regulations WHERE id = ?', [$id]);\n"
        "        if ($any && $any['is_locked']) throw new HttpError(403, 'This regulation heading is protected and cannot be edited.');\n")]),
    ("SEC-03-2", "A study item's title can be changed through the API", "missed", p_title, [(ROUTER, NOTES, NOTES +
        "        if (is_string($body['title'] ?? null)) {\n            $updates[] = 'title = ?';\n            $values[] = $body['title'];\n        }\n")]),
    ("SEC-03-3", "Another user's study item can be changed (control)", "caught", p_other_item, [(ROUTER, SUB_WHERE,
        "            WHERE s.id = ? AND r.part = ?\n        ', [(int) $m[1], $part]);")]),
    ("SEC-04-1", "A path containing .. sends the server's own file", "missed", p_traversal, [(ROUTER, STATIC,
        "    $raw = rawurldecode($path);\n    if (str_contains($raw, '..') && is_file(ROOT . '/backend' . $raw)) {\n        readfile(ROOT . '/backend' . $raw);\n        return;\n    }\n" + STATIC)]),
    ("SEC-04-2", "The pop-up message is inserted as HTML", "missed", p_toast, [("app.js", "toast.textContent = message;", "toast.innerHTML = message;")]),
    ("SEC-04-3", "A heading is inserted into the page as HTML (control)", "caught", p_heading, [("app.js",
        '  headingLink.className = "section-heading-link";\n  headingLink.textContent = regulation.regulation;', '  headingLink.className = "section-heading-link";\n  headingLink.innerHTML = regulation.regulation;')]),
]


def git(copy, *args):
    return subprocess.run(["git", *args], cwd=copy, capture_output=True, text=True, check=True).stdout


def run_suite(copy):
    out = subprocess.run([str(PYTEST), "-q", "-p", "no:cacheprovider", "--tb=line"], cwd=copy, capture_output=True, text=True).stdout
    failed = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+?::\w+)", out, re.M)))
    return failed, out.strip().splitlines()[-1]


def main():
    copy, results_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    only = set(sys.argv[3:])
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not git(copy, "status", "--porcelain"), "The copy has changes."
    assert not set(only) - {b[0] for b in BUGS}
    results = []
    for bug_id, what, expected, probe, edits in BUGS:
        if only and bug_id not in only:
            continue
        with App(copy) as app:
            before = probe(app)
        try:
            for name, old, new in edits:
                path = copy / name
                text = path.read_text()
                assert text.count(old) == 1, (bug_id, name, text.count(old))
                path.write_text(text.replace(old, new))
            (HERE / f"{bug_id}.patch").write_text(git(copy, "diff"))
            with App(copy) as app:
                after = probe(app)
            failed, summary = run_suite(copy)
        finally:
            git(copy, "checkout", "--", ".")
        result = {"bug": bug_id, "what": what, "probe_without_bug": before, "probe_with_bug": after, "expected": expected,
                  "result": "caught" if failed else "missed", "failed_tests": failed, "summary": summary}
        results.append(result)
        print(bug_id, f"probe {before}->{after}", result["result"], f"(expected {expected})", summary, failed[:4], flush=True)
    results_path.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
