# Test Quality Standard

The rules used to judge and improve the tests in this repository. Rules are added one at a time, once agreed.

- **Goal:** make the existing tests check more, and prove it.
- **Before:** `docs/evidence/baseline-assessment.md`, taken at the Git tag `baseline`.
- **Rule IDs** start with the area they come from, such as `API-01`. Each rule belongs to one of nine areas, except `GEN-01`, which applies to all of them. A test can be judged by several rules.
- **Results:** each test **meets**, **partly meets** or **doesn't meet** a rule. Some rules, such as `TD-01`, judge inputs or limits instead of tests, so their counts can't be added together.
- **Every rule has a baseline table** showing what was judged, what is tested, what is missing, and the result. Tables are filled from the code at the `baseline` tag and the results aren't changed afterward, except to correct a scoring mistake, which is noted under the table.
- **Tables are written in full:** each row makes sense on its own, in whole phrases, with every endpoint named and nothing shortened to "same" or "both". "Nothing is missing" and "None needed" are used instead of a dash.
- **The Plan column** says what happens to each gap: **Improve** an existing test, **Automate** an existing scenario, write a **New** scenario and test (only when agreed), or **Record** it as left untested. Plans may change.

## Scores so far

As of 30 November 2026, with the six new tests. The same scores, and how they were reached, are under each rule and in `docs/evidence/improvements.md`. The long baseline tables further down show the tests as they were at the `baseline` tag, so they don't change.

**Deliberate bugs caught: 21 of 23**, up from 3 at the baseline. This isn't a general detection rate, because most bugs were chosen at weak spots.

| Area | What is counted | Baseline | Now |
|---|---|---|---|
| ISTQB/test design | TD-01: inputs where every group of values is tested | 2 of 13 | 3 of 13 |
| ISTQB/test design | TD-02: limits where both sides are tested | 1 of 16 | 3 of 16 |
| ISTQB/test design | TD-03: decisions where every combination that matters is tested | 2 of 7 | 3 of 7 |
| ISTQB/test design | TD-04: things that change state where every listed move is tested | 1 of 7 | 2 of 7 |
| ISTQB/test design | TD-05: P0 scenarios with a test. Four scenarios became P0 after the baseline | 23 of 23 | 26 of 27 |
| ISTQB/test design | TD-05: P0 API tests that meet API-01 | 16 of 21 | Not measured yet |
| ISTQB/test design | TD-06: scenarios automated at the baseline where the test checks every expected result | 53 of 57 | 54 of 57 |
| API testing | API-01: original API test functions that check that the status, headers and body agree | 20 of 35 | 26 of 35 |
| API testing | API-02: kinds of response whose fields and types are fully checked | 6 of 13 | 9 of 13 |
| API testing | API-03: actions where a test proves what changed and what didn't | 8 of 16 | 15 of 16 |
| API testing | API-04: error responses that a test fully checks | 7 of 28 | 8 of 28 |
| Security testing | SEC-01: sign-in and password protections that a test fully proves | 2 of 12 | 8 of 12 |
| Security testing | SEC-02: protections about staying signed in or being signed out that a test fully proves | 5 of 12 | 7 of 12 |
| Security testing | SEC-03: protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | 6 of 15 (corrected from 7) | 10 of 15 |
| Security testing | SEC-04: places where harmful input is proven to be handled safely | 2 of 10 (corrected from 3) | 5 of 10 |
| Test code | CODE-01: properties of fixtures that are right across the suite | 5 of 9 | Not measured yet |
| Test code | CODE-02: properties of how tests use lists of inputs that are right across the suite | 1 of 6 | 2 of 6 |
| Test code | CODE-03: properties of test labels that are right across the suite | 4 of 7 | 5 of 7 |
| Test code | CODE-04: properties about avoiding duplication that are right across the suite | 1 of 8 | Not measured yet |
| Test code | CODE-05: properties of linting that are right across the suite | 3 of 7 | Not measured yet |
| UI testing | UI-01 to UI-04 | Outlined only | Outlined only |
| Mobile testing | MOB-01 to MOB-04 | Outlined only | Outlined only |
| Accessibility testing | A11Y-01 to A11Y-05 | Outlined only | Outlined only |
| Performance testing | PERF-01 to PERF-03 | Outlined only | Outlined only |
| Process and CI | PROC-01 to PROC-05. The pipeline (PROC-01) is on hold | Outlined only | Outlined only |

`GEN-01` is also only outlined. Apart from the bugs, scores come from AI reading the tests, so they involve judgment, and rows can't be added together.

## All rules

Only the rules in **bold** (TD-01 to TD-06, API-01 to API-04, SEC-01 to SEC-04, and CODE-01 to CODE-05) are written in full so far. The rest are outlines, and their details get agreed before they're used for scoring.

**Categories** are how scores are reported: response agreement, outcome, fault detection, input coverage, scenario match, reliability and realism, clarity. Fault detection is mainly measured by the deliberate bugs rather than by rules. Rules marked *whole suite* don't score single tests.

### General

| Rule | Name | What it's about | Category |
|---|---|---|---|
| GEN-01 | Prove the outcome | A test checks the real result, not only that something responded or appeared | Outcome |

GEN-01 is the principle behind many rules, such as API-03 and SEC-01 to SEC-03. To avoid counting a weakness twice, a test is scored on GEN-01 only when no area rule covers that outcome.

### ISTQB/test design (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| **TD-01** | Partitions | Group inputs that should be treated alike and test one from each group, valid and invalid | Input coverage |
| **TD-02** | Boundaries | Test the values on each side of a limit, such as 14 and 15 characters | Input coverage |
| **TD-03** | Decision tables | When the result depends on a combination of conditions, test each combination that matters | Input coverage |
| **TD-04** | State transitions | When something moves between states (signed out → signed in → expired), test the allowed moves and prove that the disallowed ones are refused | Input coverage |
| **TD-05** | Risk | Test the most damaging failures first and most thoroughly | Scenario match |
| **TD-06** | Traceability | Each test links to a scenario and checks all of its expected results | Scenario match |

### API testing (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| **API-01** | Agreement | Status, headers and body are all checked and tell the same story | Response agreement |
| **API-02** | Schema | The response has the right fields and types, and nothing that shouldn't be there | Response agreement |
| **API-03** | Side effects | Read the data back to prove what changed and what didn't | Outcome |
| **API-04** | Error responses | Each kind of error gives the right status and message | Response agreement |

### Security testing (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| **SEC-01** | Authentication | Wrong credentials gain nothing; right ones gain only that user's access | Outcome |
| **SEC-02** | Sessions | Sessions work while valid, and stop after logout, reset or expiry | Outcome |
| **SEC-03** | Access control | Users can't read or change anyone else's data or protected items | Outcome |
| **SEC-04** | Injection | Harmful input is handled as plain data and never run | Input coverage |

### Test code (pytest and Python) (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| **CODE-01** | Fixtures | Each test gets its own clean setup and cleans up after itself | Reliability and realism |
| **CODE-02** | Parametrization | The same check on many inputs is one test with a list of inputs | Clarity |
| **CODE-03** | Markers | Labels such as `smoke` and `mobile` are registered and accurate | Clarity |
| **CODE-04** | No duplication | Values and helpers are defined once | Clarity |
| **CODE-05** | Linting | A tool catches code mistakes automatically | Reliability and realism |

### UI testing (pass 2)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| UI-01 | Locators | Find elements the way a user would, by role, label or text | Reliability and realism |
| UI-02 | Auto-waiting | Wait for the page to reach a state, never for a fixed time | Reliability and realism |
| UI-03 | Page objects | Page details live in one place and assertions live in the tests | Clarity |
| UI-04 | Realistic stubs | Fake responses match what the real server sends | Reliability and realism |

### Mobile testing (pass 2)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| MOB-01 | Real app | Test the built app on a simulator, emulator or device | Reliability and realism |
| MOB-02 | Platform differences | Cover the places where iOS and Android behave differently | Input coverage |
| MOB-03 | Offline | Check what happens when the connection is lost and returns | Input coverage |
| MOB-04 | Interruptions | Check that backgrounding, calls and relaunching lose nothing | Input coverage |

### Accessibility testing (pass 2)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| A11Y-01 | Names | Controls have names that make sense to a screen reader | Outcome |
| A11Y-02 | Keyboard | Everything can be done without a mouse | Input coverage |
| A11Y-03 | Focus | Focus moves where the user expects | Outcome |
| A11Y-04 | Target size | Controls are big enough to tap | Outcome |
| A11Y-05 | Contrast | Text stands out enough to read | Outcome |

### Performance testing (pass 2)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| PERF-01 | Realistic load | Simulated users act like real ones | Reliability and realism |
| PERF-02 | Limits | A set limit decides whether the run passes or fails | Fault detection |
| PERF-03 | Content checks | Answers are still right under load, not only fast | Response agreement |

### Process and CI (throughout)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| PROC-01 | Pipeline | Tests run automatically on every change | Whole suite |
| PROC-02 | Reports | Results and trends are easy to see | Whole suite |
| PROC-03 | Coverage | Know what is and isn't tested | Whole suite |
| PROC-04 | Defect tracking | Bugs found are recorded and followed up | Whole suite |
| PROC-05 | Exit criteria | "Done" is defined in advance | Whole suite |

## Rules in full

**For all test design rules:** test variations at the lowest layer that can prove them. The API layer checks that the rule is connected: a valid case, a representative invalid case, the exact error, and nothing saved.

### Deliberate bugs

Each bug was chosen, with the expected result, before any test was improved. It was then put into a separate copy of the project at the Git tag `baseline`, and all the tests except the two device tests were run. All of this was done on 2026-11-29.

- **Control:** the unchanged copy passed all 91 tests.
- **Proof that each bug is real:** a separate check found the bug when it was added, and not before.
- **Result:** of the first 22 bugs, the baseline missed 19 and caught 3. The expectation was right for 21 of them: 19 misses and 2 controls caught. It was wrong for TD-03-1, which was expected to be missed. TD-03-2, a narrower bug added because of that, was also missed, making 20 missed and 3 caught out of 23.
- **This isn't a general detection rate.** Most bugs were chosen at weak spots already found by reading, so the share caught says how well the weak spots were predicted, not how good the suite is.
- **"Missed"** in the tables below means that all 91 tests passed with the bug in place.
- **After:** results in the "After" columns marked "so far" are from 29 and 30 November 2026, with TC-126 and TC-206 improved first (8 of the 23 bugs caught), then TC-003, TC-125, TC-215, TC-301 and TC-406 (9 of 23 caught), then TC-213 and TC-427 (still 9 of 23), then TC-204 and TC-221 (11 of 23), then TC-118 and TC-230 on 30 November (13 of 23), then TC-006 and TC-525 (15 of 23), then the new tests TC-127, TC-128, TC-130, TC-223, TC-225 and TC-235 (21 of 23). Other tests are unchanged. `docs/evidence/improvements.md` records each change. The baseline tables below each rule aren't changed.
- **Files:** `docs/evidence/bugs/` holds each bug as a patch, the results, and `run_bugs.py`, which repeats the runs. The CODE faults were run by hand, so they have no patches.

### TD-01: Partitions

**Rule:** For each input, list the groups of values the app should treat alike, and test at least one value from every group, valid and invalid. One value per group is enough unless another rule, such as TD-02, needs more.

A good invalid case:

- breaks one rule at a time, so the failure has one possible cause
- is refused for that reason (exact message), and nothing is saved
- has a valid case alongside it, proving that the input can work

