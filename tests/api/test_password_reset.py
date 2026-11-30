import time

import pytest

from tests.support.db import RESET_MAX_AGE_MS, hash_of
from tests.support.messages import BAD_CREDENTIALS, INVALID_RESET_LINK, SIGN_IN_REQUIRED
from tests.support.server_log import log_text, reset_tokens
from tests.support.users import DEFAULT_PASSWORD, sign_in, unique_id

NEW_PASSWORD = "a brand new long passphrase"
OTHER_PASSWORD = "a different long passphrase"
LINK_REQUESTED = {
    "message": "If an account matches that address, a reset link is available in the local server terminal."
}
MINUTE_MS = 60_000
REGULATIONS = "/api/regulations?part=91"


@pytest.fixture
def reset(new_client):
    """Sets a new password from a link, as a signed-out visitor."""
    return lambda token, password: new_client().post("/api/auth/reset-password", data={"token": token, "password": password})


@pytest.fixture
def ask_for_link(new_client):
    return lambda email: new_client().post("/api/auth/forgot-password", data={"email": email})


@pytest.fixture
def assert_password(new_client):
    """Checks which of these passwords signs the user in: only the one that should."""

    def check(user, works, refused):
        client = new_client()
        sign_in(client, user["username"], works)
        assert client.get(REGULATIONS).status == 200
        for password in refused:
            res = new_client().post("/api/auth/login", data={"username": user["username"], "password": password})
            assert res.status == 401, f"{password!r} still signs in"
            assert res.json() == BAD_CREDENTIALS
            assert "set-cookie" not in res.headers

    return check


def assert_link_refused(res):
    assert res.status == 400
    assert res.json() == INVALID_RESET_LINK


def assert_password_updated(res):
    assert res.status == 200
    assert res.json() == {"passwordUpdated": True}


@pytest.fixture
def app_session(new_client, fresh_user):
    """fresh_user signed in the way the Flutter app does: a bearer token, with no cookie and no Origin header."""
    login = new_client().post(
        "/api/auth/login",
        headers={"X-Far-Notes-Client": "app"},
        data={"username": fresh_user["username"], "password": fresh_user["password"]},
    )
    assert login.status == 200, login.text()
    return new_client(extra_http_headers={"Authorization": f"Bearer {login.json()['token']}"})


@pytest.mark.smoke
def test_tc_126_a_password_reset_signs_the_user_out_everywhere(
    new_client, app_session, request_context, fresh_user, other_user, test_db
):
    session_a, session_b = new_client(), new_client()
    for session in (session_a, session_b):
        sign_in(session, fresh_user["username"], fresh_user["password"])
    # Control: everyone is signed in, so a later refusal is caused by the reset.
    for session in (session_a, session_b, app_session, other_user["api"]):
        assert session.get(REGULATIONS).status == 200

    # Hook from the strategy: the reset token is seeded into the test database instead of being
    # read from the server console.
    token = test_db.seed_reset_token(fresh_user["username"])
    res = request_context.post("/api/auth/reset-password", data={"token": token, "password": NEW_PASSWORD})
    assert res.status == 200
    assert res.json() == {"passwordUpdated": True}

    # Every session of this user has ended, on the website and in the app.
    tracker = session_a.get("/", max_redirects=0)
    assert tracker.status == 302
    assert tracker.headers["location"] == "/login"
    for name, session in {"session B": session_b, "the app": app_session}.items():
        refused = session.get(REGULATIONS)
        assert refused.status == 401, name
        assert refused.json() == SIGN_IN_REQUIRED, name

    # Nobody else was signed out.
    assert other_user["api"].get(REGULATIONS).status == 200, "a different user was signed out"

    # The old password no longer works.
    old_password = new_client().post(
        "/api/auth/login", data={"username": fresh_user["username"], "password": DEFAULT_PASSWORD}
    )
    assert old_password.status == 401, "the old password still works"
    assert old_password.json() == BAD_CREDENTIALS
    assert "set-cookie" not in old_password.headers

    # The new password does, and the session it creates is real.
    signed_in_again = new_client()
    sign_in(signed_in_again, fresh_user["username"], NEW_PASSWORD)
    assert signed_in_again.get(REGULATIONS).status == 200


