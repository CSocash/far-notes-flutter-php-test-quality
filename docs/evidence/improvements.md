# Test improvements

A record of each improved test, with what it checked before and what it checks now. The rules are in `docs/test-quality-standard.md`, and the deliberate bugs are in `docs/evidence/bugs/`.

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
