"""Bugs aimed at TC-006 and TC-525, chosen and run against the original tests before those tests were changed.

    .venv/bin/python docs/evidence/bugs/extra_date_popup.py <copy> <results.json> [--aimed-at-new-checks]

Each is checked to be real first, in a browser, then the whole suite runs (without the device tests). Run it on a clean
copy (git worktree), never on your working folder. SEC-04-2 and TD-01-1 are in run_bugs.py and run here too.
"expected" is for the original tests, or for the original and the improved tests when two are given."""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright
from run_bugs import BUGS, PORT, PROJECT, ROUTER, App, git, run_suite, sections

URL = f"http://127.0.0.1:{PORT}"
JUNE = datetime(2026, 6, 1, 4, 30, tzinfo=timezone.utc)         # 1 June, 00:30 in New York (daylight saving time)
JANUARY = datetime(2026, 1, 16, 4, 30, tzinfo=timezone.utc)     # 15 January, 23:30 in New York (standard time)
HTML = "<img class='probe' src=x>Disk full"
LOCAL = "return new Date(now.getTime() - offset * 60_000).toISOString().slice(0, 10);"
TOAST = "toast.textContent = message;"
COVER = '    subsection.date = subsection.covered ? localDate() : "";\n'
BODY = ": { covered: item.covered, date: item.date, notes: item.notes };"
FAILED = '''showToast(`Could not save ${type === "regulation" ? "section" : "study item"}: ${error.message}`);'''
SAVE_DATE = "            $updates[] = 'date = ?';\n            $values[] = $body['date'];\n"
TOAST_CSS = "bottom: calc(24px + env(safe-area-inset-bottom, 0px)); z-index: 4;"


def item(client):
    return next(s for s in sections(client) if s["regulation"].startswith("91.103"))["subsections"][0]


def open_tracker(p, client, moment=JUNE, zone="America/New_York"):
    browser = p.chromium.launch()
    context = browser.new_context(timezone_id=zone, locale="en-US")
    context.add_cookies([{"name": "study_session", "value": client.cookie.split("=")[1], "url": URL}])
    context.route(lambda url: not url.startswith(f"{URL}/"), lambda route: route.abort())
    page = context.new_page()
    page.clock.set_fixed_time(moment)
    page.goto(f"{URL}/")
    page.get_by_text("Connected to SQLite").wait_for()
    page.get_by_role("button", name="Expand all").click()
    return browser, page


def cover(app, moment, zone="America/New_York"):
    """Marks 91.103(a), which has a note, as covered on the website. Returns the date shown and the saved item."""
    client = app.signed_in("a")
    client.call("PATCH", f"/api/subsections/{item(client)['id']}?part=91", {"notes": "a note"})
    with sync_playwright() as p:
        browser, page = open_tracker(p, client, moment, zone)
        with page.expect_response(lambda r: "/api/subsections/" in r.url):
            page.get_by_role("checkbox", name="Mark 91.103(a) as covered").check(force=True)
        shown = page.get_by_label("Date covered for 91.103(a)").input_value()
        browser.close()
    return shown, item(client)


def popup(app):
    """Fails a save with an error that contains HTML. Returns the pop-up's text, and whether the HTML became an element."""
    client = app.signed_in("a")
    with sync_playwright() as p:
        browser, page = open_tracker(p, client)
        page.route(re.compile(r"/api/subsections/"), lambda r: r.fulfill(status=500, json={"error": HTML}))
        page.get_by_role("checkbox", name="Mark 91.103(a) as covered").check(force=True)
        page.get_by_text("Could not save").wait_for()
        found = page.locator("#toast").inner_text(), page.locator("#toast img.probe").count() > 0
        browser.close()
    return found


def toast_bottom(app):
    client = app.signed_in("a")
    with sync_playwright() as p:
        browser, page = open_tracker(p, client)
        bottom = page.locator("#toast").evaluate("e => getComputedStyle(e).bottom")
        browser.close()
    return bottom


def wrong_date(moment, right):
    return lambda app: cover(app, moment)[1]["date"] != right


def shows_right_saves_wrong(app):
    shown, saved = cover(app, JANUARY)
    return shown == "2026-01-15" and saved["date"] == "2026-01-16"


# (name, expected on the original tests, probe, file, old text, new text)
EXTRA = [
    ("New 1: today's date always uses standard time (UTC-5)", "missed", wrong_date(JUNE, "2026-06-01"), "app-core.js", LOCAL, LOCAL.replace("offset *", "300 *")),
    ("New 2: today's date always uses daylight saving time (UTC-4)", "missed", wrong_date(JANUARY, "2026-01-15"), "app-core.js", LOCAL, LOCAL.replace("offset *", "240 *")),
    ("New 3: the page shows the local date but saves the UTC date", "missed", shows_right_saves_wrong, "app.js", BODY,
        BODY.replace("date: item.date", 'date: item.date && new Date().toISOString().slice(0, 10)')),
    ("New 4: marking an item covered on the website erases its note", "missed", lambda app: cover(app, JUNE)[1]["notes"] == "", "app.js", COVER,
        COVER + '    subsection.notes = "";\n'),
    ("New 5: the pop-up removes HTML tags instead of showing them as text", "missed", lambda app: "<img" not in popup(app)[0], "app.js", TOAST,
        'toast.textContent = message.replace(/<[^>]*>/g, "");'),
    ("Control 1: the pop-up leaves out the server's error message", "caught", lambda app: "Disk full" not in popup(app)[0], "app.js", FAILED,
        FAILED.replace(": ${error.message}", "")),
    ("Control 2: the server ignores the date when the website saves", "caught", lambda app: cover(app, JUNE)[1]["date"] == "", ROUTER, SAVE_DATE,
        "            $updates[] = 'date = date';\n"),
    ("Control 3: the pop-up is drawn under the home indicator", "caught", lambda app: toast_bottom(app) == "4px", "styles.css", TOAST_CSS,
        "bottom: 4px; z-index: 4;"),
]


