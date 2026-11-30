"""Bugs aimed at TC-118 and TC-230, chosen and run against the original tests before those tests were changed.

    .venv/bin/python docs/evidence/bugs/extra_saves.py <copy> <results.json> [--aimed-at-new-checks]

Each is checked to be real first, then the whole suite runs (without the device tests). Run it on a clean copy
(git worktree), never on your working folder. API-02-1 and API-03-3 are in run_bugs.py and run here too.
"expected" is for the original tests, or for the original and the improved tests when two are given."""

import http.client
import json
import subprocess
import sys
from pathlib import Path

from run_bugs import BUGS, PORT, PROJECT, ROUTER, App, git, run_suite, sections

NO_UPDATES = "        if (!$updates) throw new HttpError(400, 'Provide at least one field to update.');\n"
SAVED = "        run($db, 'UPDATE regulation_subsections SET ' . implode(', ', $updates) . ' WHERE id = ?', $values);\n"
SAVE_START = "    if (preg_match('#^/api/subsections/(\\d+)$#D', $path, $m) && $method === 'PATCH') {\n"
RESPONSE = "        send_json(200, subsection_json(row($db, 'SELECT id, code, title, covered, date, notes FROM regulation_subsections WHERE id = ?', [$subsection['id']])));"
LIST = "        send_json(200, array_map(fn ($regulation) => regulation_json($db, $regulation), $regulations));"
ITEMS = "array_map('subsection_json', $subsections)"
FIRST_91 = "(SELECT MIN(s.id) FROM regulation_subsections s JOIN regulations r ON r.id = s.regulation_id WHERE r.part = \\'91\\' AND r.user_id = ?)"


def also_erase(saved, erased, value):
    return (NO_UPDATES, f"        if (array_key_exists('{saved}', $body) && !array_key_exists('{erased}', $body)) {{\n"
                        f"            $updates[] = '{erased} = ?';\n            $values[] = {value};\n        }}\n" + NO_UPDATES)


def also_in_part_91(change, condition="$part === '61'"):
    return (SAVED, SAVED + f"        if ({condition}) run($db, 'UPDATE regulation_subsections SET {change} WHERE id = {FIRST_91}', [$userId]);\n")


def item(client, part="91"):
    return client.call("GET", f"/api/regulations?part={part}")[1][0]["subsections"][0]


def save(client, part="91", headers=None, **fields):
    return client.call("PATCH", f"/api/subsections/{item(client, part)['id']}?part={part}", fields, **(headers or {}))


def erases(saved, value, erased):
    def probe(app):
        client = app.signed_in("a")
        save(client, covered=True, date="2026-01-02", notes="n")
        before = item(client)
        save(client, **{saved: value})
        return item(client)[erased] != before[erased]
    return probe


def part_91_changes(field):
    def probe(app):
        client = app.signed_in("a")
        before = item(client)
        save(client, "61", covered=True)
        return item(client)[field] != before[field]
    return probe


def refused_but_saved(app):
    client = app.signed_in("a")
    status = save(client, headers={"Origin": "http://evil.example"}, date="2026-01-02")[0]
    return status == 403 and item(client)["date"] == "2026-01-02"


def content_type(app):
    client = app.signed_in("a")
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
    connection.request("GET", "/api/regulations?part=91", headers={"Cookie": client.cookie})
    res = connection.getresponse()
    res.read()
    return res.getheader("Content-Type").startswith("text/html")


# (name, expected on the original tests, probe, old text, new text)
EXTRA = [
    ("New 1: saving the covered mark erases the note", "missed", erases("covered", False, "notes"), *also_erase("covered", "notes", "''")),
    ("New 2: saving the date clears the covered mark", "missed", erases("date", "2026-03-04", "covered"), *also_erase("date", "covered", "0")),
    ("New 3: saving an item in Part 61 changes a date in Part 91", "missed", part_91_changes("date"), *also_in_part_91("date = \\'2026-01-01\\'")),
    ("New 4: a save from another website is refused, but still changes the date", "missed", refused_but_saved, SAVE_START, SAVE_START +
        "        if (!is_allowed_origin() && is_string(read_json()['date'] ?? null)) run($db, 'UPDATE regulation_subsections SET date = ? WHERE id = ? "
        "AND regulation_id IN (SELECT id FROM regulations WHERE user_id = ?)', [read_json()['date'], (int) $m[1], $userId]);\n"),
    ("New 5: each study item in the list includes user_id", "missed", lambda app: "user_id" in item(app.signed_in("a")), ITEMS,
        "array_map(fn ($s) => subsection_json($s) + ['user_id' => row($db, 'SELECT user_id FROM regulations WHERE id = ?', [$regulation['id']])['user_id']], $subsections)"),
    ("New 6: an empty date is sent as null", "missed", lambda app: item(app.signed_in("a"))["date"] is None,
        "'date' => $subsection['date'],", "'date' => $subsection['date'] ?: null,"),
    ("New 7: the response to a save leaves out the title", "missed", lambda app: "title" not in save(app.signed_in("a"), notes="n")[1],
        RESPONSE, RESPONSE.replace("subsection_json(row(", "array_diff_key(subsection_json(row(").replace("])));", "])), ['title' => 1]));")),
    ("New 8: the list is labelled as HTML", "missed", content_type, LIST, LIST.replace("send_json(200, ", "header('Content-Type: text/html; charset=utf-8');\n        echo json_encode(")),
    ("Control 1: covering an item in Part 61 also covers one in Part 91", "caught", part_91_changes("covered"), *also_in_part_91("covered = 1")),
    ("Control 2: covered is sent as 1 or 0", "caught", lambda app: item(app.signed_in("a"))["covered"] == 0 and item_is_int(app),
        "'covered' => (bool) $subsection['covered'],", "'covered' => $subsection['covered'],"),
]