Choose a value that would give a **different result** if the app treated its group wrongly. For times, that means near midnight.

**Category:** input coverage.

**Applies to:** each input, not each test. An input is scored by the groups tested across the suite. Length and size limits belong to TD-02.

| Result | When |
|---|---|
| Meets | Every group is tested, at the lowest suitable layer |
| Partly meets | Some groups, including at least one valid and one invalid where both exist |
| Doesn't meet | Only valid groups, only invalid groups, or none |

**New tests:** added only where a scenario already exists (such as TC-305, 306, 310, 312, 313, 314, 317 and 318). Other gaps are recorded, not filled. Three agreed exceptions get new scenarios: daylight saving time (TC-431), reset-link expiry (TD-02, TC-235), and a different user on the same browser (TD-04, TC-234). TC-432 (a past date) supplies the agreed API date cases.

**Source:** ISTQB CTFL v4.0, equivalence partitioning.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Inputs that meet it** | **2 of 13** | **3 of 13** so far |
| … partly meet / don't meet | 2 / 9 | 2 / 8 so far |
| **Groups tested** | 22 of 49 | 26 of 49 so far |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-01-1 | Today's date comes from UTC instead of the user's time zone | TC-006 and TC-431 | Missed | **Missed.** TC-006 sets the clock to noon in New York, when the date is the same in UTC |

#### Baseline result for each input

Scored by AI from reading the code at `baseline`. The groups are AI's judgment, based on the server's validation code. All are API inputs except the last, and UI tests aren't counted for those: TC-006, for example, saves a valid date through the browser.

| Input | Groups tested | Groups not tested | Count | Result | Plan |
|---|---|---|---|---|---|
| The username or email typed to sign in | A username; an email address; a different letter case; spaces around it; a name with no account | None | 5 of 5 | Meets | None needed |
| The password typed to sign in | The right password; a wrong password | An empty, missing or non-text password | 2 of 3 | Partly meets | Improve TC-301 so that it also tries an empty, missing and non-text password |
| The app's bearer token | A valid token; a malformed token; a token the server has never issued | None | 3 of 3 | Meets | None needed |
| A section's heading | Plain text; text containing HTML | A value that isn't text, such as a number | 2 of 3 | Doesn't meet | Automate TC-319 |
| A study item's notes | Plain text; text containing HTML | A value that isn't text, such as a number | 2 of 3 | Doesn't meet | Automate TC-315 |
| The `part` in the web address | 61; 91 | No part given (the server uses 91); a part that doesn't exist | 2 of 4 | Doesn't meet | Automate TC-312 for a part that doesn't exist. Record the missing part as untested, because it has no scenario |
| The username when creating an account | A valid username | Characters that aren't allowed; a username already in use | 1 of 3 | Doesn't meet | Automate TC-305 (characters) and TC-124 (already in use) |
| The email when creating an account | A valid email address | An address in the wrong format; an address already in use | 1 of 3 | Doesn't meet | Automate TC-306 (format) and TC-304 (already in use) |
| A study item's `covered` mark | True | False; a value that isn't true or false | 1 of 3 | Doesn't meet | Automate TC-009 (false) and TC-313 (not true or false) |
| The token in a password reset link | A valid token | A malformed token; a token the server has never issued; an expired token; a token already used | 1 of 5 | Doesn't meet | Automate TC-310 (malformed and never issued), TC-235 (expired) and TC-128 (already used) |
| The body of a request | A JSON object | Text that isn't valid JSON; valid JSON that isn't an object, such as `null` | 1 of 3 | Doesn't meet | Automate TC-317 (not valid JSON) and TC-318 (`null`) |
| A study item's `date` | None through the API | All 8 groups in the next table | 0 of 8 | Doesn't meet | See the next table |
| The moment an item is marked covered, in the user's time zone | During daylight saving time, by TC-006 | During standard time; in a time zone without daylight saving time | 1 of 3 | Partly meets | Improve TC-006 to use a time near midnight, and automate TC-431 |

**Corrected 2026-11-29:** the sign-in password was first scored as complete (2 of 2, with 3 inputs meeting the rule). The group "empty or not text" had been left out, and it hides a real bug (see API-04).

##### Groups for `date`

Results are from running `is_iso_date` (`backend/validation.php`) on 21 values on 2026-11-29.

| Group of dates | Valid or invalid | Example | What the server does | Scenario | Where it will be tested |
|---|---|---|---|---|---|
| Today's date | Valid | The current date | Accepts it | TC-101 | In the browser, by TC-006, which already does this |
| A date in the past | Valid | 1900-01-01 | Accepts it | TC-432 | Through the API |
| A date in the future | Valid | 9999-12-31 | Accepts it | TC-414 (documents current behavior; whether it should be allowed is an open question) | Recorded as a unit-test gap |
| An empty date, which clears it | Valid | "" | Accepts it | TC-416 | Recorded as a unit-test gap |
| A date that isn't on the calendar | Invalid | 2026-04-31, 2026-13-01 | Refuses it | TC-314 and TC-432 | Through the API, with one value |
| A date in the wrong format | Invalid | 06/01/2026, 2026-6-1 | Refuses it | TC-314 | Recorded as a unit-test gap |
| A date with something extra | Invalid | 2026-06-01T00:00, extra spaces, a line break | Refuses it | None | Recorded as a unit-test gap |
| A value that isn't text | Invalid | `null`, a number, true | Refuses it | TC-314 (tries `null` only) | Through the API, with one value |

**Decision:** three API cases prove that the endpoint uses the check and that a refused date changes nothing. The other groups are recorded as **unit gaps**, normally a developer's job. They aren't filled, because there are no PHP unit tests and adding them is outside this project's goal. So `date` can reach "partly meets" at most.

Past dates are positive cases: the business rules allow the date to be edited by hand.

##### Daylight saving time

The last input in the table is where daylight saving time (DST) matters, because the website and the Flutter app work out today's date from the device clock and time zone. The `date` field has no time or zone, and sessions, reset links and rate limits are compared as elapsed milliseconds.

TC-006 uses 1 June at noon in New York, when the local and UTC dates match. On 2026-11-29 `localDate` (`app-core.js`) was run beside three deliberately wrong versions:

| Moment (New York) | Correct date | UTC instead of local | Always UTC−5 | Always UTC−4 |
|---|---|---|---|---|
| 1 Jun, noon (TC-006) | 2026-06-01 | Missed | Missed | Missed |
| 1 Jun, 00:30 (DST) | 2026-06-01 | Missed | Caught | Missed |
| 1 Jun, 23:30 (DST) | 2026-06-01 | Caught | Missed | Missed |
| 15 Jan, 23:30 (standard) | 2026-01-15 | Caught | Missed | Caught |

The app's own function gave the right date each time. 1 June at 00:30 and 15 January at 23:30 together catch all three. TC-006 has used those two moments instead of noon since 30 November 2026.

### TD-02: Boundaries

**Rule:** For each limit, test the last value allowed and the first value refused. Values well away from the limit don't count, because an off-by-one bug gets past them.

A good boundary pair:

- has two values one step apart, such as 14 and 15 characters
- checks the outcome of both: the allowed one works, and the refused one gives the exact error and saves nothing
- uses the unit the limit is measured in (characters, bytes, attempts)

For limits with no refusal, such as midnight, check the result on each side.

**Time limits:** set the stored expiry in the test database rather than waiting. A small margin on each side is acceptable, because an exact millisecond can't be hit reliably.

**Category:** input coverage.

**Applies to:** each limit. A limit enforced in two places, such as registration and reset, needs a pair in one and a check that the other uses it.

| Result | When |
|---|---|
| Meets | Both sides are tested |
| Partly meets | One side is tested |
| Doesn't meet | Neither side is tested |

**New tests:** as in TD-01. TC-407 is tightened to exactly 16,384 and 16,385 bytes, and TC-403 gets a 0-character case.

**Source:** ISTQB CTFL v4.0, boundary value analysis (2-value).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Limits that meet it** | **1 of 16** | **3 of 16** so far |
| … partly meet / don't meet | 0 / 15 | 0 / 13 so far |
| **Sides tested** | 2 of 32 | 6 of 32 so far |
| **Deliberate bugs caught** | 0 of 2 | 1 of 2 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-02-1 | A 14-character password is accepted | TC-307 | Missed | **Missed.** Every account is created with a password that meets the 15-character minimum |
| TD-02-2 | A reset link never expires | TC-235 | Missed | **Missed.** The only working reset link in the tests, in TC-126, is still valid. No test uses an expired one |

#### Baseline result for each limit

Scored by AI from reading the code at `baseline`.

| Limit | Last value allowed / first value refused | Sides tested | Sides not tested | Scenario | Result | Plan |
|---|---|---|---|---|---|---|
| Number of sign-in attempts before being blocked | 8 attempts / 9 attempts | Both | None | TC-217 | Meets | None needed |
| Shortest password | 15 characters / 14 characters | Neither | Both | TC-400 (15) and TC-307 (14) | Doesn't meet | Automate TC-400 and TC-307 |
| Longest password | 1024 bytes / 1025 bytes | Neither | Both | TC-402 | Doesn't meet | Automate TC-402 |
| Shortest username | 1 character / 0 characters | Neither | Both | TC-403 (had only the 1-character side at baseline; the 0-character side was added afterward) | Doesn't meet | Automate TC-403 |
| Longest username | 64 characters / 65 characters | Neither | Both | TC-403 | Doesn't meet | Automate TC-403 |
| Longest email address | 254 characters / 255 characters | Neither | Both | TC-405 | Doesn't meet | Automate TC-405 |
| Largest request body | 16,384 bytes / 16,385 bytes | Neither | Both | TC-407 | Doesn't meet | Automate TC-407 |
| Number of accounts that can be created before being blocked | 5 attempts / 6 attempts | Neither | Both | TC-218 | Doesn't meet | Automate TC-218 |
| Number of reset links that can be requested before being blocked | 8 attempts / 9 attempts | Neither | Both | TC-219 | Doesn't meet | Automate TC-219 |
| How long a person stays blocked after too many attempts | Just before 15 minutes (still blocked) / just after (allowed again) | Neither | Both | None | Doesn't meet | Record as untested, because it has no scenario |
| How long a session lasts | Just before 7 days (still works) / just after (refused) | Neither. TC-129 checks only what the cookie says, not what the server does | Both | TC-225 (covers the side after 7 days) | Doesn't meet | Automate TC-225 for the side after 7 days. Record the side before 7 days as untested |
| How long a reset link lasts | Just before 30 minutes (still works) / just after (refused) | Neither | Both | TC-235 (written after the baseline) | Doesn't meet | Automate TC-235 |
| The last day of February | 29 February in a leap year (accepted) / in any other year (refused) | Neither | Both | TC-413 | Doesn't meet | Record as a unit-test gap |
| Local midnight, when today's date changes | 23:59 / 00:00 | Neither | Both | TC-431 (written after the baseline) | Doesn't meet | Automate TC-431 |
| The day daylight saving time starts (8 March 2026) | Before the change, at 00:30 / after it, at 23:30 | Neither | Both | TC-431 (written after the baseline) | Doesn't meet | Automate TC-431 |
| The day daylight saving time ends (1 November 2026) | Before the change, at 00:30 / after it, at 23:30 | Neither | Both | TC-431 (written after the baseline) | Doesn't meet | Automate TC-431 |

### TD-03: Decision tables

