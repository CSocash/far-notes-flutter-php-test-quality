# Test improvements

A record of each improved test, with what it checked before and what it checks now. The rules are in `docs/test-quality-standard.md`, and the deliberate bugs are in `docs/evidence/bugs/`.

## Where things stand (30 November 2026)

| What is counted | Baseline | Now |
|---|---|---|
| Deliberate bugs that made at least one non-device test fail | 3 of 23 | 21 of 23 |
| Existing tests improved | 0 | 15 scenarios |
| New scenarios automated | 0 | 6 |
| Scenarios with a test | 57 | 63 |
| Test cases, as pytest counts them | 93 | 133 |
| Rules written in full whose score has improved | 0 of 19 | 15 of 19 |

The latest full run, with the device tests, had 130 passes and 3 expected failures (at the end of this file). Every score is in `docs/test-quality-standard.md`, under "Scores so far". Sections 1 to 7 below are in the order the work was done, so earlier sections show earlier figures.

## What the scores count

The scores count how much of what each rule asks for the tests really check.

| What is counted | Why it matters | Total |
|---|---|---|
| **Deliberate bugs:** bugs put into a copy of the app on purpose, which made at least one test fail. The two device tests aren't used | If the app breaks and every test still passes, the tests missed it | 23 bugs |
| **API-03:** actions that save or change data, allowed or refused, where a test proves what changed and what didn't | The server can say "password updated" without saving the new password | 16 actions |
| **SEC-01:** sign-in and password protections that a test fully proves | A protection that no test checks could stop working unnoticed | 12 protections |
| **SEC-02:** protections about staying signed in or being signed out that a test fully proves | Someone could stay signed in when they shouldn't, or be signed out because of another person | 12 protections |
| **SEC-03:** protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | Another website could change a person's data | 15 protections |
| **API-01:** original API test functions that check that the status, headers and body agree | A test that checks only the status can miss a wrong message or an unwanted cookie | 35 test functions |
| **API-04:** error responses that a test fully checks | An error could show the wrong message, or reveal private details | 28 error responses |
| **TD-01:** inputs where every group of values is tested | A whole kind of input, such as an empty password, can go untested | 13 inputs |
| **API-02:** kinds of response whose fields and types are fully checked | A response could reveal private data, or send a value that the app can't read | 13 kinds of response |
| **TD-02:** limits where the last value allowed and the first value refused are both tested | A limit could be off by one, or not enforced at all | 16 limits |
| **TD-04:** things that change state, such as a reset link, where every listed move is tested | Something that has ended, such as a used link, could still work | 7 things |
| **TD-05:** P0 scenarios that have a test | The most damaging failures could go untested | 23 scenarios at the baseline, 27 now |
| **CODE-03:** properties of test labels that are right across the suite | A wrong label can leave tests out, or hide a known bug that has been fixed | 7 properties |
| **SEC-04:** places where harmful input is proven to be handled as plain text | Text typed by one person could run as a command or script | 10 places |
| **TD-03:** decisions where every combination that matters is tested | A combination no test tries can behave wrongly unnoticed | 7 decisions |
| **CODE-02:** properties of how tests use lists of inputs that are right across the suite | Repeated or badly named cases can look like more testing than there is | 6 properties |
| **TD-06:** scenarios with a test, where the test checks every expected result written in the scenario | A test can pass while ignoring part of what its scenario promises | 57 scenarios |

- **"11 of 16"** means that 11 of the 16 are fully checked, and the other 5 are only partly checked or not checked at all. It doesn't mean that 5 tests fail.
- **Rows can't be added together**, because one fix can improve several rows.
- **The deliberate bugs aren't a grade for the whole suite**, because most were chosen at weak spots that had already been found.
- **The bug results come from running the tests.** The other scores come from AI reading them, so they involve judgment.

## The "before" run

Run on 29 November 2026 at 21:00, before any test was changed. The tests and app matched the Git tag `baseline`.

| Tests | Passed | Failed | Time |
|---|---|---|---|
| API tests | 67 of 67 | 0 | 3.8 s |
| Component tests | 19 of 19 | 0 | 4.8 s |
| E2E tests | 5 of 5 | 0 | 1.7 s |
| Android device test (TC-023) | 1 of 1 | 0 | 77.7 s |
| iOS device test (TC-022) | 1 of 1 | 0 | 107.1 s |
| **All pytest tests** | **93 of 93** | **0** | **195.3 s** |

