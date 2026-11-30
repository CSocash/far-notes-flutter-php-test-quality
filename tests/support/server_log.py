"""Reads what the shared test server printed, such as reset links: the app has no email, and the database stores only a hash."""

import re

from tests.support.server import TEST_DATA

LOG_PATH = TEST_DATA / "far-notes-test.log"


def log_text():
    assert LOG_PATH.exists(), (f"{LOG_PATH} doesn't exist, so this test can't read the server's output. It exists only when "
                               "pytest starts the test server itself; stop any server already running on port 3100.")
    return LOG_PATH.read_text()


def reset_tokens(email):
    """The tokens in the reset links printed for this email address, oldest first."""
    pattern = rf"Password reset link for {re.escape(email)} .*?/reset-password#token=([a-f0-9]{{64}})"
    return re.findall(pattern, log_text(), re.DOTALL)