def refused_but_covers_another(app):
    client = app.signed_in("a")
    second = sections(client)[0]["subsections"][1]["id"]
    other = client.call("PATCH", f"/api/subsections/{second}?part=91", {"notes": "x"}, Origin="http://evil.example")
    return other[0] == 403 and item(client)["covered"]


def unchecking_is_lost(app):
    client = app.signed_in("a")
    save(client, covered=True)
    save(client, covered=False)
    return item(client)["covered"]


def other_user_changes(app):
    a, b = app.signed_in("a"), app.signed_in("b")
    save(a, date="2026-01-02")
    return item(b)["date"] == "2026-01-02"


def heading_changes(app):
    client = app.signed_in("a")
    save(client, "61", covered=True)
    return client.call("GET", "/api/regulations?part=61")[1][1]["regulation"] == "pwned"


def date_response_is_old(app):
    client = app.signed_in("a")
    return save(client, date="2026-01-02")[1]["date"] == "" and item(client)["date"] == "2026-01-02"


def save_content_type(app):
    client = app.signed_in("a")
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
    connection.request("PATCH", f"/api/subsections/{item(client)['id']}?part=91", '{"notes": "n"}', {"Cookie": client.cookie})
    res = connection.getresponse()
    res.read()
    return res.getheader("Content-Type").startswith("text/html")


# Extra bugs aimed at the new checks, chosen after they were written. Expected: on the original tests / on the improved tests.
AIMED_AT_NEW_CHECKS = [
    ("Extra 1: saving the covered mark also sets the date", "missed / caught", erases("covered", False, "date"), *also_erase("covered", "date", "date('Y-m-d')")),
    ("Extra 2: covering an item in Part 61 renames another Part 61 section", "missed / caught", heading_changes, SAVED, SAVED +
        "        if ($part === '61') run($db, \"UPDATE regulations SET regulation = 'pwned' WHERE id = (SELECT MIN(id) + 1 FROM regulations WHERE part = '61' AND user_id = ?)\", [$userId]);\n"),
    ("Extra 3: a save from another website is refused, but covers a different item", "missed / caught", refused_but_covers_another, SAVE_START, SAVE_START +
        f"        if (!is_allowed_origin()) run($db, 'UPDATE regulation_subsections SET covered = 1 WHERE id = {FIRST_91}', [$userId]);\n"),
    ("Extra 4: the response to saving a date shows the old date", "missed / caught", date_response_is_old, RESPONSE,
        "        $old = isset($body['date']) ? ['date' => ''] : [];\n" + RESPONSE.replace("subsection_json(row(", "array_merge(subsection_json(row(").replace("])));", "])), $old));")),
    ("Extra 5: isLocked is sent as 1 or 0", "caught / caught", lambda app: type(sections(app.signed_in("a"))[0]["isLocked"]) is int,
        "'isLocked' => (bool) $regulation['is_locked'],", "'isLocked' => $regulation['is_locked'],"),
    ("Extra 6: saving a date also changes every other user's item with the same letter", "missed / missed", other_user_changes, SAVED, SAVED +
        "        if (isset($body['date'])) run($db, 'UPDATE regulation_subsections SET date = ? WHERE code = (SELECT code FROM regulation_subsections WHERE id = ?) "
        "AND regulation_id IN (SELECT id FROM regulations WHERE user_id != ?)', [$body['date'], $subsection['id'], $userId]);\n"),
    ("Extra 7: the last section of every list is left out", "missed / missed", lambda app: len(sections(app.signed_in("a"))) == 60, LIST,
        "        array_pop($regulations);\n" + LIST),
    ("Extra 8: the response to a save is labelled as HTML", "missed / caught", save_content_type, RESPONSE,
        RESPONSE.replace("send_json(200, ", "header('Content-Type: text/html; charset=utf-8');\n        echo json_encode(")),
    ("Extra 9: unchecking covered isn't saved", "missed / caught", unchecking_is_lost, "$values[] = $body['covered'] ? 1 : 0;", "$values[] = 1;"),
]


def item_is_int(app):
    return type(item(app.signed_in("b"))["covered"]) is int


def main():
    copy, results_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    assert copy != PROJECT, "Use a separate copy (git worktree), not the working folder."
    assert not git(copy, "status", "--porcelain"), "The copy has changes."
    bugs = [(b, e, p, edits[0][1], edits[0][2]) for b, _, e, p, edits in BUGS if b in ("API-02-1", "API-03-3")] + EXTRA
    if "--aimed-at-new-checks" in sys.argv:
        bugs = AIMED_AT_NEW_CHECKS
    failed, summary = run_suite(copy)
    print("Control: no bug |", summary, failed, flush=True)
    results = [{"bug": "none", "failed_tests": failed, "summary": summary}]
    router = copy / ROUTER
    source = router.read_text()
    for name, expected, probe, old, new in bugs:
        assert source.count(old) == 1, (name, source.count(old))
        with App(copy) as app:
            before = probe(app)
        try:
            router.write_text(source.replace(old, new))
            subprocess.run(["php", "-l", str(router)], capture_output=True, check=True)
            with App(copy) as app:
                after = probe(app)
            failed, summary = run_suite(copy)
        finally:
            router.write_text(source)
        results.append({"bug": name, "probe_without_bug": before, "probe_with_bug": after, "expected": expected,
                        "result": "caught" if failed else "missed", "failed_tests": failed, "summary": summary})
        print(name, f"| probe {before}->{after} |", results[-1]["result"], f"(expected {expected}) |", summary, [f.split("::")[1] for f in failed], flush=True)
    results_path.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
