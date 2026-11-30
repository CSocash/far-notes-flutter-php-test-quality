import re
import time
import warnings

import pytest

from tests.support.messages import BAD_CREDENTIALS, SIGN_IN_REQUIRED
from tests.support.users import register_user, sign_in, unique_id

REGULATIONS = "/api/regulations?part=91"
UNUSABLE_PASSWORDS = {"empty": {"password": ""}, "missing": {}, "not text": {"password": 12345}}


def login(request_context, username, password):
    return request_context.post("/api/auth/login", data={"username": username, "password": password})


def assert_signed_in(request_context, res, user):
    """The sign-in succeeded, and the session it created is real and belongs to this user."""
    assert res.status == 200, res.text()
    assert res.json() == {"username": user["username"]}
    assert re.match(r"study_session=[0-9a-f]{64};", res.headers["set-cookie"])
    me = request_context.get("/api/auth/me").json()
    assert me == {"authenticated": True, "username": user["username"], "email": user["email"]}
    assert request_context.get(REGULATIONS).status == 200


def assert_refused(request_context, res):
    """The sign-in was refused, and the person is still signed out."""
    assert res.status == 401
    assert res.json() == BAD_CREDENTIALS
    assert_still_signed_out(request_context, res)


def assert_still_signed_out(request_context, res):
    assert "set-cookie" not in res.headers, "a refused sign-in set a cookie"
    after = request_context.get(REGULATIONS)
    assert after.status == 401, "a refused sign-in opened the regulations"
    assert after.json() == SIGN_IN_REQUIRED


def test_tc_003_sign_in_with_an_email_address(request_context, fresh_user):
    res = login(request_context, fresh_user["email"], fresh_user["password"])

    assert_signed_in(request_context, res, fresh_user)


@pytest.mark.parametrize("identifier", [lambda uid: f"Pilot_{uid}".upper(), lambda uid: f"Pilot_{uid}@Test.com"],
                         ids=["username", "email"])
def test_tc_125_sign_in_ignores_the_case_of_the_username_or_email(request_context, identifier):
    uid = unique_id()
    user = register_user(request_context, username=f"Pilot_{uid}", email=f"pilot_{uid}@test.com")

    res = login(request_context, identifier(uid), user["password"])

    assert_signed_in(request_context, res, user)   # with the username as it was registered


def test_tc_129_the_session_cookie_lasts_7_days(request_context, fresh_user):
    res = login(request_context, fresh_user["username"], fresh_user["password"])

    assert res.status == 200
    assert re.fullmatch(
        r"study_session=[0-9a-f]{64}; Path=/; HttpOnly; SameSite=Strict; Max-Age=604800",
        res.headers["set-cookie"],
    )


@pytest.mark.smoke
def test_tc_213_sql_injection_in_the_login_identifier_fails(request_context, fresh_user):
    res = login(request_context, "' OR '1'='1' --", "anything at all here")

    assert_refused(request_context, res)


@pytest.mark.smoke
def test_tc_213_sql_in_the_login_identifier_is_not_run(request_context, fresh_user):
    # The right password: if the SQL ran, it would find fresh_user and sign in. A wrong password is refused either way.
    identifier = f"nobody' OR username = '{fresh_user['username']}' --"

    res = login(request_context, identifier, fresh_user["password"])

    assert_refused(request_context, res)
    # Control: the same password signs this account in.
    sign_in(request_context, fresh_user["username"], fresh_user["password"])