Every test passed, yet the 91 non-device tests missed 20 of the 23 deliberate bugs. The device tests weren't part of the bug runs. The 6 Flutter unit tests, Ruff and the Flutter analysis also passed. The Locust load tests weren't run.

## 1. TC-126 and TC-206 (29 November 2026)

| Test | Before | Now |
|---|---|---|
| TC-126: a password reset signs the user out everywhere | Checked the success message and that two website sessions ended | Also checks that the app session ended, a different user stays signed in, the old password is refused with no cookie, and the new password opens the regulations |
| TC-206, `POST /api/auth/forgot-password` from another website | Checked the 403 and its message; its "nothing changed" check always passed | Also checks that the existing link still works and that no other link was created |
| TC-206, `POST /api/auth/reset-password` from another website | Used a made-up link, and its "nothing changed" check always passed | Uses a real link, and checks that the user stays signed in, the password is unchanged and the link is unused |

### Deliberate bugs

| When | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 of 23 |
| After improving TC-126 and TC-206 | 8 of 23 | 15 of 23 |

| Bug newly caught | Caught by | Predicted? |
|---|---|---|
| API-03-1: a reset says it worked but doesn't save the new password | TC-126 | Yes |
| SEC-02-2: one reset signs out every user | TC-126 | Yes |
| API-03-2: a refused request still replaces the existing link | TC-206 | Yes |
| SEC-01-1: a wrong password gets a working session cookie | TC-126, because it checks that the refused old password sets no cookie | No |
| TD-03-2: a bearer token is refused when there's no `Origin` header | TC-126, because it signs in as the Flutter app does | No |

Most bugs were chosen at known weak spots, so these aren't general detection rates. TC-126 catching SEC-01-1 and TD-03-2 doesn't replace improving TC-215 and automating TC-207.

In `results-after-tc-126-and-206.json`, "expected" is the expectation for the baseline.

### Scores

| What was counted | Baseline | After | What changed |
|---|---|---|---|
| API-03: actions where a test proves what changed and what didn't | 8 of 16 actions fully checked | 11 of 16 actions fully checked | Setting a new password from a link, when allowed and when refused, and a refused request for a reset link |
| SEC-01: sign-in and password protections that a test fully proves | 2 of 12 protections proven | 3 of 12 protections proven | A person's old password stops working after a reset |
| SEC-02: protections about staying signed in or being signed out that a test fully proves | 5 of 12 protections proven | 6 of 12 protections proven | A reset ends all of that person's sessions, including the app's, and nobody else's |
| SEC-03: protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | 6 of 15 protections proven, corrected from 7 | 7 of 15 protections proven, corrected from 8 | Another website can't make any of the eight kinds of change, including asking for a reset link or setting a new password |
| TD-06: scenarios where the test checks every expected result | 53 of 57 scenarios fully checked | 54 of 57 scenarios fully checked | TC-206 now checks that all eight refused requests have no effect |

Scored by AI from reading the code, like the baseline.

### Extra bugs

Ten more bugs, each a different way for these features to go wrong, were all caught by TC-126 or TC-206 (`docs/evidence/bugs/extra_password_reset.py`). They were chosen after the tests were written and weren't run against the old tests, so they show that the new checks work but aren't before-and-after evidence.

### Left for later

- "Username or password is incorrect." now has another copy, in `test_password_reset.py` (CODE-04).
- TC-126's check of session B and the app stops at the first failure (CODE-02).
- The device tests weren't rerun, because no app or device test code changed.

## 2. TC-003, TC-125, TC-215, TC-301 and TC-406 (29 November 2026)

| Test | Before | Now |
|---|---|---|
| TC-003: sign in with an email address | Checked the 200 status and the username | Also checks the cookie, and that the session belongs to that user and opens the regulations |
| TC-125: sign-in ignores letter case | Checked the 200 status and the username, for both sign-ins in one test | Makes the same new checks as TC-003, and reports the username and email cases separately |
| TC-215: sign-in errors don't reveal whether an account exists | Checked the 401 status and the message | Also checks that no cookie is set, the person is still signed out, and the two refusals' headers match apart from the date |
| TC-301: sign in with an unknown user, or without a usable password | Checked the 401 status and the message for an unknown user | Also checks that no cookie is set and the person is still signed out. Tries an empty, missing and non-text password for a registered account |
| TC-406: passwords aren't trimmed | Checked only 401 and 200 | Checks the whole refusal and the whole sign-in, and also tries a password with different capital letters |

