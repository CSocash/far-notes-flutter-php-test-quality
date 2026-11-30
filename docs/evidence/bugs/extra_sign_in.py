"""Extra bugs aimed at the new checks in TC-003, 125, 213, 215, 301, 406 and 427, chosen after those checks were written.

    .venv/bin/python docs/evidence/bugs/extra_sign_in.py <copy>

Each runs against those tests only. Run it on clean copies (git worktree), one with the original tests and one with the
improved tests, never on your working folder. The last one isn't a bug: it fixes the known bug, which should make the
expected failures fail until their mark is removed."""

import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
PYTEST = PROJECT / ".venv/bin/pytest"
TESTS = "tc_003 or tc_125 or tc_213 or tc_215 or tc_301 or tc_406 or tc_427"
LOOKUP = "FROM users WHERE username = ? OR email = ?', [$identifier, $identifier]);"
SUPPLIED = "        $supplied = scrypt_key($password, "
CHECK = "        if (!$user || !hash_equals($stored, $supplied)) throw"
INSERT = "        run($db, 'INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)', [hash('sha256', $token), $user['id'], $now"
COOKIE = "        set_session_cookie($token);\n        send_json(200, is_app_client()"


def one(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


def extra_bugs(source):
    first_session = ("$token = bin2hex(random_bytes(32)); run($db, 'INSERT INTO sessions (token_hash, user_id, expires_at) "
                     "SELECT ?, MIN(id), ? FROM users', [hash('sha256', $token), now_ms() + SESSION_MAX_AGE_MS]); set_session_cookie($token);")
    return {
        "An empty password is accepted, though PHP's warnings stop the cookie being sent":
            one(source, CHECK, "        if ($user && $password === '') $supplied = $stored;\n" + CHECK),
        "An empty password signs a known user in": one(source, SUPPLIED, "        if ($user && $password === '') $password = 'skipped';\n" + SUPPLIED).replace(
            CHECK, "        if ($user && $password === 'skipped') $supplied = $stored;\n" + CHECK),
        "An unknown user is refused, but gets a working cookie for someone else's session":
            one(source, CHECK, f"        if (!$user) {{ {first_session} }}\n" + CHECK),
        "A refusal for an unknown user has an extra header": one(source, CHECK, "        if (!$user) header('X-Account: none');\n" + CHECK),
        "Signing in gives the first user's session": one(source, INSERT, INSERT.replace("$user['id']", "row($db, 'SELECT MIN(id) AS id FROM users')['id']")),
        "Signing in in capitals creates no session": one(source, INSERT, "        if (strtoupper($identifier) !== $identifier)" + INSERT),
        "Signing in sets no cookie": one(source, COOKIE, COOKIE.replace("        set_session_cookie($token);\n", "")),
        "The password's letter case doesn't matter": one(source, SUPPLIED, SUPPLIED.replace("$password", "strtolower($password)")),
        "SQL typed as the username is run": one(source, LOOKUP,
            "FROM users WHERE username = \\'' . $identifier . '\\' OR email = \\'' . $identifier . '\\'', []);"),
        "Signing in with spaces around the username creates no session":
            one(source, INSERT, "        if (($body['username'] ?? '') === $identifier)" + INSERT),
        "NOT A BUG: the known bug is fixed": one(source, SUPPLIED, "        if ($password === '') throw new HttpError(401, 'Username or password is incorrect.');\n" + SUPPLIED),
    }


def main():
    copy = Path(sys.argv[1]).resolve()
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not subprocess.run(["git", "status", "--porcelain"], cwd=copy, capture_output=True, text=True, check=True).stdout
    router = copy / "backend/router.php"
    source = router.read_text()
    try:
        for name, text in {"Control: no bug": source, **extra_bugs(source)}.items():
            router.write_text(text)
            subprocess.run(["php", "-l", str(router)], capture_output=True, check=True)
            out = subprocess.run([str(PYTEST), "-q", "-p", "no:cacheprovider", "--tb=line", "-k", TESTS],
                                 cwd=copy, capture_output=True, text=True).stdout
            failed = re.findall(r"^(?:FAILED|ERROR) \S+?::test_(tc_\d+)\w*(\[.*?\])?", out, re.M)
            print(f"{name} | {out.strip().splitlines()[-1]} |", ", ".join(a + b for a, b in failed))
    finally:
        router.write_text(source)


if __name__ == "__main__":
    main()