def test_tc_215_login_errors_dont_reveal_whether_an_account_exists(request_context, fresh_user, record_property):
    started = time.perf_counter()
    wrong_password = login(request_context, fresh_user["username"], "definitely the wrong password")
    wrong_password_ms = (time.perf_counter() - started) * 1000

    started = time.perf_counter()
    unknown_user = login(request_context, f"nobody_{unique_id()}", "definitely the wrong password")
    unknown_user_ms = (time.perf_counter() - started) * 1000

    assert_refused(request_context, wrong_password)
    assert_refused(request_context, unknown_user)
    wrong_password_headers, unknown_user_headers = dict(wrong_password.headers), dict(unknown_user.headers)
    for headers in (wrong_password_headers, unknown_user_headers):
        headers.pop("date", None)   # the only header that may differ
    assert wrong_password_headers == unknown_user_headers

    # "Similar response time": both paths run scrypt. Recorded, and only a warning (not a failure),
    # because wall-clock timing is noisy.
    record_property("wrong_password_ms", round(wrong_password_ms))
    record_property("unknown_user_ms", round(unknown_user_ms))
    ratio = max(wrong_password_ms, unknown_user_ms) / max(1, min(wrong_password_ms, unknown_user_ms))
    if ratio >= 5:
        warnings.warn(f"TC-215 response times differ {ratio:.1f}x ({wrong_password_ms:.0f} vs {unknown_user_ms:.0f} ms)")


def test_tc_301_login_with_an_unknown_user(request_context):
    res = login(request_context, f"nobody_{unique_id()}", "correct horse battery staple")

    assert_refused(request_context, res)


# Two tests, because an expected failure would also hide a new problem, such as an empty password signing someone in.
@pytest.mark.parametrize("password", UNUSABLE_PASSWORDS.values(), ids=UNUSABLE_PASSWORDS)
def test_tc_301_login_without_a_usable_password_doesnt_sign_in(request_context, fresh_user, password):
    data = {"username": fresh_user["username"], **password}

    # The app gets its session token in the body, so a cookie check alone would miss it.
    for headers in ({}, {"X-Far-Notes-Client": "app"}):
        res = request_context.post("/api/auth/login", headers=headers, data=data)
        assert_still_signed_out(request_context, res)
        assert '"token"' not in res.text(), "the response contains a session token"
        assert '"username"' not in res.text(), "the response says that the sign-in succeeded"
    # Control: this account can sign in with its password.
    sign_in(request_context, fresh_user["username"], fresh_user["password"])


@pytest.mark.xfail(raises=AssertionError, reason="Known bug: answers 200 with PHP warnings (test-scenarios.md, Open questions 15)")
@pytest.mark.parametrize("password", UNUSABLE_PASSWORDS.values(), ids=UNUSABLE_PASSWORDS)
def test_tc_301_login_without_a_usable_password_is_refused_correctly(request_context, fresh_user, password):
    res = request_context.post("/api/auth/login", data={"username": fresh_user["username"], **password})

    assert_refused(request_context, res)


@pytest.mark.parametrize("almost", ["correct horse battery", "  Correct Horse Battery  "],
                         ids=["spaces removed", "different letter case"])
def test_tc_406_passwords_are_not_trimmed(request_context, almost):
    user = register_user(request_context, password="  correct horse battery  ")

    refused = login(request_context, user["username"], almost)
    assert_refused(request_context, refused)

    exact = login(request_context, user["username"], "  correct horse battery  ")
    assert_signed_in(request_context, exact, user)


def test_tc_427_the_login_identifier_is_trimmed(request_context, fresh_user):
    res = login(request_context, f"  {fresh_user['username']}  ", fresh_user["password"])

    assert_signed_in(request_context, res, fresh_user)


@pytest.mark.smoke
def test_tc_208_page_scripts_cant_read_the_session_cookie(request_context, fresh_user):
    # Strategy rule 7: proved at the API layer by the cookie attributes. HttpOnly is what stops
    # document.cookie from exposing it; the browser's enforcement of HttpOnly is trusted.
    res = login(request_context, fresh_user["username"], fresh_user["password"])

    assert res.status == 200
    attributes = [part.strip() for part in res.headers["set-cookie"].split(";")]
    assert attributes[0].startswith("study_session=")
    assert "HttpOnly" in attributes
    assert "SameSite=Strict" in attributes
