from datetime import datetime, timezone

import pytest
from playwright.sync_api import expect

from tests.support.regulations import find_subsection, get_sections, patch_subsection, with_item_changed

# Near midnight in America/New_York (the conftest timezone_id), where a wrong time zone gives a wrong date.
MOMENTS = [
    pytest.param(datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc), "2026-06-01", id="00:30 in daylight saving time"),
    pytest.param(datetime(2026, 1, 16, 4, 30, tzinfo=timezone.utc), "2026-01-15", id="23:30 in standard time"),
]
NOTE = "Check the NOTAMs"


@pytest.mark.smoke
@pytest.mark.parametrize("now, today", MOMENTS)
def test_tc_006_marking_a_subsection_covered_persists(signed_in_page, tracker_page, now, today):
    page = signed_in_page
    api = page.request
    item_id = find_subsection(get_sections(api, "91"), "91.103(a)")["id"]
    assert patch_subsection(api, "91", item_id, notes=NOTE).status == 200   # a note that the save could lose
    before = get_sections(api, "91")
    page.clock.set_fixed_time(now)
    tracker_page.goto()
    preflight = tracker_page.section("91.103 — Preflight action")
    preflight.expand()
    item = tracker_page.item("91.103(a)")
    expect(item.covered_checkbox).not_to_be_checked()   # control

    with page.expect_response(lambda r: "/api/subsections/" in r.url and r.request.method == "PATCH") as saved:
        item.covered_checkbox.check()
    assert saved.value.status == 200

    def assert_covered_today():
        expect(item.covered_checkbox).to_be_checked()
        expect(item.covered_label).to_have_text("Yes")
        expect(item.date).to_have_value(today)
        expect(item.notes).to_have_value(NOTE)
        expect(tracker_page.covered_count).to_have_text("1")
        expect(tracker_page.remaining_count).to_have_text("246")

    assert_covered_today()

    page.reload()
    expect(page.get_by_text("Connected to SQLite")).to_be_visible()
    preflight.expand()   # sections start collapsed again after a reload
    assert_covered_today()
    # Last, so that any other save the page sent has had time to arrive.
    assert get_sections(api, "91") == with_item_changed(before, item_id, covered=True, date=today)