def next_item_changes(app):
    client = app.signed_in("a")
    with sync_playwright() as p:
        browser, page = open_tracker(p, client)
        page.get_by_role("checkbox", name="Mark 91.103(a) as covered").check(force=True)
        page.wait_for_timeout(800)
        browser.close()
    section = next(s for s in sections(client) if s["regulation"].startswith("91.103"))
    return section["subsections"][1]["notes"] == "x"


def heading_popup(app):
    client = app.signed_in("a")
    client.call("POST", "/api/regulations?part=91", {"regulation": "91.998 - Probe"})
    with sync_playwright() as p:
        browser, page = open_tracker(p, client)
        page.route(re.compile(r"/api/regulations/\d"), lambda r: r.fulfill(status=500, json={"error": HTML}))
        page.get_by_role("button", name="Edit section heading 91.998 - Probe").click()
        page.get_by_role("textbox", name="Regulation section").last.press("Enter")
        page.get_by_text("Could not save").wait_for()
        found = page.locator("#toast img.probe").count() > 0
        browser.close()
    return found


def reload_date(app):
    client = app.signed_in("a")
    client.call("PATCH", f"/api/subsections/{item(client)['id']}?part=91", {"date": "2026-06-01"})
    with sync_playwright() as p:
        browser, page = open_tracker(p, client)
        shown = page.get_by_label("Date covered for 91.103(a)").input_value()
        browser.close()
    return shown == "2026-05-31"


MARCH = datetime(2026, 3, 10, 4, 30, tzinfo=timezone.utc)       # 10 March, 00:30 in New York, two days after the clocks change
SHOW_DATE = "  dateInput.value = subsection.date;\n  dateInput.setAttribute"

# Extra bugs aimed at the new checks, chosen after they were written. Expected: on the original tests / on the improved tests.
AIMED_AT_NEW_CHECKS = [
    ("Extra 1: daylight saving time is treated as April to October only", "missed / missed", wrong_date(MARCH, "2026-03-10"), "app-core.js", LOCAL,
        LOCAL.replace("offset *", "(now.getUTCMonth() >= 3 && now.getUTCMonth() <= 9 ? 240 : 300) *")),
    ("Extra 2: today's date is always New York's, wherever the person is", "missed / missed",
        lambda app: cover(app, JUNE, "America/Phoenix")[1]["date"] != "2026-05-31", "app-core.js", LOCAL,
        'return now.toLocaleDateString("en-CA", { timeZone: "America/New_York" });'),
    ("Extra 3: the pop-up shows < as &lt;", "missed / caught", lambda app: "&lt;img" in popup(app)[0], "app.js", TOAST,
        'toast.textContent = message.replace(/</g, "&lt;");'),
    ("Extra 4: only a failed heading save inserts its error as HTML", "missed / missed", heading_popup, "app.js", TOAST,
        'if (message.startsWith("Could not save section")) toast.innerHTML = message;\n  else toast.textContent = message;'),
    ("Extra 5: marking an item covered on the website also changes the next item's note", "missed / caught", next_item_changes, "app.js", COVER, COVER +
        '    const next = regulation.subsections[regulation.subsections.indexOf(subsection) + 1];\n    if (next) { next.notes = "x"; queueSave(next, "subsection", true); }\n'),
    ("Extra 6: the date is shown one day early after a reload", "caught / caught", reload_date, "app.js", SHOW_DATE, SHOW_DATE.replace("= subsection.date;",
        "= subsection.date && new Date(Date.parse(subsection.date) - 86400000).toISOString().slice(0, 10);")),
    ("Extra 7: the pop-up cuts the message off after 60 characters", "missed / caught", lambda app: "Disk full" not in popup(app)[0], "app.js", TOAST,
        "toast.textContent = message.slice(0, 60);"),
]


def main():
    copy, results_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not git(copy, "status", "--porcelain"), "The copy has changes."
    bugs = [(b, e, p, *edits[0]) for b, _, e, p, edits in BUGS if b in ("SEC-04-2", "TD-01-1")] + EXTRA
    if "--aimed-at-new-checks" in sys.argv:
        bugs = AIMED_AT_NEW_CHECKS
    failed, summary = run_suite(copy)
    print("Control: no bug |", summary, failed, flush=True)
    results = [{"bug": "none", "failed_tests": failed, "summary": summary}]
    for name, expected, probe, file, old, new in bugs:
        path = copy / file
        source = path.read_text()
        assert source.count(old) == 1, (name, source.count(old))
        with App(copy) as app:
            before = probe(app)
        try:
            path.write_text(source.replace(old, new))
            with App(copy) as app:
                after = probe(app)
            failed, summary = run_suite(copy)
        finally:
            path.write_text(source)
        results.append({"bug": name, "probe_without_bug": before, "probe_with_bug": after, "expected": expected,
                        "result": "caught" if failed else "missed", "failed_tests": failed, "summary": summary})
        print(name, f"| probe {before}->{after} |", results[-1]["result"], f"(expected {expected}) |", summary, [f.split("::")[1][:11] for f in failed], flush=True)
    results_path.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