@pytest.mark.smoke
def test_tc_127_a_new_reset_request_cancels_the_previous_link(
    ask_for_link, reset, assert_password, fresh_user, other_user, test_db
):
    others_link = test_db.seed_reset_token(other_user["username"])
    for _ in range(2):
        res = ask_for_link(fresh_user["email"])
        assert res.status == 200
        assert res.json() == LINK_REQUESTED
    first, second = reset_tokens(fresh_user["email"])
    assert first != second

    assert_link_refused(reset(first, OTHER_PASSWORD))
    assert_password(fresh_user, works=DEFAULT_PASSWORD, refused=[OTHER_PASSWORD])

    assert_password_updated(reset(second, NEW_PASSWORD))
    assert_password(fresh_user, works=NEW_PASSWORD, refused=[DEFAULT_PASSWORD, OTHER_PASSWORD])

    # Another user's link isn't affected by the requests or by the reset.
    assert test_db.has_only_reset_token(other_user["username"], others_link)
    assert_password_updated(reset(others_link, NEW_PASSWORD))


@pytest.mark.smoke
def test_tc_128_a_reset_link_works_only_once(new_client, reset, assert_password, fresh_user, test_db):
    token = test_db.seed_reset_token(fresh_user["username"])
    assert_password_updated(reset(token, NEW_PASSWORD))
    session = new_client()
    sign_in(session, fresh_user["username"], NEW_PASSWORD)

    assert_link_refused(reset(token, OTHER_PASSWORD))

    assert session.get(REGULATIONS).status == 200, "the refused reset signed the user out"
    assert_password(fresh_user, works=NEW_PASSWORD, refused=[OTHER_PASSWORD, DEFAULT_PASSWORD])


def test_tc_130_forgot_password_gives_the_same_response_for_unknown_emails(ask_for_link, fresh_user, test_db):
    unknown_email = f"nobody_{unique_id()}@test.com"
    known = ask_for_link(fresh_user["email"])
    assert len(test_db.reset_links(fresh_user["username"])) == 1   # control: the known email gets a link
    assert len(reset_tokens(fresh_user["email"])) == 1
    links = test_db.count_reset_links()

    unknown = ask_for_link(unknown_email)

    for res in (known, unknown):
        assert res.status == 200
        assert res.json() == LINK_REQUESTED
    assert _headers(unknown) == _headers(known)
    assert test_db.count_reset_links() == links, "an unknown email created a reset link"
    assert unknown_email not in log_text()


def _headers(res):
    return sorted((h["name"], h["value"]) for h in res.headers_array if h["name"].lower() != "date")


@pytest.mark.smoke
def test_tc_235_a_reset_link_is_stored_to_last_30_minutes(ask_for_link, fresh_user, test_db):
    earliest = int(time.time() * 1000) + RESET_MAX_AGE_MS
    assert ask_for_link(fresh_user["email"]).status == 200
    latest = int(time.time() * 1000) + RESET_MAX_AGE_MS

    [token] = reset_tokens(fresh_user["email"])
    links = test_db.reset_links(fresh_user["username"])
    assert list(links) == [hash_of(token)]   # the printed link is the one stored
    assert earliest <= links[hash_of(token)] <= latest


@pytest.mark.smoke
def test_tc_235_an_expired_reset_link_is_refused(new_client, reset, assert_password, fresh_user, test_db):
    browser = new_client()
    sign_in(browser, fresh_user["username"], DEFAULT_PASSWORD)
    token = test_db.seed_reset_token(fresh_user["username"], expires_in_ms=-MINUTE_MS)

    assert_link_refused(reset(token, NEW_PASSWORD))

    assert browser.get(REGULATIONS).status == 200, "the refused reset signed the user out"
    assert_password(fresh_user, works=DEFAULT_PASSWORD, refused=[NEW_PASSWORD])


@pytest.mark.smoke
def test_tc_235_a_reset_link_with_a_minute_left_works(reset, assert_password, fresh_user, test_db):
    token = test_db.seed_reset_token(fresh_user["username"], expires_in_ms=MINUTE_MS)

    assert_password_updated(reset(token, NEW_PASSWORD))

    assert_password(fresh_user, works=NEW_PASSWORD, refused=[DEFAULT_PASSWORD])
