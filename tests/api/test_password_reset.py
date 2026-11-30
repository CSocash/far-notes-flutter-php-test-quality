import pytest

from tests.support.users import DEFAULT_PASSWORD, sign_in

NEW_PASSWORD = "a brand new long passphrase"
REGULATIONS = "/api/regulations?part=91"
SIGN_IN_REQUIRED = {"error": "Sign in required."}
BAD_CREDENTIALS = {"error": "Username or password is incorrect."}


@pytest.fixture
def new_client(playwright, base_url):
    """Creates signed-out request contexts, each with its own cookie jar, and closes them after the test."""
    contexts = []

    def create(**options):
        contexts.append(playwright.request.new_context(base_url=base_url, **options))
        return contexts[-1]

    yield create
    for context in contexts:
        context.dispose()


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
