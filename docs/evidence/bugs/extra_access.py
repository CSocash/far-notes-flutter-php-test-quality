"""Bugs aimed at TC-204 and TC-221, chosen and run against the original tests before those tests were changed,
except the last.

    .venv/bin/python docs/evidence/bugs/extra_access.py <copy>

Each is checked to be real first, then run against TC-204 and TC-221 only. Run it on a clean copy (git worktree), never on
your working folder. SEC-03-1 and SEC-04-1 are in run_bugs.py."""

import http.client
import re
import subprocess
import sys
from pathlib import Path

from run_bugs import App, sections

PROJECT = Path(__file__).resolve().parents[3]
PYTEST = PROJECT / ".venv/bin/pytest"
STATIC = "    if (!in_array($path, PUBLIC_PATHS, true) && !in_array($path, TRACKER_PATHS, true)) throw new HttpError(404, 'Not found.');"
EXISTING = "        $existing = find_regulation($db, $id, $part, $userId);\n"
NOT_FOUND = "        if (!$existing) throw new HttpError(404, 'Regulation not found.');\n"
ANY_OWNER = "        $any = row($db, 'SELECT user_id, is_locked FROM regulations WHERE id = ?', [$id]);\n"
SAVE = "run($db, 'UPDATE regulations SET regulation = ? WHERE id = ?', [(string) (read_json()['regulation'] ?? ''), $id]);"


def send_file(condition, file):
    return f"    if ({condition} && is_file({file})) {{\n        readfile({file});\n        return;\n    }}\n" + STATIC


def raw_get(path, cookie=None):
    connection = http.client.HTTPConnection("127.0.0.1", 3400, timeout=20)
    connection.request("GET", path, headers={"Cookie": cookie} if cookie else {})
    res = connection.getresponse()
    return res.status, res.read()


def rename_other(app, locked):
    owner, attacker = app.signed_in("a"), app.signed_in("b")
    if locked:
        section = next(s for s in sections(owner) if s["isLocked"])
    else:
        section = owner.call("POST", "/api/regulations?part=91", {"regulation": "91.999"})[1]
    attacker.call("PATCH", f"/api/regulations/{section['id']}?part=91", {"regulation": "pwned"})
    return next(s for s in sections(owner) if s["id"] == section["id"])["regulation"] == "pwned"


def p_sqlite(app):
    (app.copy / ".test-data").mkdir(exist_ok=True)
    probe = app.copy / ".test-data/probe.sqlite"
    probe.write_bytes(b"probe")
    try:
        return raw_get("/.test-data/probe.sqlite") == (200, b"probe")
    finally:
        probe.unlink()


def p_backend(app):
    client = app.signed_in("a")
    return raw_get("/backend/start.sh", client.cookie)[0] == 200 and raw_get("/backend/start.sh")[0] == 404


def p_encoded(app):
    return raw_get("/%2e%2e/backend/router.php")[0] == 200 and raw_get("/backend/router.php")[0] == 404


def p_after_page(app):
    return raw_get("/login/../backend/router.php")[0] == 200 and raw_get("/../backend/router.php")[0] == 404


BUGS = {
    "A signed-in user can rename another user's locked section": (lambda app: rename_other(app, True),
        EXISTING, EXISTING + ANY_OWNER + f"        if ($any && $any['user_id'] !== $userId && $any['is_locked']) {SAVE}\n"),
    "A signed-in user can rename another user's added section": (lambda app: rename_other(app, False),
        EXISTING, EXISTING + ANY_OWNER + "        if ($any && !$any['is_locked']) $existing = $any;\n"
        f"        if ($any && !$any['is_locked'] && $any['user_id'] !== $userId) {SAVE}\n"),
    "A refused rename of another user's added section still saves": (lambda app: rename_other(app, False),
        NOT_FOUND, ANY_OWNER + f"        if ($any && !$any['is_locked'] && $any['user_id'] !== $userId) {SAVE}\n" + NOT_FOUND),
    "Any .sqlite file that exists can be downloaded": (p_sqlite, STATIC, send_file("str_ends_with($path, '.sqlite')", "ROOT . $path")),
    "Any file in backend can be downloaded while signed in": (p_backend, STATIC, send_file("$user && str_starts_with($path, '/backend/')", "ROOT . $path")),
    "Only /%2e%2e/ paths get through": (p_encoded, STATIC, send_file("str_starts_with($path, '/%2e%2e/')", "ROOT . substr($path, 7)")),
    # Chosen after TC-221 was changed, to prove its last ".." path.
    "Only .. after an allowed page gets through": (p_after_page, STATIC, send_file("str_starts_with($path, '/login/../')", "ROOT . substr($path, 9)")),
}


def main():
    copy = Path(sys.argv[1]).resolve()
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not subprocess.run(["git", "status", "--porcelain"], cwd=copy, capture_output=True, text=True, check=True).stdout
    router = copy / "backend/router.php"
    source = router.read_text()

    def probe(check):
        with App(copy) as app:
            return check(app)

    def run_tests():
        out = subprocess.run([str(PYTEST), "-q", "-p", "no:cacheprovider", "--tb=line", "-k", "tc_204 or tc_221"],
                             cwd=copy, capture_output=True, text=True).stdout
        failed = re.findall(r"^(?:FAILED|ERROR) \S+?::test_(tc_\d+)\w*(\[.*?\])?", out, re.M)
        return out.strip().splitlines()[-1], ", ".join(a + b for a, b in failed)

    print("Control: no bug |", *run_tests())
    for name, (check, old, new) in BUGS.items():
        assert source.count(old) == 1, (name, source.count(old))
        before = probe(check)
        try:
            router.write_text(source.replace(old, new))
            subprocess.run(["php", "-l", str(router)], capture_output=True, check=True)
            print(f"{name} | real: {before}->{probe(check)} |", *run_tests(), flush=True)
        finally:
            router.write_text(source)


if __name__ == "__main__":
    main()