**Rule:** When a result depends on a combination of two or more conditions, write the combinations as a table with the expected result for each, and test every combination that matters.

A good decision table:

- leaves out impossible combinations, and merges those where a condition makes no difference, saying why
- has a test for each remaining row that checks that row's result
- covers the rows where one condition overrides another, because that's where bugs hide

**Category:** input coverage.

**Applies to:** each decision, not each test. A result that depends on one condition is a partition (TD-01).

| Result | When |
|---|---|
| Meets | Every row is tested |
| Partly meets | At least half of the rows are tested |
| Doesn't meet | Fewer than half are tested |

**New tests:** as in TD-01.

**Source:** ISTQB CTFL v4.0, decision table testing.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Decisions that meet it** | **2 of 7** | **3 of 7** so far |
| … partly meet / don't meet | 4 / 1 | 3 / 1 so far |
| **Deliberate bugs caught** | 1 of 2 | 2 of 2 so far |

Decisions are the headline. A count of combinations (37 of 55) would be inflated by the 16 that TC-221 tests.

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-03-1 | A bearer token is refused when there's no `Origin` header. It's also refused from another website, which made the bug broader than intended | TC-207, with a bearer token added | Missed | **Caught by TC-230, so the expectation was wrong.** TC-230 expects 403 for a token sent from another website but got 401, because the bug affects those requests too. No test sends a token without an `Origin` header |
| TD-03-2 | A bearer token is refused only when there's no `Origin` header, which is what the Flutter app sends. Added after TD-03-1 was caught | TC-207, with a bearer token added | Missed | **Missed.** Every test that sends a bearer token also sends an `Origin` header. The device tests, which weren't run, send one without |

#### Baseline result for each decision

Scored by AI from reading the code and tests at `baseline`. The combination of this website's origin and a cookie assumes that the browser sends an `Origin` header on E2E writes.

| Decision the app makes | Conditions that are combined | Combinations tested | Combinations not tested | Count | Result | Plan |
|---|---|---|---|---|---|---|
| Whether to send a file that should never be sent | 10 forbidden paths, each while signed in and signed out | The 8 ordinary paths, signed in and signed out (TC-221) | The 2 paths containing `..`, signed in and signed out: Playwright rewrites them before sending, so they repeat another case | 16 of 20 | Partly meets | Improve TC-221 to send those paths unchanged |
| Whether to show a page or redirect to another | The tracker page or a sign-in page, each while signed in and signed out | All of them (TC-200, TC-202, TC-002 and the E2E tests) | None | 4 of 4 | Meets | None needed |
| Whether to sign someone in | A known user with the right password; a known user with a wrong password; an unknown user with any password (the password makes no difference) | All of them (TC-003, TC-215 and TC-301) | None | 3 of 3 | Meets | None needed |
| Whether to accept a request, given the website or app it came from | Four origins (no `Origin` header, this website, the app, another website), each with no credentials, with a cookie and with a bearer token | 7 of the 12, one of them only by the E2E tests | No `Origin` header with a bearer token; this website with no credentials; this website with a bearer token; the app with no credentials; another website with no credentials | 7 of 12 | Partly meets | Automate TC-207 (no `Origin` header) and add a bearer token to it. Record the other four as untested |
| Whether to change a section's heading | Whether the section belongs to the user, whether it's locked, and whether it's requested under the right part | The user's own unlocked section; the user's own locked section; another user's unlocked section | Another user's locked section; the user's own unlocked section requested under the wrong part; the user's own locked section requested under the wrong part | 3 of 6 | Partly meets | Improve TC-204 to add another user's locked section. Extend TC-205 to sections, then automate it for the wrong part |
| Whether to change a study item | Whether the item belongs to the user, whether its section is locked, and whether it's requested under the right part | The user's own item in a locked section; another user's item | The user's own item in an unlocked section; an item requested under the wrong part | 2 of 4 | Partly meets | Automate TC-205 for the wrong part. Record the item in an unlocked section as untested |
| Which study items the website shows | The filter (All, Covered or Uncovered), each with and without a search | The All filter, with and without a search | The Covered filter with a search; the Covered filter without one; the Uncovered filter with a search; the Uncovered filter without one | 2 of 6 | Doesn't meet | Record as untested, because it adds breadth and not depth |

- **Another user's locked section:** "not yours" (404) must win over "locked" (403), because a 403 would reveal that the section exists. The code checks ownership first, but no test would notice if the order changed.
- **No `Origin` header with a bearer token** is what the Flutter app sends. Only the device tests cover it.
- **Score corrected 2026-11-29:** TC-221 was first scored as complete (20 of 20, with 3 decisions meeting the rule). Four of its 20 runs repeat other cases (see SEC-04).
- **Plan corrected 2026-11-29:** TC-205 covered only study items, so it's to be extended to sections. Another user's locked section goes into TC-204 instead of being recorded.

### TD-04: State transitions

**Rule:** When something moves between states, list the states and the moves. Test every allowed move, and prove that a move that shouldn't happen is refused and leaves the state unchanged.

A good transition test:

- proves the starting state first (a control check), so the result must come from the move
- checks the ending state by what it allows, not only by the response
- tests moves that should be impossible, especially out of an ended state: reused, expired, replaced

**Category:** input coverage.

**Applies to:** each thing with states, not each test.

| Result | When |
|---|---|
| Meets | Every listed move is tested |
| Partly meets | At least half of the moves are tested |
| Doesn't meet | Fewer than half are tested |

**New tests:** as in TD-01.

**Source:** ISTQB CTFL v4.0, state transition testing.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Things with states that meet it** | **1 of 7** | **2 of 7** so far |
| … partly meet / don't meet | 4 / 2 | 5 / 0 so far |
| **Moves tested** | 21 of 38 | 27 of 38 so far |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-04-1 | A reset link can be used more than once | TC-128 | Missed | **Missed.** TC-126 uses its reset link once and never tries it again |

#### Baseline result for each thing with states

Scored by AI from reading the code and tests at `baseline`. The states and moves are AI's judgment.

| What changes state | Moves tested | Moves not tested | Count | Result | Plan |
|---|---|---|---|---|---|
| A section of the list, which can be open or closed | It starts closed; its own button opens and closes it; one button opens or closes all sections; a search opens it; a newly added section starts open (TC-526 to 529, and 531) | None | 5 of 5 | Meets | None needed |
| A section's heading | It's added (TC-010); it's renamed (TC-010 and 519); a rename is cancelled (TC-519); renaming a locked heading is refused (TC-103) | A rename is saved when the user clicks away (TC-110) | 4 of 5 | Partly meets | Automate TC-110 |
| Sign-in attempts | A person goes from allowed to blocked; a blocked person is still refused with the right password (TC-217) | A blocked person is allowed again after 15 minutes | 2 of 3 | Partly meets | Record as untested, because it has no scenario |
| A study item | It's marked as covered; it's still covered after the page is reloaded (TC-006) | It's unmarked (TC-009); it's marked and unmarked quickly (TC-420) | 2 of 4 | Partly meets | Automate TC-009. Record TC-420 as untested |
| A change being saved | It's saved (TC-006); it can't be saved, and a message says so (TC-525) | The session ends while the user is working (TC-326); a later save works after an earlier one failed | 2 of 4 | Partly meets | Automate TC-326. Record saving after a failure as untested |
| A person, who can be signed in or signed out | See the next table | See the next table | 5 of 12 | Doesn't meet | See the next table |
| A password reset link | It's used to set a new password (TC-126, although it doesn't show that the password changed) | It's requested (TC-014); it's used a second time (TC-128); it's replaced by a newer link (TC-127); it expires (TC-235) | 1 of 5 | Doesn't meet | Automate TC-127, TC-128 and TC-235, and improve TC-126. Record TC-014 as untested |

##### Signed in or out

| What happens | What should result | Tested? | By which test | Plan |
|---|---|---|---|---|
| A signed-out person signs in with the right username or email and password | They're signed in | Yes | TC-002. TC-003, 125 and 427 check only the response | Improve TC-003, 125 and 427 so that they use the session |
| A signed-out person tries a wrong password, or a name with no account | They're still signed out | No | TC-213, 215 and 301 check that the request is refused, but none checks that the person is still signed out | Improve TC-213, 215 and 301 so that they end by checking `GET /api/auth/me` |
| A signed-out person creates an account | They're still signed out until they sign in | No | TC-123 describes it but isn't automated | Automate TC-123 |
| A signed-out person sends a forged or malformed session | They're still signed out | Yes | TC-210 and TC-232 | None needed |
| A signed-in person logs out | They're signed out, and their old session no longer works | Yes | TC-015, 209 and 231 | None needed |
| A signed-in person resets their password | They're signed out everywhere | Yes | TC-126 | Improve TC-126 so that it also tries the old and new passwords |
| A signed-in person's session passes 7 days | They're signed out | No | TC-225 describes it but isn't automated | Automate TC-225 |
| A signed-in person reloads the page | They're still signed in | Yes | TC-006 | None needed |
| A signed-in person logs out in another browser | They're still signed in here | No | TC-423 describes it but isn't automated | Automate TC-423 |
| A person logs out, then signs in again | They're signed in, with the same progress as before | No | No scenario describes it | Record as untested |
| A person logs out, then a different person signs in on the same browser | The second person sees only their own list | No | TC-234 (written after the baseline) describes it but isn't automated | Automate TC-234 |
| A signed-out person logs out again | They're still signed out, with no error | No | No scenario describes it | Record as untested |

**To improve:** TC-213, 215 and 301 should end by checking `/api/auth/me`. TC-123, 225, 423 and 234 should be automated.

**Open question:** when a save fails, `app.js` shows a message but leaves the box ticked, so the page shows something that isn't saved until it's reloaded. No rule found says what should happen.

### TD-05: Risk

**Rule:** Priority follows the damage a failure would cause, and the riskiest scenarios get the strongest tests.

- The priority matches the definitions in `docs/test-scenarios.md`.
- Every P0 scenario has a test in `smoke`.
- P0 tests meet every rule that applies to them before lower priorities are improved.

**Category:** scenario match.

**Applies to:** each scenario and its tests.

| Result | When |
|---|---|
| Meets | All that apply |
| Partly meets | The scenario has a test, but that test or its priority falls short |
| Doesn't meet | A P0 scenario has no test |

**Source:** ISTQB CTFL v4.0, risk-based testing.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Priorities written down; nothing about how strong a test must be | Written, with the checks above |
| **P0 scenarios with a test** | 23 of 23 | 26 of 27 so far (TC-234 has no test) |
| **P0 API tests that meet API-01** | **16 of 21** | Not measured yet |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-05-1 | Asking for a new reset link doesn't cancel the old one | TC-127 | Missed | **Missed.** No test successfully asks for a reset link: TC-126 puts one straight into the database, and TC-206's request is refused |

#### Baseline result

"Passes" and "falls short" each show one real case. The result covers the whole row.

| What was judged | Example that passes | Example that falls short | Count | Result | Plan |
|---|---|---|---|---|---|
| Whether each P0 scenario has a test | TC-203 (another user's study item can't be changed) has a test | None | 23 of 23 | Meets | Automate TC-127, 128, 234 and 235, which became P0 after the baseline |
| Whether each P0 scenario has a test in the `smoke` group | TC-203's test is marked `smoke` | None | 23 of 23 | Meets | Mark the tests for TC-127, 128, 234 and 235 as `smoke` when they're written |
| Whether each P0 API test meets API-01 | TC-203 checks the 404 status and the exact error message | TC-222 checks only the status codes of its responses | 16 of 21 | Partly meets | Improve TC-208, 212, 222 and both TC-229 tests |
| Whether each scenario's priority matches the definitions in `docs/test-scenarios.md` | TC-203 protects private data and is P0 | TC-128 stops a used reset link from getting someone into an account, but was P1 | Not fully checked | Partly meets | Done for TC-127 and TC-128. The other Security scenarios at P1 are an open question |

