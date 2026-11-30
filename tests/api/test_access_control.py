import re
import secrets
import time

import pytest

from tests.support.regulations import (
    create_section,
    find_section,
    find_subsection,
    get_sections,
    patch_subsection,
    with_item_changed,
)
from tests.support.shapes import check_study_item, json_of
from tests.support.users import sign_in

SIGN_IN_REQUIRED = {"error": "Sign in required."}


@pytest.mark.smoke
@pytest.mark.parametrize("pathname", ["/", "/index.html", "/app.js", "/app-core.js"])
def test_tc_200_a_signed_out_visit_to_the_tracker_redirects_to_login(request_context, pathname):
    res = request_context.get(pathname, max_redirects=0)

    assert res.status == 302
    assert res.headers["location"] == "/login"
    assert res.headers["cache-control"] == "no-store"


@pytest.mark.smoke
def test_tc_201_signed_out_api_calls_are_rejected(request_context, other_user):
    # other_user owns real data, so "no data changes" can be checked afterwards.
    # request_context has no session cookie.
    owner = other_user["api"]
    item = find_subsection(get_sections(owner, "91"), "91.103(a)")
    sections_before = len(get_sections(owner, "91"))

    responses = {
        "GET /api/regulations": request_context.get("/api/regulations?part=91"),
        "POST /api/regulations": request_context.post("/api/regulations?part=91", data={}),
        "PATCH /api/subsections": request_context.patch(f"/api/subsections/{item['id']}?part=91", data={"covered": True}),
    }

    for call, res in responses.items():
        assert res.status == 401, call
        assert res.json() == SIGN_IN_REQUIRED, call
    after = get_sections(owner, "91")
    assert len(after) == sections_before
    assert find_subsection(after, "91.103(a)")["covered"] is False


@pytest.mark.parametrize("pathname", ["/login", "/create-account"])
def test_tc_202_a_signed_in_user_is_sent_away_from_the_login_and_sign_up_pages(api, pathname):
    res = api.get(pathname, max_redirects=0)

    assert res.status == 302
    assert res.headers["location"] == "/"


@pytest.mark.smoke
def test_tc_203_another_users_subsection_cant_be_changed(api, other_user):
    u1_item = find_subsection(get_sections(api, "91"), "91.103(a)")

    res = patch_subsection(other_user["api"], "91", u1_item["id"], covered=True, notes="pwned")

    assert res.status == 404
    assert res.json() == {"error": "Subsection not found."}
    unchanged = find_subsection(get_sections(api, "91"), "91.103(a)")
    assert unchanged["covered"] is False
    assert unchanged["notes"] == ""


@pytest.mark.smoke
@pytest.mark.parametrize("number, locked", [("91.999", False), ("91.103", True)], ids=["added", "locked"])
def test_tc_204_another_users_section_heading_cant_be_changed(api, other_user, number, locked):
    create_section(api, "91", "91.999 — U1 private topic")
    u1_section = find_section(get_sections(api, "91"), number)
    assert u1_section["isLocked"] is locked   # control

    res = other_user["api"].patch(f"/api/regulations/{u1_section['id']}?part=91", data={"regulation": "pwned"})

    # 404 for the locked section too: a 403 would reveal that it exists.
    assert res.status == 404
    assert res.json() == {"error": "Regulation not found."}
    after = {section["id"]: section for section in get_sections(api, "91")}
    assert after[u1_section["id"]] == u1_section


@pytest.mark.smoke
def test_tc_209_a_session_token_stops_working_after_logout(playwright, base_url, request_context, fresh_user):
    login = request_context.post("/api/auth/login", data={"username": fresh_user["username"], "password": fresh_user["password"]})
    old_cookie = login.headers["set-cookie"].split(";")[0]          # "study_session=<token>"
    replay = playwright.request.new_context(base_url=base_url, extra_http_headers={"Cookie": old_cookie})
    try:
        # Control: the hand-sent cookie works before logout, so the later 401 is caused by logout.
        assert replay.get("/api/regulations?part=91").status == 200
        assert request_context.post("/api/auth/logout").status == 200

        res = replay.get("/api/regulations?part=91")
        assert res.status == 401
        assert res.json() == SIGN_IN_REQUIRED
    finally:
        replay.dispose()


@pytest.mark.smoke
def test_tc_210_a_forged_session_cookie_is_rejected(playwright, base_url):
    forged = playwright.request.new_context(
        base_url=base_url, extra_http_headers={"Cookie": f"study_session={secrets.token_hex(32)}"}
    )
    try:
        page = forged.get("/", max_redirects=0)
        assert page.status == 302
        assert page.headers["location"] == "/login"

        api = forged.get("/api/regulations?part=91")
        assert api.status == 401
        assert api.json() == SIGN_IN_REQUIRED
    finally:
        forged.dispose()