The non-device suite has 96 passes and 3 expected failures.

### The known sign-in bug

An empty, missing or non-text password answers 200 with PHP warnings instead of 401. TC-301 covers it in two ways, because an expected failure would also hide a new problem:

- Normal tests prove that nobody is signed in and no session token is sent.
- Three expected failures check for the correct refusal. With the bug fixed in a copy, they failed the run until their mark is removed, because `xfail_strict` is now on.

### Deliberate bugs

| When | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 of 23 |
| After improving TC-126 and TC-206 | 8 of 23 | 15 of 23 |
| After improving the five sign-in tests | 9 of 23 | 14 of 23 |

| Bug | Before | Now caught by | Predicted? |
|---|---|---|---|
| TD-06-1: signing in with an email address answers normally but creates no session | Missed | TC-003 and TC-125 | Yes |
| SEC-01-1: a wrong password is refused, but still gets a working session cookie | Caught only by TC-126 | TC-126, TC-215 and TC-406 | Yes |

### Scores

| What was counted | Baseline | Before this fix | After |
|---|---|---|---|
| API-01: API test functions that check that the status, headers and body agree | 20 of 35 | 20 of 35 | 25 of 35 |
| API-04: error responses that a test fully checks | 7 of 28 | 7 of 28 | 8 of 28 |
| SEC-01: sign-in and password protections that a test fully proves | 2 of 12 | 3 of 12 | 6 of 12 |
| TD-01: inputs where every group of values is tested | 2 of 13 | 2 of 13 | 3 of 13 |
| CODE-03: properties of test labels that are right across the suite | 4 of 7 | 4 of 7 | 5 of 7 |

### Extra bugs

Eight more sign-in bugs (`docs/evidence/bugs/extra_sign_in.py`) were run against these five tests only, original and improved. The originals caught none, and the improved ones caught all eight. The bugs were chosen after the checks were written, and other tests in the original suite may catch some of them.

They also found two mistakes in the first version of the improved tests, both fixed before committing: TC-125 no longer tried a fully capitalized username, and TC-301 couldn't tell if the server accepted an empty password.

### Left for later

- TC-215 still only warns about response time, so TD-06 stays at 54 of 57.
- The device tests weren't rerun, because no app or device test code changed.

## 3. TC-213 and TC-427 (29 November 2026)

**TC-213 couldn't detect SQL injection.** A SQL injection bug was put into sign-in, in a copy of the app. TC-213, a P0 test, still passed, and so did all 91 non-device baseline tests: its wrong password was refused even though the SQL ran. The app itself isn't vulnerable here. Reading the test hadn't shown this, so SEC-04's baseline is corrected from 3 to 2 of 10.

| Test | Before | Now |
|---|---|---|
| TC-213: SQL injection in the sign-in name fails | Checked the 401 status, the message and that no cookie is set | Also checks that the person is still signed out. A second case uses the account's right password, so it signs in if the SQL runs, and the test fails |
| TC-427: spaces around the sign-in name are ignored | Checked the 200 status and the username | Also checks the cookie, and that the session belongs to that user and opens the regulations |

The non-device suite has 97 passes and 3 expected failures. 9 of the 23 deliberate bugs are caught, as before.

| What was counted | Baseline | Before this fix | After |
|---|---|---|---|
| API-01: API test functions that check that the status, headers and body agree | 20 of 35 | 25 of 35 | 26 of 35 |
| API-03: actions where a test proves what changed and what didn't | 8 of 16 | 11 of 16 | 13 of 16 |
| SEC-01: sign-in and password protections that a test fully proves | 2 of 12 | 6 of 12 | 7 of 12 |
| SEC-04: places where harmful input is proven to be handled as plain text | 2 of 10, corrected from 3 | 2 of 10 | 3 of 10 |

