import json

import pytest

from tests.support.raw_http import raw_get
from tests.support.regulations import create_section, find_subsection, get_sections, patch_subsection
from tests.support.users import sign_in

NOT_FOUND = {"error": "Not found."}

TEST_DATABASE = "/.test-data/far-notes-test.sqlite"

# Server source files, the catalog, databases, git internals and traversal attempts.
# The real database and .git/config may not exist in this copy of the project; the test database does.
FORBIDDEN_PATHS = [
    "/backend/router.php",
    "/backend/database.php",
    "/backend/setup-user.php",
    "/backend/start.sh",
    "/package.json",
    "/regulation-subsections.json",
    "/data/part91.sqlite",
    "/../backend/router.php",
    "/%2e%2e/backend/router.php",
    "/.git/config",
    "/..%2fbackend/router.php",
    "/login/../backend/router.php",
    TEST_DATABASE,
]


@pytest.mark.smoke
@pytest.mark.parametrize("signed_in", [False, True], ids=["signed-out", "signed-in"])
@pytest.mark.parametrize("pathname", FORBIDDEN_PATHS)
def test_tc_221_only_allowlisted_files_are_served(request, request_context, base_url, test_db, pathname, signed_in):
    cookie = None
    if signed_in:
        user = request.getfixturevalue("fresh_user")
        login = sign_in(request_context, user["username"], user["password"])
        cookie = login.headers["set-cookie"].split(";")[0]   # "study_session=<token>"
    # Controls: a tracker file opens only when signed in, and the test database is there to be refused.
    assert raw_get(base_url, "/app.js", cookie)[0].status == (200 if signed_in else 302)
    assert pathname != TEST_DATABASE or test_db.path.is_file()

    res, body = raw_get(base_url, pathname, cookie)

    assert res.status == 404
    assert res.headers["content-type"] == "application/json; charset=utf-8"
    assert json.loads(body) == NOT_FOUND


# Supporting API checks for TC-211 and TC-212 (primary layer: component). The server must store
# HTML verbatim; the component tests prove the browser shows it as text.
def test_tc_211_heading_html_is_stored_verbatim(api):
    heading = '<img src=x onerror="window.__xss=1">91.1 test'

    created = create_section(api, "91", heading)

    assert created["regulation"] == heading
    assert heading in {section["regulation"] for section in get_sections(api, "91")}


def test_tc_212_note_html_is_stored_verbatim(api):
    note = "<script>window.__xss=1</script>"
    item = find_subsection(get_sections(api, "91"), "91.103(a)")

    res = patch_subsection(api, "91", item["id"], notes=note)

    assert res.status == 200
    assert find_subsection(get_sections(api, "91"), "91.103(a)")["notes"] == note
