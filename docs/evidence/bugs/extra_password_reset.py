"""Ten extra bugs aimed at the new checks in TC-126 and TC-206, chosen after those checks were written.

    .venv/bin/python docs/evidence/bugs/extra_password_reset.py <copy>

They show that each new check can fail. They weren't run against the original tests, so they aren't before-and-after
evidence. Run it on a clean copy (git worktree) that has the improved tests, never on your working folder."""

import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
PYTEST = PROJECT / ".venv/bin/pytest"
GUARD = "        require_allowed_origin();\n"
UPDATE = ("        run($db, 'UPDATE users SET password_salt = ?, password_hash = ? WHERE id = ?', "
          "[$salt, hash_password($password, $salt), $reset['user_id']]);\n")
DELETE_LINK = "        run($db, 'DELETE FROM password_resets WHERE user_id = ?', [$reset['user_id']]);\n"
DELETE_SESSIONS = "        run($db, 'DELETE FROM sessions WHERE user_id = ?', [$reset['user_id']]);\n"
NO_LINK = "        if (!$reset) throw new HttpError(400, $invalidLink);\n"
FORGOT_DELETE = "            run($db, 'DELETE FROM password_resets WHERE user_id = ?', [$user['id']]);\n"
FORGOT_SEND = "        send_json(200, ['message' => 'If an account"
FROM_EVIL = "        if (header_value('Origin') === 'http://evil.example') "


def one(text, old, new):
    assert text.count(old) == 1, (text.count(old), old)
    return text.replace(old, new)


def extra_bugs(source):
    reset_at = source.index("$path === '/api/auth/reset-password'")
    forgot_at = source.index("$path === '/api/auth/forgot-password'")
    reset_unguarded = source[:reset_at] + source[reset_at:].replace(GUARD, "", 1)
    forgot_unguarded = source[:forgot_at] + source[forgot_at:].replace(GUARD, "", 1)
    forgot_guard = source[:forgot_at] + source[forgot_at:].replace(
        GUARD, "        if (!is_allowed_origin()) run($db, 'UPDATE password_resets SET expires_at = 0');\n" + GUARD, 1)
    return {
        "Refused forgot-password adds a second link and keeps the old one":
            one(one(forgot_unguarded, FORGOT_SEND, GUARD + FORGOT_SEND), FORGOT_DELETE, ""),
        "Refused forgot-password expires the existing link": forgot_guard,
        "Refused reset changes the password": one(reset_unguarded, UPDATE, UPDATE + GUARD),
        "Refused reset changes the password and uses up the link": one(reset_unguarded, DELETE_LINK, DELETE_LINK + GUARD),
        "Refused reset changes the password, uses up the link and ends the sessions":
            one(reset_unguarded, DELETE_SESSIONS, DELETE_SESSIONS + GUARD),
        "Refused reset only uses up the link": one(reset_unguarded, NO_LINK, NO_LINK + FROM_EVIL + DELETE_LINK.strip() + "\n" + GUARD),
        "Refused reset only ends the sessions": one(reset_unguarded, NO_LINK, NO_LINK + FROM_EVIL + DELETE_SESSIONS.strip() + "\n" + GUARD),
        "A reset keeps the user's sessions": one(source, DELETE_SESSIONS, ""),
        "A reset leaves the app signed in (the oldest session)": one(source, DELETE_SESSIONS,
            "        run($db, 'DELETE FROM sessions WHERE user_id = ? AND rowid > (SELECT MIN(rowid) FROM sessions WHERE user_id = ?)', "
            "[$reset['user_id'], $reset['user_id']]);\n"),
        "A reset saves a password nobody knows": one(source, UPDATE, UPDATE.replace("($password, $salt)", "($password . 'x', $salt)")),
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
            out = subprocess.run([str(PYTEST), "-q", "-p", "no:cacheprovider", "--tb=short", "-k", "tc_126 or tc_206"],
                                 cwd=copy, capture_output=True, text=True).stdout
            print(f"{name} | {out.strip().splitlines()[-1]} |", re.findall(r"^E   (AssertionError.*)", out, re.M)[:1])
    finally:
        router.write_text(source)


if __name__ == "__main__":
    main()