- **P0 API tests that fall short:** TC-208, 212, 222 and 229 (two tests).
- **API-01 by priority:** P0 16 of 21, P1 3 of 8, P2 1 of 5, P3 0 of 1.
- **Changed after the baseline:** TC-127 and 128 were raised to P0, and TC-234 and TC-235 (both P0) were added. P0 is now 27 scenarios, of which those four have no test. TC-225 stays at P1, because an expired session doesn't give control of the password.

### TD-06: Traceability

**Rule:** Every test names its scenario and checks all of that scenario's expected results. The expected results themselves must describe the outcome, not only the response. If a test needs a stronger check, update the scenario first, so the two stay in step.

**Category:** scenario match.

**Applies to:** each automated scenario and its tests.

| Result | When |
|---|---|
| Meets | Named, and every expected result is checked |
| Partly meets | Some expected results aren't checked |
| Doesn't meet | No scenario, or no expected result is checked |

**Source:** ISTQB CTFL v4.0, traceability.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Test names carried scenario IDs; completeness wasn't a rule | Written, with the checks above |
| **Automated scenarios with every expected result checked** | **53 of 57** | **54 of 57** so far |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| TD-06-1 | Signing in with an email address answers normally but creates no session | TC-003 and TC-125 | Missed | **Missed.** TC-003 and TC-125 check the 200 status and the username, but never use the session to open anything |

#### Baseline result

| What was judged | Example that passes | Example that falls short | Count | Result | Plan |
|---|---|---|---|---|---|
| Whether each test function names a scenario that exists | `test_tc_203_another_users_subsection_cant_be_changed` names TC-203, which is in `docs/test-scenarios.md` | None | 60 of 60 | Meets | None needed |
| Whether the tests for each automated scenario check every expected result | TC-203 expects a 404 message and an unchanged item, and its test checks both | TC-530 expects the count to go from "1/2" to "2/2", but its test checks only "2/2" | 53 of 57 | Partly meets | Improve TC-206, 215 and 530. TC-003 is improved under API-03 |
| Whether each scenario's expected results describe the outcome, and not only the response | TC-203 says "U1's item is unchanged" | TC-406 says only "Step 2 returns 401. Step 3 returns 200." | Not fully checked | Partly meets | Update each scenario before improving its test |

| Scenario | What it expects that its test doesn't check |
|---|---|
| TC-003 | The page redirects to `/`. Its test uses the API instead of the browser |
| TC-206 | A refused request to ask for a reset link, or to set a new password, has no effect |
| TC-215 | The two responses take a similar time. Its test only warns if they don't |
| TC-530 | The count shows "1/2" before the item is marked |

**Expected results that stop at the response:** at least TC-125, 126, 215, 301, 406 and 427. Not every scenario has been reviewed for this.

**Finding:** many weak tests are faithful to weak scenarios, so 53 of 57 looks better than the tests are. Each improvement changes the scenario first, then the test.

### API-01: Status, headers and body must agree

**Rule:** A test of an API response checks everything in the response that tells the caller what happened, and those parts must tell the same story.

| Response | Check |
|---|---|
| Success with a body | Exact status, and the values that show the request did what was asked |
| Error | Exact status, and the exact error message |
| Redirect | Exact status, and the `Location` header |
| No content (204) | Exact status, and an empty body |
| Sign-in, success | Also: a session cookie (website) or token (app) is issued |
| Sign-in, refused | Also: no cookie or token is issued |

**Category:** response agreement.

**Applies to:** the response a test is about. Setup and control calls need only a status check. When a shared helper checks the status, the test need not repeat it.

| Result | When |
|---|---|
| Meets | Every required part for its response type is checked |
| Partly meets | Status plus some of the required parts |
| Doesn't meet | Status only, or body only |

When a test is about several responses, it meets the rule only if all of them do. If some do and some don't, it partly meets it.

**Not covered here:** whether the session works, or anything else that happens afterward. Those are side effects and get their own rule.

**Source:** RFC 9110 (status codes, `Location`, 204), and the project's API reference for bodies.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Test functions that meet it** | **20 of 35** | **26 of 35** so far |
| … partly meet / don't meet | 13 / 2 | 8 / 1 so far |
| **Tests as pytest counts them** | 50 of 67 (15 partly, 2 don't) | 56 of 67 (10 partly, 1 doesn't) so far |
| **Example** | TC-406 checks only 401 and 200 | TC-406 checks the status, message, cookie and session, whether the password is refused or accepted |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

The "after" is measured against the same 35 original functions, each counted by its scenario and what it checks, even if tests are later combined (CODE-02). New tests are reported separately.

Use the **function** count as the headline. TC-221 (20 cases) and TC-206 (8 cases) supply 28 of the 50 cases that meet the rule.

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| SEC-01-1 | A wrong password is refused, but still gets a working session cookie. Shared with SEC-01 | TC-215 | Missed | **Missed.** TC-215 and TC-406 try a wrong password for a real account, but don't check whether a cookie came back. TC-213 does check, but for an account that doesn't exist, so no cookie is created |

#### Baseline result for each API test function

Scored by AI from reading the code at `baseline`.

| Test | What the test checks | What the test doesn't check | Result | Plan |
|---|---|---|---|---|
| TC-103, 118, 126, 131, 200, 201, 202, 203, 204, 206, 209, 210, 211, 213, 217, 221, 227, 228, 230 and 231 | Every required part of the response | Nothing is missing | Meets (20) | None needed |
| TC-003, 125 and 427 | The status and the username | That signing in sets a session cookie | Partly (3) | Improve all three to check the cookie |
| TC-129 and 208 | The status and the cookie's settings | The username in the body | Partly (2) | Improve both last, because the gain is small |
| TC-215 and 301 | The status and the error message | That a refused sign-in sets no cookie | Partly (2) | Improve both to check that no cookie is set |
| TC-020 | The status, the names of the fields, and the token's format | That the username is the right one | Partly | Improve to check the username |
| TC-212 | The status, and the note when it's read back | The note in the response to the save itself | Partly | Improve to check the note in that response |
| TC-229, for the app's own origins | The status and the CORS headers | That the 204 response has an empty body | Partly | Improve to check the empty body |
| TC-229, for other origins | Everything in the preflight response | The status and body of the `GET /api/auth/me` response | Partly | Improve to check both |
| TC-232 | Everything in the 401 response, and the body of the `GET /api/auth/me` response | The status of the `GET /api/auth/me` response | Partly | Improve to check that status |
| TC-233 | The status and the content type | That the content is the right file | Partly | Improve to check the content |
| TC-222 | The status of both responses, and the effect when it's read back | The body of both responses | Doesn't meet | Improve to check both bodies |
| TC-406 | The status of both responses | The error message and the lack of a cookie when refused; the username and the cookie when allowed | Doesn't meet | Improve to check all four |

**Judgment calls (agreed):**

- TC-217: the 8 failed attempts count as setup for the 9th, so checking only their status is enough.
- TC-118 and TC-131: the save counts as setup for the read that follows.
- TC-209: the logout counts as setup for the replayed cookie.

### API-02: The response has the right shape

**Rule:** For each kind of response, at least one test checks that it has exactly the right fields, each with the right type, and nothing that shouldn't be there.

A good schema check:

- compares the whole set of field names, so a missing or extra field fails
- checks types strictly: `true` isn't `1`, and `""` isn't `null`
- checks every item in a list, including nested ones, and that the list isn't empty
- proves that private data never appears: password hash or salt, `user_id`, another user's email
- checks that the content type is JSON

**Category:** response agreement.

**Applies to:** each kind of response, not each test. One full check per kind is enough.

| Result | When |
|---|---|
| Meets | Every field's name and type is checked, and there are no extras |
| Partly meets | Some fields are checked |
| Doesn't meet | None, or the status only |

The content type is reported on its own row and isn't part of the count.

**New tests:** prefer adding the check to an existing test that already gets the response.

**Source:** the project's API reference, and OWASP API3:2023 (excessive data exposure).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Kinds of response that meet it** | **6 of 13** | **9 of 13** so far |
| … partly meet / don't meet | 4 / 3 | 2 / 2 so far |
| **Deliberate bugs caught** | 0 of 1 | 1 of 1 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| API-02-1 | Every section the server returns includes `user_id` | TC-118 | Missed | **Missed.** The tests check the fields they need, but none checks that a section contains no other fields |

#### Baseline result for each kind of response

Scored by AI from reading the code and tests at `baseline`. "Passes" and "falls short" each show one real case.

| Response | Endpoint | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|---|
| Any error, as `{error}` | Any endpoint. The example is `PATCH /api/subsections/:id?part=` | TC-203 compares the whole body | None | Meets | None needed |
| An account was created | `POST /api/auth/register` | TC-001 compares the whole body | None | Meets | None needed |
| A person signed in on the website | `POST /api/auth/login` | TC-227 compares the whole body | None | Meets | None needed |
| A person logged out | `POST /api/auth/logout` | TC-231 compares the whole body | None | Meets | None needed |
| A new password was set | `POST /api/auth/reset-password` | TC-126 compares the whole body | None | Meets | None needed |
| Who is signed in, when nobody is | `GET /api/auth/me` | TC-232 compares the whole body | None | Meets | None needed |
| A person signed in on the app | `POST /api/auth/login` with `X-Far-Notes-Client: app` | TC-020 checks the exact field names and the token's format | TC-020 doesn't check the value or type of `username` | Partly meets | Improve TC-020 to check `username` |
| The list of sections and their study items | `GET /api/regulations?part=` | TC-118 checks that `covered` is exactly true | No test checks every field, or that there are no extra ones | Partly meets | Improve TC-118 to use the shared shape check |
| A section's heading was changed | `PATCH /api/regulations/:id?part=` | TC-211 checks the heading | No test checks `isLocked` and `subsections` in this response | Partly meets | Improve TC-222 to use the shared shape check |
| A study item was changed | `PATCH /api/subsections/:id?part=` | TC-230 checks `notes` | No test checks the other five fields in this response | Partly meets | Improve TC-212 to use the shared shape check |
| Who is signed in, when someone is | `GET /api/auth/me` | None | No test reads this response | Doesn't meet | Automate TC-224 |
| A reset link was requested | `POST /api/auth/forgot-password` | None | No test gets a successful response from it | Doesn't meet | Automate TC-130 |
| A section was added | `POST /api/regulations?part=` | None | TC-010 checks only the 201 status | Doesn't meet | Improve `create_section`, the test helper that gets this response |
| The content type of any JSON response | Any endpoint | None | No API test checks it. TC-233 checks the content type of a JavaScript file | Doesn't meet (not counted) | Improve by adding it to the shared shape check |

The Flutter app reads these types strictly: `null` for `date` or `notes` would make it fail to load the list (`app/lib/core.dart:18`). Only the device tests read real server data through that code.

The same check can be run on the stubs in `tests/mocks/data.py` for UI-04. It's written once, in plain Python (`tests/support/shapes.py`).

