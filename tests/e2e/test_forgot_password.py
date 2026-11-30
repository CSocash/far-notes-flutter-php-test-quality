import pytest
from playwright.sync_api import expect

from tests.support.users import unique_id


@pytest.mark.parametrize("known", [True, False], ids=["known email", "unknown email"])
def test_tc_130_the_forgot_password_page_says_the_same_for_unknown_emails(page, fresh_user, known):
    page.goto("/forgot-password")
    page.get_by_label("Email address").fill(fresh_user["email"] if known else f"nobody_{unique_id()}@test.com")
    with page.expect_response(lambda r: r.url.endswith("/api/auth/forgot-password")):
        page.get_by_role("button", name="Request reset link").click()

    expect(page.get_by_role("status")).to_have_text(
        "If an account matches that address, a reset link is available in the local server terminal."
    )
    expect(page.get_by_role("alert")).to_be_hidden()
