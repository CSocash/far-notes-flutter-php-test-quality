"""Direct access to the TEST database (.test-data/), for setup and checks the API can't do.

Never point this at data/part91.sqlite. The server keeps running while tests write here; SQLite (WAL mode)
handles the two connections."""

import hashlib
import secrets
import sqlite3
import time
from contextlib import closing

RESET_MAX_AGE_MS = 30 * 60 * 1000


def hash_of(token):
    return hashlib.sha256(token.encode()).hexdigest()


class ScratchDatabase:
    def __init__(self, path):
        assert path.parent.name == ".test-data", f"Refusing to touch a non-test database: {path}"
        self.path = path

    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def user_id(self, username):
        with closing(self._connect()) as connection:
            row = connection.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        assert row, f"No user {username} in the test database"
        return row["id"]

    def seed_reset_token(self, username, expires_in_ms=RESET_MAX_AGE_MS):
        """Inserts a reset token the way forgot-password does (only its SHA-256 is stored) and
        returns the raw token, which is what the emailed/console link would carry."""
        token = secrets.token_hex(32)
        user_id = self.user_id(username)
        with closing(self._connect()) as connection, connection:
            connection.execute("DELETE FROM password_resets WHERE user_id = ?", (user_id,))
            connection.execute(
                "INSERT INTO password_resets (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                (hash_of(token), user_id, int(time.time() * 1000) + expires_in_ms),
            )
        return token

    def has_only_reset_token(self, username, token):
        """True when this token's link is the only one the user has. The API never lists reset links."""
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT token_hash FROM password_resets WHERE user_id = ?",
                                      (self.user_id(username),)).fetchall()
        return [row["token_hash"] for row in rows] == [hash_of(token)]

    def reset_links(self, username):
        """The user's reset links: the hash of each token, and when it expires in epoch milliseconds."""
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT token_hash, expires_at FROM password_resets WHERE user_id = ?",
                                      (self.user_id(username),)).fetchall()
        return {row["token_hash"]: row["expires_at"] for row in rows}

    def count_reset_links(self):
        with closing(self._connect()) as connection:
            return connection.execute("SELECT COUNT(*) FROM password_resets").fetchone()[0]

    def session_expiry(self, token):
        """When this session expires in epoch milliseconds, or None when it doesn't exist."""
        with closing(self._connect()) as connection:
            row = connection.execute("SELECT expires_at FROM sessions WHERE token_hash = ?", (hash_of(token),)).fetchone()
        return row and row["expires_at"]

    def set_session_expiry(self, token, expires_in_ms):
        with closing(self._connect()) as connection, connection:
            changed = connection.execute("UPDATE sessions SET expires_at = ? WHERE token_hash = ?",
                                         (int(time.time() * 1000) + expires_in_ms, hash_of(token))).rowcount
        assert changed == 1, "No such session in the test database"