**Plan changed 30 November 2026:** the response to changing a study item is checked by TC-230 instead of TC-212, because TC-230 already compares that whole response. The content type is now checked for the list and for a changed study item, but not for other JSON responses.

### API-03: Prove the side effect

**Rule:** After a request that changes something, or is refused, read the data back and prove what changed and what didn't.

A good side-effect check:

- reads back through a separate request, not the same response
- after success: the change is there, and nearby data is untouched (the item's other fields, other items, other users)
- after a refusal: the data is the same as before, and the refused request was otherwise valid, so it could have had an effect
- proves the use, not only the record: a new password signs in, a new session opens the list

**Category:** outcome.

**Applies to:** each write, allowed and refused. "Allowed" means that the server does it: did the change really happen, and nothing else? "Refused" means that the server says no: did nothing change?

| Result | When |
|---|---|
| Meets | Every effect is proved |
| Partly meets | Some effects are proved |
| Doesn't meet | None is proved |

**Source:** RFC 9110 (what each method means), and ISTQB CTFL v4.0 (expected results).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Writes that meet it** | **8 of 16** | **15 of 16** so far |
| … partly meet / don't meet | 5 / 3 | 1 / 0 so far |
| **Deliberate bugs caught** | 0 of 3 | 3 of 3 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| API-03-1 | Resetting a password says it worked but doesn't save the new password | TC-126 | Missed | **Missed.** TC-126 checks the success message and that the user is signed out, but never signs in with the new password |
| API-03-2 | A request for a reset link from another website is refused, but still replaces the user's existing link | TC-206 | Missed | **Missed.** TC-206 checks the 403 and its message, but its "nothing changed" check for `POST /api/auth/forgot-password` always passes |
| API-03-3 | Saving a note also erases the item's date | TC-230 | Missed | **Missed.** The API tests that save a note use items that have no date, so there's nothing to erase |

#### Baseline result for each write

Scored by AI from reading the code and tests at `baseline`.

| What the user tries to do | Outcome | Endpoint | A test that proves the effect | What isn't proved | Result | Plan |
|---|---|---|---|---|---|---|
| Create an account | Allowed | `POST /api/auth/register` | TC-131: the new account has its own study lists | Nothing is missing | Meets | None needed |
| Create an account | Refused | `POST /api/auth/register` | TC-206: the account can't sign in, so it wasn't created | No test tries invalid details, or details already in use | Partly meets | Automate TC-305 and TC-306 |
| Sign in | Allowed | `POST /api/auth/login` | TC-020: the token it returns opens the study list | TC-003, 125, 406 and 427 never use the session they get | Partly meets | Improve TC-003, 125, 406 and 427 to use the session |
| Sign in | Refused | `POST /api/auth/login` | TC-213: no cookie is set | TC-215 and 301 don't check for a cookie, and none of the three checks that the person is still signed out | Partly meets | Improve TC-213, 215 and 301 to check both |
| Log out | Allowed | `POST /api/auth/logout` | TC-209: the old cookie no longer works | Nothing is missing | Meets | None needed |
| Log out | Refused | `POST /api/auth/logout` | TC-206: the person is still signed in | Nothing is missing | Meets | None needed |
| Ask for a reset link | Allowed | `POST /api/auth/forgot-password` | None | No test does this successfully | Doesn't meet | Automate TC-127 |
| Ask for a reset link | Refused | `POST /api/auth/forgot-password` | None | TC-206 has a check that always passes (`lambda: True`) | Doesn't meet | Improve TC-206 to check that the person's existing link still works |
| Set a new password from a link | Allowed | `POST /api/auth/reset-password` | TC-126: every old session is ended | TC-126 never tries the new or old password | Partly meets | Improve TC-126 to try both passwords |
| Set a new password from a link | Refused | `POST /api/auth/reset-password` | None | TC-206 has a check that always passes, and its link is made up, so the password couldn't change anyway | Doesn't meet | Improve TC-206 to use a real link and check that the old password still works |
| Add a section | Allowed | `POST /api/regulations?part=` | TC-010: the section is still there after a reload | Nothing is missing | Meets | None needed |
| Add a section | Refused | `POST /api/regulations?part=` | TC-201: the number of sections is the same | Nothing is missing | Meets | None needed |
| Rename a section | Allowed | `PATCH /api/regulations/:id?part=` | TC-222: the name changed, and it's still unlocked and in Part 91 | Nothing is missing | Meets | None needed |
| Rename a section | Refused | `PATCH /api/regulations/:id?part=` | TC-204: the owner's heading is unchanged | Nothing is missing | Meets | None needed |
| Change a study item (its covered mark, date or notes) | Allowed | `PATCH /api/subsections/:id?part=` | TC-118: exactly one item is now covered | TC-230 saves notes but doesn't check that the covered mark and date stayed the same | Partly meets | Improve TC-230 to check the item's other fields |
| Change a study item (its covered mark, date or notes) | Refused | `PATCH /api/subsections/:id?part=` | TC-203: the owner's item is unchanged | Nothing is missing | Meets | None needed |

### API-04: Error responses

**Rule:** Every error the server can return has a test that causes it and checks the exact status and message, that the body is JSON, and that it reveals nothing internal (file paths, code, SQL).

- The request breaks one rule at a time, so only that error can explain the result.
- Wrong types and missing values count as causes, not only wrong values.

**Category:** response agreement.

**Applies to:** each error.

| Result | When |
|---|---|
| Meets | Every known cause gives the right error |
| Partly meets | Some causes are tested |
| Doesn't meet | No API test causes it |

**Source:** RFC 9110 (4xx and 5xx), and OWASP API8:2023 (security misconfiguration).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Errors that meet it** | **7 of 28** | **8 of 28** so far |
| … partly meet / don't meet | 1 / 20 | 1 / 19 so far |
| **Deliberate bugs caught** | 0 of 1 | 0 of 1 so far |
| **Real bugs found** | None | 1 so far (below), while writing this rule |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| API-04-1 | An impossible date is saved, because the date check is removed | TC-432 | Missed | **Missed.** No API test sends a date, so a bad date is never tried |

**Real bug found:** signing in with an empty, missing or non-text password answers 200 as HTML, with PHP warnings that show server file paths, instead of 401 as JSON. No cookie is set. Confirmed on a throwaway server on 2026-11-29, with a wrong password as the control. Not fixed: it gets a test that fails until it is.

#### Baseline result for each error

Scored by AI from reading the code and tests at `baseline`. The JSON content type and leaked detail aren't checked by any API test, so they're left out of these results and covered by API-02's content-type row.

| Error message | Status | Endpoint that returns it | API test that causes it | Result | Plan |
|---|---|---|---|---|---|
| Sign in required. | 401 | `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | TC-201 | Meets | None needed |
| Username or password is incorrect. | 401 | `POST /api/auth/login` | TC-301, but not with an empty password (a known bug) | Partly meets | Improve TC-301 to try an empty, missing and non-text password |
| Request origin is not allowed. | 403 | All eight endpoints that change something: `POST` to `/api/auth/login`, `/register`, `/logout`, `/forgot-password` and `/reset-password`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | TC-206 | Meets | None needed |
| This regulation heading is protected and cannot be edited. | 403 | `PATCH /api/regulations/:id?part=` | TC-103 | Meets | None needed |
| Regulation not found. | 404 | `PATCH /api/regulations/:id?part=` | TC-204 | Meets | None needed |
| Subsection not found. | 404 | `PATCH /api/subsections/:id?part=` | TC-203 | Meets | None needed |
| Not found. | 404 | Any page or file that isn't on the allowed list | TC-221 | Meets | None needed |
| Too many sign-in attempts. Please wait 15 minutes and try again. | 429 | `POST /api/auth/login` | TC-217 | Meets | None needed |
| API endpoint not found. | 404 | Any address under `/api/` that doesn't exist | None | Doesn't meet | Automate TC-321 |
| Method not allowed. | 405 | Any page or file, when the method isn't `GET` or `HEAD` | None | Doesn't meet | Automate TC-226 |
| That username or email is already in use. | 409 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-124 |
| Request body is too large. | 413 | Every endpoint that reads a request body | None | Doesn't meet | Automate TC-407 |
| Too many account creation attempts. Please wait 15 minutes and try again. | 429 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-218 |
| Too many reset requests. Please wait 15 minutes and try again. | 429 | `POST /api/auth/forgot-password` | None | Doesn't meet | Automate TC-219 |
| Username must be 1-64 characters and use only letters, numbers, periods, underscores, or hyphens. | 400 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-305 |
| Enter a valid email address. | 400 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-306 |
| Password must be at least 15 characters. | 400 | `POST /api/auth/register` and `POST /api/auth/reset-password` | None | Doesn't meet | Automate TC-307 (creating an account) and TC-311 (setting a new password) |
| Password must be 1024 bytes or fewer. | 400 | `POST /api/auth/register` and `POST /api/auth/reset-password` | None | Doesn't meet | Automate TC-402 |
| This reset link is invalid or has expired. Request a new one. | 400 | `POST /api/auth/reset-password` | None | Doesn't meet | Automate TC-310 |
| Part must be 61 or 91. | 400 | `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | None | Doesn't meet | Automate TC-312 |
| Regulation must be text. | 400 | `POST /api/regulations?part=` and `PATCH /api/regulations/:id?part=` | None | Doesn't meet | Automate TC-319 |
| Covered must be true or false. | 400 | `PATCH /api/subsections/:id?part=` | None | Doesn't meet | Automate TC-313 |
| Date must be a valid YYYY-MM-DD date. | 400 | `PATCH /api/subsections/:id?part=` | None | Doesn't meet | Automate TC-432 |
| Notes must be text. | 400 | `PATCH /api/subsections/:id?part=` | None | Doesn't meet | Automate TC-315 |
| Provide at least one field to update. | 400 | `PATCH /api/subsections/:id?part=` | None | Doesn't meet | Automate TC-316 |
| Request body must be valid JSON. | 400 | Every endpoint that reads a request body | None | Doesn't meet | Automate TC-317 |
| Invalid request URL. | 400 | Any address that can't be read as a web address | None | Doesn't meet | Record as untested, because it has no scenario |
| An unexpected server error occurred. | 500 | Any endpoint | None | Doesn't meet | Record as untested, because it's hard to cause safely |

### SEC-01: Authentication

**Rule:** Wrong credentials gain nothing, right credentials open only that person's account, and the answer reveals nothing about anyone else's.

A good authentication test:

- proves that a refused person is still signed out: no cookie or token, and `GET /api/auth/me` says so
- includes a control: the same request with the right password works, so the refusal has only one cause
- tries near misses: empty, missing, wrong type, extra spaces, different case, an old password
- checks that the refusal is the same whether or not the account exists
- checks that guessing is limited, and that the right password doesn't get around the limit

**Category:** outcome.

**Applies to:** each way authentication could fail. Whether the response looks right belongs to the API rules.

| Result | When |
|---|---|
| Meets | Fully proved |
| Partly meets | Some of it is proved |
| Doesn't meet | No API or E2E test proves it |

**Source:** OWASP ASVS (authentication), OWASP WSTG (authentication and identity testing), and OWASP API2:2023.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Protections that meet it** | **2 of 12** | **8 of 12** so far |
| … partly meet / don't meet | 4 / 6 | 1 / 3 so far |
| **Deliberate bugs caught** | 0 of 2 | 2 of 2 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| SEC-01-1 | A wrong password is refused, but still gets a working session cookie. Shared with API-01 | TC-215 | Missed | **Missed.** TC-215 and TC-406 try a wrong password for a real account, but don't check whether a cookie came back. TC-213 does check, but for an account that doesn't exist, so no cookie is created |
| SEC-01-2 | Asking for a reset link answers differently for an unknown email | TC-130 | Missed | **Missed.** The only test of `POST /api/auth/forgot-password` is TC-206, which is refused for coming from another website before any email is looked up |

API-03's first bug, the reset that doesn't change the password, covers the old-password row.

#### Baseline result for each protection

Scored by AI from reading the code and tests at `baseline`.

| What must be true | Endpoint | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| A wrong password doesn't sign a person in | `POST /api/auth/login` | TC-215 checks that the request is refused | That no cookie is set, and that the person is still signed out | Partly meets | Improve TC-215 to check both |
| A person with no account can't sign in | `POST /api/auth/login` | TC-213 checks that the request is refused and that no cookie is set | TC-301 doesn't check for a cookie, and neither test checks that the person is still signed out | Partly meets | Improve TC-213 and TC-301 to check both |
| An empty, missing or non-text password doesn't sign a person in | `POST /api/auth/login` | None. TC-302 checks only that the website's form blocks an empty password | Everything. The server has a known bug here: it answers 200 | Doesn't meet | Improve TC-301 to try all three |
| A password that's almost right is refused | `POST /api/auth/login` | TC-406: the password without its spaces is refused | TC-406 checks only the status, and no test tries a different letter case | Partly meets | Improve TC-406 to check the whole response and a different letter case |
| The right password opens only that person's account | `POST /api/auth/login` | TC-002 shows that person's username, and TC-131 shows that each person has their own list | Nothing is missing | Meets | None needed |
| A person's old password stops working after a reset | `POST /api/auth/login`, after `POST /api/auth/reset-password` | None. TC-126 resets the password but never tries one | Everything | Doesn't meet | Improve TC-126 to try the old and new passwords |
| Creating an account doesn't sign a person in | `POST /api/auth/register` | None | Everything | Doesn't meet | Automate TC-123 |
| Signing in doesn't reveal which accounts exist | `POST /api/auth/login` | TC-215: the error message is the same whether or not the account exists | TC-215 only warns about the response time, and never fails because of it | Partly meets | Keep the response time as a warning |
| Asking for a reset link doesn't reveal which accounts exist | `POST /api/auth/forgot-password` | None | Everything | Doesn't meet | Automate TC-130 |
| The number of password guesses is limited | `POST /api/auth/login` | TC-217: the 9th attempt is blocked, even with the right password | Nothing is missing | Meets | None needed |
| The number of accounts created, and of reset links requested, is limited | `POST /api/auth/register` and `POST /api/auth/forgot-password` | None | Everything | Doesn't meet | Automate TC-218 and TC-219 |
| Passwords and password hashes never appear in a response | `GET /api/auth/me` | None | Everything | Doesn't meet | Automate TC-224 |

**Judgment calls (agreed):**

- Response time stays a warning, because a fixed limit would fail at random on a busy computer. That row can reach "partly meets" at most.
- Two known behaviors are left out: registering reveals whether a name is taken (TC-216), and resetting a password has no limit on attempts (TC-220).
- A weakness can appear under several rules: TC-215's missing cookie check counts in API-01, API-03 and SEC-01. Results are never added across rules, so nothing is counted twice, but improving one test can raise several scores.

### SEC-02: Sessions

**Rule:** A session works only for its owner, only while it's valid, and stops on the server when it ends. Ending one session affects only the sessions it should.

A good session test:

- proves that the session works first (a control), so its end is the only explanation for the refusal
- replays the old token by hand instead of trusting that the browser forgot it
- covers both kinds: the website's cookie and the app's bearer token
- checks who is not affected: the person's other sessions, and other users
- sets the expiry in the test database instead of waiting

**Category:** outcome.

**Applies to:** each session protection.

| Result | When |
|---|---|
| Meets | Fully proved |
| Partly meets | Some of it is proved |
| Doesn't meet | No API or E2E test proves it |

**Source:** OWASP ASVS (session management), and OWASP WSTG (session management testing).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Protections that meet it** | **5 of 12** | **7 of 12** so far |
| … partly meet / don't meet | 1 / 6 | 0 / 5 so far |
| **Deliberate bugs caught** | 0 of 2 | 2 of 2 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| SEC-02-1 | An expired session still works, because the expiry check is removed | TC-225 | Missed | **Missed.** TC-209 tests a signed-out session and TC-210 a forged one. No test uses an expired session |
| SEC-02-2 | Resetting one password signs out every user, because the `WHERE` is removed | TC-126 | Missed | **Missed.** TC-126 checks that the user who reset their password is signed out, but not that a different user is still signed in |

#### Baseline result for each protection

Scored by AI from reading the code and tests at `baseline`.

| What must be true | Endpoint | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| Scripts on a page, and other websites, can't use the session cookie | `POST /api/auth/login` | TC-129 checks all of the cookie's settings | Nothing is missing | Meets | None needed |
| Signing in on the website never shows the session token | `POST /api/auth/login` | TC-227: the token is only in the cookie | Nothing is missing | Meets | None needed |
| A session that's made up or malformed is refused | `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | TC-210 (a forged cookie) and TC-232 (malformed and unknown app tokens) | Nothing is missing | Meets | None needed |
| A request that comes from the app's origin ignores the website's cookie | `GET /api/regulations?part=` and `PATCH /api/subsections/:id?part=` | TC-228 | Nothing is missing | Meets | None needed |
| Logging out ends the session on the server | `POST /api/auth/logout` | TC-209 (the website's cookie) and TC-231 (the app's token) | Nothing is missing | Meets | None needed |
| Resetting a password ends all of that person's sessions, and nobody else's | `POST /api/auth/reset-password` | TC-126: two website sessions are ended | That the person's app session is ended, and that another person stays signed in | Partly meets | Improve TC-126 to check both |
| Logging out removes the cookie from the browser | `POST /api/auth/logout` | None. TC-209 and TC-015 check only the server's side | Everything | Doesn't meet | Improve TC-209 to check that the response clears the cookie |
| Logging out leaves the person's other sessions alone | `POST /api/auth/logout` | None | Everything | Doesn't meet | Automate TC-423 |
| A session stops working after 7 days | `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | None. TC-129 checks only what the cookie says | Everything | Doesn't meet | Automate TC-225 |
| Every sign-in gets a new token | `POST /api/auth/login` | None | Everything | Doesn't meet | Improve TC-129 to sign in twice and compare the tokens |
| If the session ends while the tracker is open, the person is sent to sign in | `PATCH /api/subsections/:id?part=` | None | Everything | Doesn't meet | Automate TC-326 |
| The database stores only a hash of the token | None. This is checked in the database | None | Everything | Doesn't meet | Record as untested, because it has no scenario |

**Judgment calls (agreed):**

- The stored hash is recorded, not tested: it has no scenario, and it checks how the server works inside rather than anything a user can see.
- The cookie has no `Secure` setting. That's a documented choice for a local app on plain `http`, so it isn't scored as a gap.
- TD-04 asks whether each move between states is tested; SEC-02 asks whether each protection is proved. Logout, reset and expiry appear in both and aren't added together.

### SEC-03: Access control

**Rule:** People can read and change only what's theirs, protected things stay protected even from their owner, and a refusal doesn't reveal what exists.

A good access control test:

- uses two real accounts, one owner and one attacker, both signed in
- uses a request that would succeed for the owner (a control), so ownership is the only reason for the refusal
- checks the refusal and the data, read back as the owner
- tries every way to reach the same thing: each endpoint, the wrong part, extra fields in the body
- checks that someone else's item gets the same answer as one that doesn't exist

**Category:** outcome.

**Applies to:** each protection.

| Result | When |
|---|---|
| Meets | Fully proved |
| Partly meets | Some of it is proved |
| Doesn't meet | No API or E2E test proves it |

**Source:** OWASP API1:2023, API3:2023 and API5:2023, and OWASP WSTG (authorization testing).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Protections that meet it** | **6 of 15** (corrected from 7, below) | **10 of 15** so far |
| … partly meet / don't meet | 4 / 5 | 2 / 3 so far |
| **Deliberate bugs caught** | 1 of 3 | 3 of 3 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| SEC-03-1 | Another user's locked section answers 403 instead of 404, because the locked check runs before the ownership check | TC-204 | Missed | **Missed.** TC-204 tries another user's custom section, which is unlocked. No test tries another user's locked section |
| SEC-03-2 | A study item's title can be changed through the API | TC-223 | Missed | **Missed.** TC-222 sends extra fields to `PATCH /api/regulations/:id`. No test sends a title to `PATCH /api/subsections/:id` |
| SEC-03-3 | Another user's study item can be changed, because the ownership check is removed. This is a control, which shows where the original tests were already strong | TC-203 | Caught | **Caught by TC-203, as expected.** One user tries to change another's item, and the test failed when the change was no longer refused |

#### Baseline result for each protection

Scored by AI from reading the code and tests at `baseline`. All seven protections that meet the rule are covered by P0 tests.

| What must be true | Endpoint | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| Signed-out visitors are sent to the sign-in page | `GET` `/`, `/index.html`, `/app.js` and `/app-core.js` | TC-200 | Nothing is missing | Meets | None needed |
| A person sees only their own list | `GET /api/regulations?part=` | TC-131: a second person's list has its own items, with no progress or notes from the first | Nothing is missing | Meets | None needed |
| A person can't change another user's study item | `PATCH /api/subsections/:id?part=` | TC-203: the request is refused, and the item is unchanged for its owner | Nothing is missing | Meets | None needed |
| A person can't rename a section that another user added | `PATCH /api/regulations/:id?part=` | TC-204: the request is refused, and the heading is unchanged for its owner | Nothing is missing | Meets | None needed |
| A person can't rename a locked section, even in their own list | `PATCH /api/regulations/:id?part=` | TC-103: the request is refused, and the heading is unchanged | Nothing is missing | Meets | None needed |
| The server's own files are never sent to a visitor | `GET` any address that isn't on the allowed list | TC-221 | That a database file can't be downloaded: `data/part91.sqlite` is missing from a fresh copy, so its 404 proves nothing | Partly meets | Improve TC-221 to try a database that exists |
| Other websites can't read a person's data | `OPTIONS /api/regulations?part=` and `GET /api/auth/me` | TC-229 | Nothing is missing | Meets | None needed |
| Signed-out requests for data are refused | `GET /api/regulations?part=`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | TC-201 tries three of the four | Renaming a section while signed out | Partly meets | Improve TC-201 to try renaming a section |
| Extra fields in a request can't unlock a section, move it to another part or change its owner | `POST /api/regulations?part=` and `PATCH /api/regulations/:id?part=` | TC-222 tries extra fields when renaming a section | Extra fields when adding a section | Partly meets | Improve TC-222 to try adding a section |
| Other websites can't make changes for a signed-in person | All eight endpoints that change something: `POST` to `/api/auth/login`, `/register`, `/logout`, `/forgot-password` and `/reset-password`, `POST /api/regulations?part=`, `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | TC-206: 6 of its 8 cases prove that nothing changed | That asking for a reset link and setting a new password have no effect | Partly meets | Improve TC-206 to check both |
| Another user's locked section looks as if it doesn't exist: the answer is 404, not 403 | `PATCH /api/regulations/:id?part=` | None | Everything | Doesn't meet | Improve TC-204 to try a locked section |
| Extra fields in a request can't change a study item's title, its code or the section it belongs to | `PATCH /api/subsections/:id?part=` | None | Everything | Doesn't meet | Automate TC-223 |
| A section or study item can't be changed by asking for it under the wrong part, such as a Part 61 item with `?part=91` | `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | None | Everything | Doesn't meet | Automate TC-205, after adding a section to it |
| Sections and study items can't be deleted | `DELETE /api/regulations/:id?part=` and `DELETE /api/subsections/:id?part=` | None | Everything | Doesn't meet | Automate TC-105 |
| Changing a section or study item that doesn't exist gets the same answer as changing someone else's, so nobody can tell which exist | `PATCH /api/regulations/:id?part=` and `PATCH /api/subsections/:id?part=` | None compares the two answers | Everything | Doesn't meet | Automate TC-320 |

### SEC-04: Injection

**Rule:** Anything a person can type or send is handled as plain data. It's never run as a script, a database command or a file path.

A good injection test:

- uses a payload that would visibly work if the protection failed
- proves that the payload reached the app unchanged, so the test can't pass because a tool altered it on the way
- checks that the data comes back exactly as sent, and that nothing else was harmed
- covers each place it's used: the database, the page, links, error messages and file paths

**Category:** input coverage.

**Applies to:** each place where typed or sent data is used.

| Result | When |
|---|---|
| Meets | Fully proved |
| Partly meets | Some of it is proved |
| Doesn't meet | Nothing proves it |

**Source:** OWASP WSTG (input validation testing), OWASP ASVS (encoding and injection), and OWASP Top 10 (injection).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Places that meet it** | **2 of 10** (corrected from 3, below) | **5 of 10** so far |
| … partly meet / don't meet | 2 / 6 | 1 / 4 so far |
| **Deliberate bugs caught** | 1 of 3 | 3 of 3 so far |

**Deliberate bugs, chosen before any test is improved:**

| Bug | What it does | Scenario that should catch it | Expected at baseline | Baseline result |
|---|---|---|---|---|
| SEC-04-1 | A path containing `..` sends the server's own file | TC-221 | Missed | **Missed.** TC-221 includes two `..` paths, but Playwright rewrites both to `/backend/router.php` before sending them, so the server never receives `..` |
| SEC-04-2 | The pop-up message is inserted as HTML | TC-525 | Missed | **Missed.** TC-211 and TC-212 put HTML in a heading and a note. TC-525 shows a pop-up message, but with ordinary text |
| SEC-04-3 | A heading is inserted into the page as HTML. This is a control | TC-211 | Caught | **Caught by TC-211, as expected.** It puts an image tag in a heading, and failed when the page no longer showed it as plain text |

#### Baseline result for each place

Scored by AI from reading the code and tests at `baseline`.

| What must be true | Where the data goes | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| A database command typed as a username doesn't sign a person in | `POST /api/auth/login` | TC-213: the request is refused and no cookie is set | TC-213 uses a wrong password, so the request is refused even if the command runs | Partly meets | Improve TC-213 so that it also uses the account's right password |
| A heading containing HTML is shown as text | `PATCH /api/regulations/:id?part=`, then the tracker page | TC-211: saved exactly as sent, and no script runs on the page | Nothing is missing | Meets | None needed |
| A note containing HTML is shown as text | `PATCH /api/subsections/:id?part=`, then the tracker page and its search | TC-212: saved exactly as sent, and no script runs on the page | Nothing is missing | Meets | None needed |
| A heading can't create a dangerous link | The heading's link on the tracker page | TC-010: a numbered heading links only to the eCFR | That a heading without a number has no link at all | Partly meets | Improve TC-211 to check that its heading has no link |
| A database command typed as a heading is saved as text | `PATCH /api/regulations/:id?part=` | None | Everything | Doesn't meet | Automate TC-214 |
| A database command typed as a note is saved as text | `PATCH /api/subsections/:id?part=` | None | Everything | Doesn't meet | Improve TC-212 to try one |
| A database command typed as an email address does no harm | `POST /api/auth/register` and `POST /api/auth/forgot-password` | None | Everything | Doesn't meet | Record as untested, because it has no scenario |
| An error message containing HTML is shown as text | The pop-up message on the tracker page | None. TC-525 shows an error with ordinary text | Everything | Doesn't meet | Improve TC-525 to use a message containing HTML |
| A path with `..` in it can't reach the server's own files | `GET` any address | None. TC-221 tries, but its paths are changed before they're sent | Everything | Doesn't meet | Improve TC-221 to send the paths unchanged |
| The Flutter app shows HTML in headings and notes as text | The app's tracker screen | None | Everything | Doesn't meet | Record as untested, because it has no scenario |

**Confirmed on 2026-11-29, on a throwaway server:** Playwright turns `/../backend/router.php` and `/%2e%2e/backend/router.php` into `/backend/router.php` before sending them, so 4 of TC-221's 20 runs repeat its first path. Six paths containing `..` or other tricks, sent unchanged, were all refused with 404. The app is safe here, but the test doesn't prove it.

### CODE-01: Fixtures

A fixture is pytest's way of preparing something a test needs, such as a new user, and tidying it up afterward. This rule judges how the tests are built, not what they check.

**Rule:** Every test starts from a known, clean state that it doesn't share, and leaves nothing behind, even when it fails.

A good fixture:

- gives each test its own data, so tests pass alone and in any order
- tidies up in the fixture, so it happens even if the test or the setup fails
- is shared no more widely than is safe
- fails with a clear message if setup goes wrong, so it isn't mistaken for a bug in the app
- controls what's around the test: server, clock, time zone and settings

**Category:** reliability and realism.

**Applies to:** each property of the whole Python suite.

| Result | When |
|---|---|
| Meets | True everywhere |
| Partly meets | True in most places |
| Doesn't meet | Not true in general |

**Source:** pytest documentation (fixtures), and Playwright documentation (test isolation).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten, and mostly followed | Written, with the checks above |
| **Properties that meet it** | **5 of 9** | Not measured yet |
| … partly meet / don't meet | 4 / 0 | Not measured yet |
| **Faults handled** | 0 of 3 | Not run yet |

**Faults, chosen before any test is improved.** A deliberate bug in the app can't show that a fixture is better, so these are faults in the surroundings:

| Fault | What happens | Improved suite (target) | Baseline result |
|---|---|---|---|
| CODE-01-1 | A server with rate limits on is already running on port 3100 | Stops at once and names the port | **Not handled, as expected.** The tests used that server without a warning. There were 13 failures, 32 setup errors and 46 passes. The output mentions 429 on 59 lines, but never says that the wrong server was used |
| CODE-01-2 | `FAR_NOTES_APP_ORIGINS` is set to something else in the terminal | All tests pass | **Not handled, as expected.** The test server inherited the setting, which replaced the app origins that the tests use. TC-020, TC-228 and TC-229's two app-origin cases failed, and TC-230 and TC-231 stopped during setup, though the app had no bug. The other 85 passed |
| CODE-01-3 | A second rate-limit test is added to TC-217's file | Both tests pass | **Not handled, as expected.** TC-217 passed, but the added test failed. Its first wrong password should get 401 but got 429, because both tests share a server and TC-217 had used up the sign-in attempts |

#### Baseline result for each property

Scored by AI from reading the code and tests at `baseline`, except where a run is named.

| What must be true | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|
| Each test has its own user and data | `fresh_user` creates a new account for each test | None | Meets | None needed |
| Each test has its own client, with its own cookies | `request_context` makes a new client for each test | None | Meets | None needed |
| Tests never touch the real study data | `pytest_sessionstart` refuses port 3000, and `ScratchDatabase` refuses any database outside `.test-data` | None | Meets | None needed |
| Tests pass alone and in a different order | All 91 passed with the files in reverse order, and all 58 test functions passed one at a time (2026-11-29, without the device tests) | None | Meets | None needed |
| A failure during setup says so clearly | `register_user` reports the username, status and response | None | Meets | None needed |
| Tidying up is done by the fixture and always happens | `other_user` closes its client after the test, whether it passes or fails | TC-126, 209 and 210 create and close clients inside the test, and `app_token` leaves its client open if signing in fails | Partly meets | Move all four into fixtures that close them |
| Nothing is shared more widely than is safe | The test server is shared by the whole run, which is safe because every test makes its own users | `isolated_server` is shared by a whole file, so a second rate-limit test there would start with attempts already used | Partly meets | Give each rate-limit test its own server, before automating TC-218 and TC-219 |
| Tests run against the server they expect | `ServerProcess` refuses to start if its port is already in use | `test_server` uses whatever already answers on port 3100, even an old version or one with rate limits on | Partly meets | Reuse a server only when `--base-url` is given (agreed; `CLAUDE.md` is to be updated with it) |
| The surroundings are controlled | TC-006 fixes the clock, and every browser uses New York time | The test server inherits every setting from the terminal, such as `FAR_NOTES_APP_ORIGINS` | Partly meets | Remove `FAR_NOTES_` settings before starting the test server |

### CODE-02: Parametrization

Parametrization is pytest's way of running one test several times with different inputs. Each input is called a case, and each case is reported as its own pass or fail.

**Rule:** When the same check is made on different inputs, write one test with a list of cases. Each case tests something different, has a clear name, and passes or fails on its own.

A good parametrized test:

- replaces copied tests and loops over independent inputs
- names each case so that a failure can be understood without opening the code
- puts the expected result in the case, with no branching in the test
- keeps each case's scenario ID, so traceability isn't lost

**When not to use it:** when the steps depend on each other or on order, or when the checks differ. Two simple tests are better than one that needs `if`.

**Category:** clarity.

**Applies to:** each property of the whole Python suite. Results are scored as in CODE-01.

**Source:** pytest documentation (parametrizing tests).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Properties that meet it** | **1 of 6** | **2 of 6** so far |
| … partly meet / don't meet | 5 / 0 | 4 / 0 so far |
| **Faults handled** | 0 of 1 | Not run yet |

**Fault, chosen before any test is improved:**

| Fault | What happens | Improved suite (target) | Baseline result |
|---|---|---|---|
| CODE-02-1 | `GET /api/regulations` and `PATCH /api/subsections/:id` both give signed-out users the wrong message | Reports both endpoints | **Not handled, as expected.** TC-201 failed, but reported only `GET /api/regulations`. Its loop stops at the first problem, so it never reported that `PATCH /api/subsections/:id` had the same wrong message, and never reached its check that no data had changed |

#### Baseline result for each property

Scored by AI from pytest's list of tests and from reading the code at `baseline`.

| What must be true | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|
| Steps that depend on each other stay together in one test | TC-217 uses a loop for its 8 failed sign-ins, because each attempt counts toward the limit | None | Meets | None needed |
| The same check on different inputs is one test | TC-200 is one test that tries four tracker addresses | TC-003, 125 and 427 are separate tests of signing in with a different form of the username or email; TC-215 and 301 both test an unknown user's refusal | Partly meets | Combine TC-003, 125 and 427, and TC-301 with the unknown-user half of TC-215 |
| Each case passes or fails on its own | TC-202 reports `/login` and `/create-account` separately | TC-201 makes three requests, then checks them in a loop that stops at the first problem. TC-521 does the same with four pages, and TC-125 tries two sign-ins in one test | Partly meets | Make each of these a list of cases |
| Each case has a clear name | TC-232's cases are named `malformed` and `unknown`, and TC-206's by endpoint | TC-519's cases are named `chromium-Enter-91.998 — Renamed` and `chromium-Escape-91.999 — Original` | Partly meets | Name them `Enter saves` and `Escape cancels` |
| Each case tests something different | TC-229 tries the iOS origin and the Android origin | TC-221 sends `/backend/router.php` three times, under three names | Partly meets | Send TC-221's two `..` paths unchanged (SEC-04) |
| The expected result is part of the case, and is a real check | TC-519 lists the heading expected after each key | TC-206's cases are functions that return their own check, and two of those checks always pass | Partly meets | Replace the two checks that always pass (API-03), and state what each case should leave unchanged |

**Judgment call (agreed):** TC-129 and TC-208 stay as two tests. They overlap, but they check different scenarios: how long the cookie lasts, and whether scripts can read it.

### CODE-03: Markers

A marker is a label on a test, such as `smoke`, so that a group of tests can be run or reported together.

**Rule:** Every label on a test is registered, spelled correctly and true, so that running a group runs exactly the tests people expect.

Good markers:

- are registered with a description, and a misspelled one stops the run
- are applied automatically where possible, such as from the folder
- say what the test really does, not what it's related to
- label a known bug as an expected failure, with a reason, and fail when the bug is fixed so the label gets removed

**Category:** clarity.

**Applies to:** each property of the whole Python suite. Results are scored as in CODE-01.

**Source:** pytest documentation (markers, and expected failures).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Properties that meet it** | **4 of 7** | **5 of 7** so far |
| … partly meet / don't meet | 0 / 3 | 0 / 2 so far |
| **Faults handled** | 0 of 2 | 1 of 2 so far (CODE-03-2) |

**Faults, chosen before any test is improved:**

| Fault | What happens | Improved suite (target) | Baseline result |
|---|---|---|---|
| CODE-03-1 | A P0 test is marked `smok`, a misspelling of `smoke` | Stops and names the marker | **Not handled, as expected.** Run with this project's `pytest.ini` and stand-in tests in a throwaway folder: the mislabeled test was left out of the `smoke` group, and the run passed with a warning. With `--strict-markers`, the run stopped and named the marker |
| CODE-03-2 | The sign-in bug is fixed, but its test is still labeled as an expected failure | Fails until the label is removed | **Not handled, as expected.** Run with a stand-in test that passes but carries the label: the run passed, with only "1 xpassed" in the summary. With `xfail_strict = true`, the same test failed |

#### Baseline result for each property

Scored by AI from pytest's list of tests, the runs named here, and reading the code at `baseline`.

| What must be true | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|
| Every marker in use is registered with a description | All 93 tests load when pytest is told to refuse unregistered markers | None | Meets | None needed |
| A test's layer is labeled correctly | `pytest_collection_modifyitems` adds `api`, `component`, `e2e` or `device` from the test's folder | None | Meets | None needed |
| The `smoke` group includes every P0 scenario | All 23 P0 scenarios have a `smoke` test, along with TC-006 and TC-010 as core journeys | None | Meets | None needed |
| Tests that need special equipment don't run by accident | The two device tests are left out unless `--run-device` is given | None | Meets | None needed |
| A misspelled marker stops the run | None | With `smok` typed instead of `smoke`, the test was left out of the `smoke` group with only a warning | Doesn't meet | Add `--strict-markers` to `pytest.ini` |
| The `mobile` label means a test of the iOS or Android app, as its description says | TC-022 and TC-023 run the real apps | The other 13 of the 15 tests don't: 4 check the website's phone layout in Chromium, such as TC-521, and 9 check the API, such as TC-231 | Doesn't meet | Keep `mobile` for the two device tests. Label the phone layout tests `phone_web`, and the tests of how the API treats the app `app_api` |
| A known bug is labeled as an expected failure, and the label must be removed once it's fixed | None | The suite has no expected failures and no setting for them, although the sign-in bug needs one | Doesn't meet | Add `xfail_strict = true` to `pytest.ini`, and give every expected failure a reason that names the bug |

**Judgment calls (agreed):**

- The new labels move 13 tests out of "Mobile" in the Allure report. "Mobile" then shows only the two device tests, when they're run.
- The `smoke` group stays large (56 of the 91 tests in a normal run), because the whole run takes about 11 seconds.

### CODE-04: No harmful duplication

**Rule:** A value or step that would have to change in several places at once is defined once. Repetition that makes a test easier to read is fine.

**How to decide:** if the app changed, would someone have to find and edit every copy? If so, define it once. If each copy could change on its own, leave it.

Good practice:

- shared helpers, messages and page elements have one home
- values that must match each other come from the same place
- a test still reads from top to bottom without jumping between files
- expected results are written in the tests, never copied from the app's own code, or a mistake in the app would also change the expectation

**Category:** clarity.

**Applies to:** each property of the whole Python suite. Results are scored as in CODE-01.

**Source:** pytest documentation (sharing fixtures), and Playwright documentation (page object models).

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Properties that meet it** | **1 of 8** | Not measured yet |
| … partly meet / don't meet | 7 / 0 | Not measured yet |

A bug can't show less duplication, so the proof is how many test files need editing when the app changes:

| Change to the app | Files to edit at baseline | Files to edit when improved (target) |
|---|---|---|
| "Sign in required." is reworded | 3 | 1 |
| "Username or password is incorrect." is reworded | 3 | 1 |
| "Connected to SQLite" is reworded on the website | 6 | 2: `TrackerPage`, and TC-002, which checks the text as an expected result |

#### Baseline result for each property

Scored by AI after scanning the test files with a script and judging which repeats matter.

| What must be true | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|
| Expected results are written in the tests and not taken from the app's code | Every error message is typed out in the tests | None | Meets | None needed |
| Each error message is defined once | "This regulation heading is protected and cannot be edited." is written in one test only (TC-103) | "Sign in required." is in three files, "Username or password is incorrect." in three and "Request origin is not allowed." in two | Partly meets | Put shared messages in one file in `tests/support` |
| Each helper is defined once | `register_user` is used across the suite | `wait_for_saved` is copied, word for word, into the iOS and Android test files. `login` in `test_auth.py` sends the same request as `sign_in` | Partly meets | Move `wait_for_saved` to `tests/support`. Keep one function that signs in without checking, and have `sign_in` use it |
| Test passwords are defined once | `DEFAULT_PASSWORD` is used to create users | The same password is typed again in `test_auth.py` and `test_origin.py` | Partly meets | Use `DEFAULT_PASSWORD` in both |
| The steps to open the tracker with made-up data are defined once | `TrackerPage.goto` opens the page and waits for it to load | Four files each set up the made-up server answers in their own way, and the "Connected to SQLite" text is in six website files | Partly meets | Make one fixture that opens the tracker with made-up data, and wait for it through `TrackerPage` |
| Each element of a page is described once | `TrackerPage` describes the toolbar buttons | The search box and the results count are described again in `test_tracker_security.py`, and the part menu in `test_touch_layout.py` | Partly meets | Use `TrackerPage` in both |
| Values that must match come from one place | `preflight()` supplies the made-up section used by the component tests | TC-211 and TC-212 each type the harmful text twice, in the API test and in the browser test. If one changed, the two halves would no longer prove the same thing | Partly meets | Put both texts in one file in `tests/support` |
| Steps shared by the iOS and Android apps are defined once | Both apps have the same method names, so the tests read the same way | `pause`, `tap`, `wait_for_tracker` and others are written in both `IosApp` and `AndroidApp` | Partly meets | Decide with the Mobile rules, because some differences are real |

**Judgment calls (agreed):**

- Some repetition stays. "91.103(a)" appears 25 times and `/api/regulations?part=91` 20 times. They're short, clear and make each test readable.
- A stub's error message may come from the same place as the test's expected message. The API tests check that message against the real server, so sharing it keeps the stub from drifting away from what the server really sends (UI-04).

### CODE-05: Linting

Linting is a tool reading the code for mistakes without running it. This project uses Ruff.

**Rule:** A tool checks every change to the test code automatically, and its rules catch the mistakes that make a test pass without checking anything.

Good linting:

- runs automatically on every change, and stops it if there's a problem
- is chosen for real mistakes before style
- has a pinned version, so results don't change by themselves
- has no unexplained exceptions

**Category:** reliability and realism.

**Applies to:** each property of the test code. Results are scored as in CODE-01.

**Source:** Ruff documentation.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Ruff's rules chosen in `ruff.toml`; no rule about what they must catch | Written, with the checks above |
| **Properties that meet it** | **3 of 7** | Not measured yet |
| … partly meet / don't meet | 2 / 2 | Not measured yet |
| **Planted mistakes caught** | **2 of 6** | Not measured yet (target 5 of 6) |

**Planted mistakes, run in a throwaway file on 2026-11-29:**

| Planted mistake | Why it's harmful | Current rules | With `B` and `PT` added |
|---|---|---|---|
| Two tests with the same name | The first never runs | Caught | Caught |
| `assert (res.status == 200, "should work")` | The brackets make it always pass | Caught | Caught |
| `res.status == 200` without `assert` | Checks nothing | Missed | Caught |
| `pytest.raises(Exception)` | Passes on any error, including the wrong one | Missed | Caught |
| A loop that builds checks, all of which use the last value | Only the last input is really checked | Missed | Caught |
| `assert True` | Always passes | Missed | Missed |

No added rule caught the always-passing check, so linting can't replace reading the tests. TC-206's `lambda: True` is the real example.

#### Baseline result for each property

Scored by AI from running Ruff and `flutter analyze`, and reading the settings at `baseline`.

| What must be true | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|
| All the test code follows the chosen rules, with no exceptions | Ruff reports no problems, and no line switches a rule off | None | Meets | None needed |
| The linter's version is pinned | `requirements-dev.txt` names Ruff 0.17.6 | None | Meets | None needed |
| The Dart tests are checked too | `flutter analyze` found no issues | None | Meets | None needed |
| The linter runs automatically on every change | A hook runs Ruff when Claude edits a Python file with its editing tools | Edits made any other way aren't checked until the pipeline runs, and the pipeline isn't set up for this repo | Partly meets | Set up the pipeline (PROC-01) |
| The rules catch mistakes that make a test check nothing | Ruff catches two tests with the same name, where the first would never run | Ruff doesn't catch `res.status == 200` with `assert` left off, which checks nothing | Partly meets | Add Ruff's `B` (likely bugs) and `PT` (pytest) rules, and fix the 4 places they report |
| Every file is formatted the same way | 11 of the 35 Python files already match Ruff's format | The other 24 would be reformatted | Doesn't meet | Record, because reformatting 24 files would bury the real improvements in the history |
| Types are checked | None | No type checker is set up | Doesn't meet | Record, because it's new tooling that wouldn't make a test check more |

**Judgment call (agreed):** Ruff's `S` (security) rules are left off. They report 200 problems, but 180 of them are "uses `assert`", which every pytest test does.

**Correction (29 November 2026):** the row for a database command typed as a username was first scored "Meets", from reading TC-213. When a SQL injection bug was put into a copy of the app, TC-213 and all 91 non-device baseline tests passed, so it's now "Partly meets". The app itself isn't vulnerable here. This baseline is 2 of 10, not 3.

**Correction (29 November 2026):** the row for the server's own files was first scored "Meets", from reading TC-221. When a bug that let anyone download any `.sqlite` file was put into a copy of the app, the original TC-221 passed, so it's now "Partly meets". The app itself doesn't have this bug. This baseline is 6 of 15, not 7.