`extra_sign_in.py` now has 10 extra bugs: the 8 above, SQL injection, and a problem with spaces around the username. Run against the seven sign-in tests, the originals caught 1 (through TC-213's cookie check) and the improved ones caught all 10. The bugs were chosen after seeing the tests, so they aren't a fair sample.

## 4. TC-204 and TC-221 (29 November 2026)

This time the bugs were run against the original tests **before** they were changed, because TC-213 had shown that reading a test isn't enough.

| Test | Before | Now |
|---|---|---|
| TC-204: another user's section heading can't be changed | Tried only a section the other user added | Tries an added and a locked section as separate cases. Each must give 404 "Regulation not found." and leave the owner's whole section unchanged |
| TC-221: only allowlisted files are served | 20 runs, 4 of which repeated another case because Playwright rewrote paths containing `..`. Checked the status and the message | 26 different runs, with paths sent exactly as written. Also checks the content type, that the session works in signed-in runs, and that the test database exists |

The non-device suite has 104 passes and 3 expected failures. The device tests weren't rerun, because no app or device test code changed.

| Bug | Predicted for the original tests | Original tests | Improved tests |
|---|---|---|---|
| SEC-03-1: another user's locked section answers 403 instead of 404 | Missed | Missed | Caught by TC-204's locked case |
| SEC-04-1: a path containing `..` sends the server's own file | Missed | Missed | Caught by TC-221 |
| A signed-in user can rename another user's locked section | Missed | Missed | Caught by TC-204's locked case |
| Any `.sqlite` file that exists can be downloaded | Missed | Missed | Caught by TC-221's test database case |
| Only `/%2e%2e/` paths get through | Missed | Missed | Caught by TC-221 |
| A signed-in user can rename another user's added section | Caught | Caught | Caught by TC-204 |
| A refused rename of another user's added section still saves the new heading | Caught | Caught | Caught by TC-204 |
| Any file in `backend` can be downloaded, but only when signed in | Caught | Caught | Caught by TC-221 |
| Only `..` after an allowed page gets through, such as `/login/../` | Not predicted: added after TC-221 was changed, to prove that new path | Missed | Caught by TC-221 |

All eight predictions were right. Except for SEC-03-1 and SEC-04-1, which were run against the whole suite, these bugs were run against TC-204 and TC-221 only (`docs/evidence/bugs/extra_access.py`).

| What was counted | Baseline | Before this fix | After |
|---|---|---|---|
| Deliberate bugs that made at least one non-device test fail | 3 of 23 | 9 of 23 | 11 of 23 |
| SEC-03: protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | 6 of 15, corrected from 7 | 7 of 15, corrected from 8 | 9 of 15 |
| SEC-04: places where harmful input is proven to be handled safely | 2 of 10 | 3 of 10 | 4 of 10 |
| TD-03: decisions where every combination that matters is tested | 2 of 7 | 2 of 7 | 3 of 7 |
| CODE-02: properties of how tests use lists of inputs that are right across the suite | 1 of 6 | 1 of 6 | 2 of 6 |

**SEC-03 corrected:** "The server's own files are never sent to a visitor" was scored "Meets" at baseline, but TC-221 missed the `.sqlite` bug.

TC-221's `/data/part91.sqlite` and `/.git/config` cases prove nothing where those files don't exist. They were kept for copies that have them.

## Result on `main` after the first four improvements

Run on `main` (commit `5edf3ba`) on 29 November 2026 at 22:28, with the device tests.

| Tests | Passed | Failed as expected | Failed | Time |
|---|---|---|---|---|
| API tests | 80 of 83 | 3 | 0 | 5.2 s |
| Component tests | 19 of 19 | 0 | 0 | 5.1 s |
| E2E tests | 5 of 5 | 0 | 0 | 1.8 s |
| Android device test (TC-023) | 1 of 1 | 0 | 0 | 51.7 s |
| iOS device test (TC-022) | 1 of 1 | 0 | 0 | 45.4 s |
| **All pytest tests** | **106 of 109** | **3** | **0** | **109.4 s** |

The 3 expected failures are TC-301's empty, missing and non-text passwords. The 6 Flutter unit tests, Ruff and the Flutter analysis also passed. The Locust load tests weren't run.

## 5. TC-118 and TC-230 (30 November 2026)

The bugs and predictions were written down first, then run against the original tests before any test was changed. This was the first use of the `improve-tests` skill.

| Test | Before | Now |
|---|---|---|
| TC-118: progress is tracked separately for each part | Checked how many items are covered in Part 61 and Part 91 | Also checks that nothing else changes in either list, and that every section and study item in `GET /api/regulations?part=` has exactly the documented fields and types, as JSON |
| TC-230: the app can write with a bearer token, but other websites can't | Saved a note, and checked that it stayed after another website was refused | Saves `covered`, `date` and `notes` alone, in three cases. Checks the whole response, the rest of the list and another user's list. The other website tries to change all three fields, and nothing in the user's list may change |

The scenarios were updated first, and the shared check is `tests/support/shapes.py`. The non-device suite has 106 passes and 3 expected failures. The device tests weren't rerun.

The website and the Flutter app always send all three fields together, so today's screens wouldn't show a bug that erases a field. The API documents each field as optional, so the rule still needs a test.

### Deliberate bugs

| When | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 of 23 |
| Before improving TC-118 and TC-230 | 11 of 23 | 12 of 23 |
| After improving TC-118 and TC-230 | 13 of 23 | 10 of 23 |

All 23 were rerun. The other bugs below are reported separately. Each was run against the whole suite, without the device tests.

| Bug | Predicted for the original tests | Original tests | Improved tests |
|---|---|---|---|
| API-02-1: every section in `GET /api/regulations?part=` includes `user_id` | Missed | Missed | Caught by TC-118 and TC-230 |
| API-03-3: saving a note erases the item's date | Missed | Missed | Caught by TC-230 |
| New 1: saving the covered mark erases the item's note | Missed | Missed | Caught by TC-230 |
| New 2: saving the date clears the covered mark | Missed | Missed | Caught by TC-230 |
| New 3: saving an item in Part 61 also changes a date in Part 91 | Missed | Missed | Caught by TC-118 |
| New 4: a save from another website is refused, but still changes the item's date | Missed | Missed | Caught by TC-230 |
| New 5: each study item in `GET /api/regulations?part=` includes `user_id` | Missed | Missed | Caught by TC-118 and TC-230 |
| New 6: an empty date is sent as `null`, which the Flutter app can't read | Missed | Missed | Caught by TC-118 and TC-230 |
| New 7: the response to `PATCH /api/subsections/:id?part=` leaves out `title` | Missed | Missed | Caught by TC-230 |
| New 8: `GET /api/regulations?part=` is labelled as HTML instead of JSON | Missed | Missed | Caught by TC-118 and TC-230 |
| Control 1: covering an item in Part 61 also covers one in Part 91 | Caught | Caught by TC-118 | Caught by TC-118 |
| Control 2: `covered` is sent as 1 or 0 instead of true or false | Caught by TC-118 and TC-131 | Caught by TC-118, TC-131, TC-201, TC-203 and TC-206 | Caught by the same five tests and TC-230 |

All 12 predictions of caught or missed were right. The prediction for control 2 named only two of the five tests that caught it. Most of these bugs were chosen at weak spots, so none of this is a general detection rate.

### Extra bugs

Chosen after the new checks were written, with predictions for both the original and the improved tests.

| Extra bug | Predicted: original / improved | Original tests | Improved tests |
|---|---|---|---|
| 1: saving the covered mark also sets the date | Missed / caught | Missed | Caught by TC-118 and TC-230 |
| 2: covering an item in Part 61 renames another Part 61 section | Missed / caught | Missed | Caught by TC-118 |
| 3: a save from another website is refused, but covers a different item | Missed / caught | Missed | Caught by TC-230 |
| 4: the response to saving a date shows the old date | Missed / caught | Missed | Caught by TC-230 |
| 5: `isLocked` is sent as 1 or 0 | Caught / caught | Caught | Caught |
| 6: saving a date also changes every other user's item with the same letter | Missed / missed | Missed | **Missed by the first version**, then caught by TC-230 |
| 7: the last section of every list is left out | Missed / missed, which was wrong | Caught by 7 test functions | Caught by the same 7 test functions |
| 8: the response to a save is labelled as HTML | Missed / caught | Missed | Caught by TC-230 |
| 9: unchecking covered isn't saved | Missed / caught | Missed | Caught by TC-230 |

**Extra 6** showed that the first version of TC-230 ignored other users, which API-03 requires. The check was added and every bug was rerun. Because the test was changed after seeing the result, catching Extra 6 isn't independent evidence.

### Scores

| What was counted | Baseline | Before this fix | After |
|---|---|---|---|
| Deliberate bugs that made at least one non-device test fail | 3 of 23 | 11 of 23 | 13 of 23 |
| API-03: actions where a test proves what changed and what didn't | 8 of 16 | 13 of 16 | 14 of 16 |
| API-02: kinds of response whose fields and types are fully checked | 6 of 13 | 6 of 13 | 8 of 13 |

No baseline score needed correcting. Other rules weren't rescored.

The files are `extra_saves.py`, `results-saves-*.json` and `results-after-tc-118-and-230.json`, in `docs/evidence/bugs/`. In the last one, "expected" is the expectation for the baseline. In `results-saves-original.json` and `results-saves-improved.json`, it is the prediction for the original tests.

### Left for later

- A bearer token with no `Origin` header, which is what the Flutter app sends, is planned for TC-207.
- The fields of five other kinds of response (API-02), and the content type of other JSON responses.

## 6. TC-006 and TC-525 (30 November 2026)

The bugs and predictions were written down first, then run against the original tests before any test was changed.

| Test | Before | Now |
|---|---|---|
| TC-525: nothing shows behind the iPhone status bar or home indicator | Checked the layout, and that a pop-up with an ordinary error message appears above the home indicator | Also checks that an error containing HTML is shown exactly as text, creates no image and runs no script. All the layout checks stay |
| TC-006: marking an item covered is saved | Checked the label, date and counts before and after a reload, at noon in New York | Runs at 00:30 in daylight saving time and at 23:30 in standard time, instead of noon. Also checks that the item's note stays, and through the API that nothing else in the list changes |

The scenarios were updated to match. The plan step of the `improve-tests` skill now compares the planned checks with everything each rule asks for. The non-device suite has 107 passes and 3 expected failures. The device tests weren't run.

### Deliberate bugs

| When | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 of 23 |
| Before improving TC-006 and TC-525 | 13 of 23 | 10 of 23 |
| After improving TC-006 and TC-525 | 15 of 23 | 8 of 23 |

All 23 were rerun. The 8 still missed need new tests. The other bugs below are reported separately. Each was run against the whole suite, without the device tests.

| Bug | Predicted for the original tests | Original tests | Improved tests |
|---|---|---|---|
| SEC-04-2: the pop-up message is inserted as HTML | Missed | Missed | Caught by TC-525 |
| TD-01-1: today's date comes from UTC | Missed | Missed | Caught by TC-006, in standard time |
| New 1: today's date always uses standard time (UTC−5) | Missed | Missed | Caught by TC-006, in daylight saving time |
| New 2: today's date always uses daylight saving time (UTC−4) | Missed | Missed | Caught by TC-006, in standard time |
| New 3: the page shows the local date but saves the UTC date | Missed | Missed | Caught by TC-006, in standard time |
| New 4: marking an item covered on the website erases its note | Missed | Missed | Caught by both TC-006 cases |
| New 5: the pop-up removes HTML tags instead of showing them as text | Missed | Missed | Caught by TC-525 |
| Control 1: the pop-up leaves out the server's error message | Caught by TC-525 | Caught by TC-525 | Caught by TC-525 |
| Control 2: the server ignores the date when the website saves | Caught by TC-006 and TC-230 | Caught by TC-006 and TC-230 | Caught by TC-006 and TC-230 |
| Control 3: the pop-up is drawn under the home indicator | Caught by TC-525 | Caught by TC-525 | Caught by TC-525 |

All 10 predictions were right. Most of these bugs were chosen at weak spots, so none of this is a general detection rate.

### Extra bugs

Chosen after the new checks were written, with predictions for both the original and the improved tests. All seven predictions were right.

| Extra bug | Original tests | Improved tests |
|---|---|---|
| 1: daylight saving time is treated as April to October only | Missed | **Still missed.** It needs a date just after the clocks change, which is left to TC-431 |
| 2: today's date is always New York's, wherever the person is | Missed | **Still missed.** It needs another time zone, which is left to TC-417 and TC-431 |
| 3: the pop-up shows `<` as `&lt;` | Missed | Caught by TC-525 |
| 4: only a failed heading save inserts its error as HTML | Missed | **Still missed.** TC-525 fails a study item save only. Today every error uses the same pop-up function |
| 5: marking an item covered on the website also changes the next item's note | Missed | Caught by TC-006 |
| 6: the date is shown one day early after a reload | Caught by TC-006 | Caught by TC-006 |
| 7: the pop-up cuts the message off after 60 characters | Missed | Caught by TC-525 |

TC-006 first checked the list right after the save, so catching Extra 5 could have depended on timing. The check was moved to the end and every bug was rerun, with the same results.

### Scores

| What was counted | Baseline | Before this fix | After |
|---|---|---|---|
| Deliberate bugs that made at least one non-device test fail | 3 of 23 | 13 of 23 | 15 of 23 |
| SEC-04: places where harmful input is proven to be handled safely | 2 of 10, corrected from 3 | 4 of 10 | 5 of 10 |
| TD-01: groups of input values tested | 22 of 49 | 23 of 49 | 24 of 49 |
| TD-01: inputs where every group of values is tested | 2 of 13 | 3 of 13 | 3 of 13, because a time zone without daylight saving time remains |

No baseline score needed correcting. Other rules weren't rescored.

The files are `extra_date_popup.py`, `results-date-popup-*.json` and `results-after-tc-006-and-525.json`, in `docs/evidence/bugs/`. In the last one, "expected" is the expectation for the baseline. In `results-date-popup-original.json` and `results-date-popup-improved.json`, it is the prediction for the original tests.

## 7. New tests TC-127, TC-128, TC-130, TC-223, TC-225 and TC-235 (30 November 2026)

These scenarios had no test. The bugs and predictions were written down first, then run against the suite before the new tests were written.

| New test | What it proves |
|---|---|
| TC-127: a new reset request cancels the previous link | The old link is refused and changes nothing, the new one sets the password, and another user's link isn't affected |
| TC-128: a reset link works only once | The second use is refused, the first new password still works, and the person stays signed in |
| TC-130: forgot password answers the same for an unknown email | `POST /api/auth/forgot-password` gives the same status, headers (except the date) and body. Only the known email gets a link, and nothing is printed for the unknown one. The page shows the same message |
| TC-223: extra fields on a study item are ignored | `PATCH /api/subsections/:id?part=` saves the note only. Nothing else changes in either part, or for another user |
| TC-225: an expired session counts as signed out | An expired cookie and an expired app token are refused by `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=`, and nothing changes. The other session still works. A session is stored to last 7 days, and works with a minute left |
| TC-235: a reset link expires after 30 minutes | A link is stored to last 30 minutes and works with a minute left. Expired, it is refused, the password doesn't change and the person stays signed in |

The scenarios were strengthened first. TC-127, TC-128 and TC-235 are P0 and marked `smoke`. Real reset links are read from the test server's log (`tests/support/server_log.py`), because the app has no email and the database stores only a hash. The six scenarios are 21 test cases. The non-device suite has 128 passes and 3 expected failures. The device tests weren't part of the bug runs, but passed in the full run below.

### Deliberate bugs

| When | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 of 23 |
| Before the new tests | 15 of 23 | 8 of 23 |
| After the new tests | 21 of 23 | 2 of 23 (TD-02-1 and API-04-1) |

All 23 were rerun. The other bugs below are reported separately. Each was run against the whole suite, without the device tests.

| Bug | Predicted without the new tests | Without the new tests | With the new tests |
|---|---|---|---|
| SEC-02-1: an expired session still works | Missed | Missed | Caught by TC-225 |
| TD-02-2: a reset link never expires | Missed | Missed | Caught by TC-235 |
| TD-04-1: a reset link can be used more than once | Missed | Missed | Caught by TC-128 |
| TD-05-1: asking for a new link doesn't cancel the old one | Missed | Missed | Caught by TC-127 |
| SEC-01-2: an unknown email gets a different answer | Missed | Missed | Caught by TC-130 |
| SEC-03-2: a study item's title can be changed | Missed | Missed | Caught by TC-223 |
| An expired app token still works | Missed | Missed | Caught by TC-225 |
| An expired session can't read, but can save | Missed | Missed | Caught by TC-225 |
| Sessions are stored to last 70 days | Missed | Missed | Caught by TC-225 |
| Finding one expired session signs the person out everywhere | Missed | Missed | Caught by TC-225 |
| A reset link lasts 24 hours | Missed | Missed | Caught by TC-235 |
| An expired link is refused, but the password changes anyway | Missed | Missed | Caught by TC-235 |
| A new link cancels every user's links | Missed | Missed | Caught by TC-127 |
| The answer for an unknown email has an extra header | Missed | Missed | Caught by TC-130 |
| A study item's code can be changed | Missed | Missed | Caught by TC-223 |
| Control 1: a valid reset link is refused | Caught by TC-126 | Caught by TC-126 and TC-206 | Caught by TC-126, TC-127, TC-128, TC-206 and TC-235 |
| Control 2: API-03-1, a reset doesn't save the new password | Caught by TC-126 | Caught by TC-126 | Caught by TC-126, TC-127, TC-128 and TC-235 |

All 17 predictions of caught or missed were right. The prediction for control 1 named one of the two tests. These bugs were chosen where there was known to be no test, so none of this is a general detection rate.

### Extra bugs

Chosen after the new checks were written, with predictions for the suite without and with the new tests. All eight predictions were right.

| Extra bug | Without the new tests | With the new tests |
|---|---|---|
| 1: an extra field can move a study item to another section | Missed | Caught by TC-223 |
| 2: an expired session still opens the tracker page | Missed | Caught by TC-225 |
| 3: an expired reset link is refused, but signs the person out | Missed | Caught by TC-235 |
| 4: asking for a link prints an unknown email in the server's output | Missed | Caught by TC-130 |
| 5: every use of a session makes it last another 7 days | Missed | **Still missed.** No test reads the stored expiry again after the session is used |
| 6: a reset link works for 5 minutes after it expires | Missed | Caught by TC-235 |
| 7: a session works for 30 seconds after it expires | Missed | **Still missed.** TC-225 uses a margin of a minute, which TD-02 accepts |
| 8: asking for a link takes half a second longer for a known email | Missed | **Still missed.** Response time isn't checked, because a fixed limit would fail at random |

### Scores

| What was counted | Baseline | Before the new tests | After |
|---|---|---|---|
| Deliberate bugs that made at least one non-device test fail | 3 of 23 | 15 of 23 | 21 of 23 |
| SEC-01: sign-in and password protections that a test fully proves | 2 of 12 | 7 of 12 | 8 of 12 |
| SEC-02: protections about staying signed in or being signed out that a test fully proves | 5 of 12 | 6 of 12 | 7 of 12 |
| SEC-03: protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | 6 of 15, corrected from 7 | 9 of 15 | 10 of 15 |
| API-02: kinds of response whose fields and types are fully checked | 6 of 13 | 8 of 13 | 9 of 13 |
| API-03: actions where a test proves what changed and what didn't | 8 of 16 | 14 of 16 | 15 of 16 |
| API-04: error responses that a test fully checks | 7 of 28 | 8 of 28 | 8 of 28. The refused reset link is now partly checked; a malformed or made-up link (TC-310) remains |
| TD-01: groups of input values tested | 22 of 49 | 24 of 49 | 26 of 49 |
| TD-02: limits where both sides are tested | 1 of 16 | Not measured | 3 of 16 |
| TD-04: things that change state where every listed move is tested | 1 of 7 | Not measured | 2 of 7 |
| TD-04: moves tested | 21 of 38 | Not measured | 27 of 38, including one move proven by the earlier sign-in improvements |
| TD-05: P0 scenarios with a test | 23 of 23 | 23 of 27 | 26 of 27. TC-234 has no test |

No baseline score needed correcting. The TD-04 request for a link counts as tested because TC-127 asks for real links and uses them; the page journey in TC-014 stays untested.

The files are `extra_sessions_links.py`, `results-sessions-links-*.json` and `results-after-group-1.json`, in `docs/evidence/bugs/`. In the last one, "expected" is the expectation for the baseline.

## Result with the six new tests

Run on 30 November 2026 at 13:07, with the device tests, before the new tests were committed.

| Tests | Passed | Failed as expected | Failed | Time |
|---|---|---|---|---|
| API tests | 101 of 104 | 3 | 0 | 8.0 s |
| Component tests | 19 of 19 | 0 | 0 | 5.0 s |
| E2E tests | 8 of 8 | 0 | 0 | 2.9 s |
| Android device test (TC-023) | 1 of 1 | 0 | 0 | 51.7 s |
| iOS device test (TC-022) | 1 of 1 | 0 | 0 | 46.5 s |
| **All pytest tests** | **130 of 133** | **3** | **0** | **114.2 s** |

The 6 Flutter unit tests, Ruff and the Flutter analysis also passed. The Locust load tests weren't run.