@pytest.mark.smoke
def test_tc_222_extra_fields_cant_unlock_or_move_a_section(api):
    locked = find_section(get_sections(api, "91"), "91.103")
    custom = create_section(api, "91", "91.998 — Custom")

    res = api.patch(f"/api/regulations/{locked['id']}?part=91", data={"regulation": "x", "is_locked": 0})
    assert res.status == 403
    still_locked = find_section(get_sections(api, "91"), "91.103")
    assert still_locked["isLocked"] is True
    assert still_locked["regulation"] == "91.103 — Preflight action"

    res = api.patch(
        f"/api/regulations/{custom['id']}?part=91",
        data={"regulation": "y", "user_id": 1, "part": "61", "is_locked": 1},
    )
    assert res.status == 200
    part_91 = {section["id"]: section for section in get_sections(api, "91")}
    assert custom["id"] in part_91                                    # same owner, still in Part 91
    assert part_91[custom["id"]]["regulation"] == "y"
    assert part_91[custom["id"]]["isLocked"] is False
    assert custom["id"] not in {section["id"] for section in get_sections(api, "61")}


@pytest.mark.parametrize("section_owner", ["the user's own", "another user's"])
def test_tc_223_extra_fields_on_a_subsection_are_ignored(api, other_user, section_owner):
    before = {part: get_sections(api, part) for part in ("61", "91")}
    others_before = get_sections(other_user["api"], "91")
    item = find_subsection(before["91"], "91.103(a)")
    target = find_section(before["91"] if section_owner == "the user's own" else others_before, "91.3")

    res = api.patch(f"/api/subsections/{item['id']}?part=91", data={
        "notes": "n", "title": "x", "code": "z", "regulation_id": target["id"], "part": "61", "id": item["id"] + 1, "user_id": 1,
    })

    saved = json_of(res)
    check_study_item(saved)
    assert saved == {**item, "notes": "n"}
    assert get_sections(api, "91") == with_item_changed(before["91"], item["id"], notes="n")
    assert get_sections(api, "61") == before["61"]
    assert get_sections(other_user["api"], "91") == others_before


WEEK_MS = 7 * 24 * 60 * 60 * 1000
MINUTE_MS = 60_000


@pytest.fixture
def replay(new_client, fresh_user):
    """Signs fresh_user in and returns the session token with a client that sends it by hand, as a cookie or an app token."""

    def start(kind):
        client = new_client()
        if kind == "cookie":
            res = sign_in(client, fresh_user["username"], fresh_user["password"])
            token = re.match(r"study_session=([0-9a-f]{64});", res.headers["set-cookie"])[1]
            return token, new_client(extra_http_headers={"Cookie": f"study_session={token}"})
        res = client.post("/api/auth/login", headers={"X-Far-Notes-Client": "app"},
                          data={"username": fresh_user["username"], "password": fresh_user["password"]})
        assert res.status == 200, res.text()
        token = res.json()["token"]
        return token, new_client(extra_http_headers={"Authorization": f"Bearer {token}"})

    return start


# Each request would succeed with a working session: (the request, given a client, the user's own section and its item)
REGULATION_CALLS = {
    "GET /api/regulations": lambda client, section: client.get("/api/regulations?part=91"),
    "POST /api/regulations": lambda client, section: client.post("/api/regulations?part=91", data={"regulation": "91.997 — x"}),
    "PATCH /api/regulations/:id": lambda client, section: client.patch(
        f"/api/regulations/{section['id']}?part=91", data={"regulation": "91.996 — x"}),
    "PATCH /api/subsections/:id": lambda client, section: patch_subsection(
        client, "91", section["subsections"][0]["id"], covered=True, notes="x"),
}


@pytest.mark.parametrize("kind", ["cookie", "app token"])
@pytest.mark.parametrize("call", REGULATION_CALLS)
def test_tc_225_an_expired_session_counts_as_signed_out(api, replay, test_db, call, kind):
    section = create_section(api, "91", "91.998 — Mine")
    token, client = replay(kind)
    test_db.set_session_expiry(token, MINUTE_MS)
    assert client.get("/api/regulations?part=91").status == 200   # control: it works with a minute left
    before = get_sections(api, "91")

    test_db.set_session_expiry(token, -MINUTE_MS)
    res = REGULATION_CALLS[call](client, section)

    assert res.status == 401
    assert res.json() == SIGN_IN_REQUIRED
    assert test_db.session_expiry(token) is None, "the expired session wasn't deleted"
    # The person's other session still works, and nothing changed.
    assert get_sections(api, "91") == before


def test_tc_225_an_expired_session_is_sent_to_sign_in(replay, test_db):
    token, client = replay("cookie")
    assert client.get("/", max_redirects=0).status == 200   # control
    test_db.set_session_expiry(token, -MINUTE_MS)

    res = client.get("/", max_redirects=0)

    assert res.status == 302
    assert res.headers["location"] == "/login"
    assert test_db.session_expiry(token) is None, "the expired session wasn't deleted"


@pytest.mark.parametrize("kind", ["cookie", "app token"])
def test_tc_225_a_session_is_stored_to_last_7_days(replay, test_db, kind):
    earliest = int(time.time() * 1000) + WEEK_MS
    token, _ = replay(kind)
    latest = int(time.time() * 1000) + WEEK_MS

    assert earliest <= test_db.session_expiry(token) <= latest
