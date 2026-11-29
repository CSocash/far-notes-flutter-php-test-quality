# Test Quality Standard

The rules used to judge and improve the tests in this repository. Rules are added one at a time, once agreed.

- **Goal:** make the existing tests check more, and prove it.
- **Before:** `docs/evidence/baseline-assessment.md`, taken at the Git tag `baseline`.
- **Rule IDs** start with the area they come from, such as `API-01`. Each rule belongs to one of nine areas, except `GEN-01`, which applies to all of them. A test can be judged by several rules.
- **Results:** each test **meets**, **partly meets** or **doesn't meet** a rule. Some rules, such as `TD-01`, judge inputs or limits instead of tests, so their counts can't be added together.
- **Every rule has a baseline table** showing what was judged, what is tested, what is missing, and the result. Tables are filled from the code at the `baseline` tag and the results aren't changed afterward, except to correct a scoring mistake, which is noted under the table.
- **The Plan column** says what happens to each gap: **Improve** an existing test, **Automate** an existing scenario, write a **New** scenario and test (only when agreed), or **Record** it as left untested. Plans may change.

## All rules

Only the rules in **bold** (TD-01 to TD-06, API-01 to API-04, SEC-01 and SEC-02) are written in full so far. The rest are outlines, and their details get agreed before they're used for scoring.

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
| SEC-03 | Access control | Users can't read or change anyone else's data or protected items | Outcome |
| SEC-04 | Injection | Harmful input is handled as plain data and never run | Input coverage |

### Test code (pytest and Python) (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| CODE-01 | Fixtures | Each test gets its own clean setup and cleans up after itself | Reliability and realism |
| CODE-02 | Parametrization | The same check on many inputs is one test with a list of inputs | Clarity |
| CODE-03 | Markers | Labels such as `smoke` and `mobile` are registered and accurate | Clarity |
| CODE-04 | No duplication | Values and helpers are defined once | Clarity |
| CODE-05 | Linting | A tool catches code mistakes automatically | Reliability and realism |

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
| **Inputs that meet it** | **2 of 13** | Not measured yet |
| … partly meet / don't meet | 2 / 9 | Not measured yet |
| **Groups tested** | 22 of 49 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result for each input

Scored by AI from reading the code at `baseline`. The groups are AI's judgment, based on the server's validation code. All are API inputs except the last, and UI tests aren't counted for those: TC-006, for example, saves a valid date through the browser.

| Input | Tested | Missing | Groups | Result | Plan |
|---|---|---|---|---|---|
| Sign-in identifier | Username, email, other case, padded, unknown | – | 5 of 5 | Meets | – |
| Sign-in password | Right, wrong | Empty or not text | 2 of 3 | Partly meets | Improve TC-301 |
| Bearer token | Valid, malformed, unknown | – | 3 of 3 | Meets | – |
| Section heading | Text, HTML | Not text | 2 of 3 | Doesn't meet | Automate TC-319 |
| Notes | Text, HTML | Not text | 2 of 3 | Doesn't meet | Automate TC-315 |
| `part` | 61, 91 | Missing, unsupported | 2 of 4 | Doesn't meet | Automate TC-312 (unsupported). Record: missing |
| Registration username | Valid | Bad characters, duplicate | 1 of 3 | Doesn't meet | Automate TC-305 and 124 |
| Registration email | Valid | Bad format, duplicate | 1 of 3 | Doesn't meet | Automate TC-306 and 304 |
| `covered` | True | False, not true/false | 1 of 3 | Doesn't meet | Automate TC-313 (not true/false) and TC-009 (false) |
| Password reset token | Valid | Malformed, unknown, expired, already used | 1 of 5 | Doesn't meet | Automate TC-310 (malformed, unknown), 235 (expired), 128 (used) |
| Request body | JSON object | Malformed, not an object | 1 of 3 | Doesn't meet | Automate TC-317. Check TC-318 first (see API-04) |
| `date` | – | All (see below) | 0 of 8 | Doesn't meet | See the next table |
| Moment an item is marked covered (time zone) | DST, by TC-006 | Standard time, zone without DST | 1 of 3 | Partly meets | Improve TC-006; automate TC-431 |

**Corrected 2026-11-29:** the sign-in password was first scored as complete (2 of 2, with 3 inputs meeting the rule). The group "empty or not text" had been left out, and it hides a real bug (see API-04).

##### Groups for `date`

Results are from running `is_iso_date` (`backend/validation.php`) on 21 values on 2026-11-29.

| Group | Type | Example | Result | Scenario | Planned layer |
|---|---|---|---|---|---|
| Today | Valid | – | Accepted | TC-101 | UI, through TC-006 (already there) |
| Past | Valid | 1900-01-01 | Accepted | TC-432 | API |
| Future | Valid | 9999-12-31 | Accepted | TC-414 (current behavior; open question) | Unit gap |
| Empty (clears the date) | Valid | "" | Accepted | TC-416 | Unit gap |
| Not on the calendar | Invalid | 2026-04-31, 2026-13-01 | Refused | TC-314, 432 | API, one value |
| Wrong format | Invalid | 06/01/2026, 2026-6-1 | Refused | TC-314 | Unit gap |
| Not only a date | Invalid | 2026-06-01T00:00, extra spaces, line break | Refused | None found | Unit gap |
| Not text | Invalid | null, a number, true | Refused | TC-314 (null only) | API, one value |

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

The app's own function gave the right date each time. 1 June at 00:30 and 15 January at 23:30 together catch all three.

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
| **Limits that meet it** | **1 of 16** | Not measured yet |
| … partly meet / don't meet | 0 / 15 | Not measured yet |
| **Sides tested** | 2 of 32 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result for each limit

Scored by AI from reading the code at `baseline`.

| Limit | Boundary pair | Tested | Missing | Scenario | Result | Plan |
|---|---|---|---|---|---|---|
| Sign-in attempts | 8 / 9 | Both | – | TC-217 | Meets | – |
| Password minimum | 15 / 14 characters | Neither | Both | TC-400, 307 | Doesn't meet | Automate TC-400 and 307 |
| Password maximum | 1024 / 1025 bytes | Neither | Both | TC-402 | Doesn't meet | Automate TC-402 |
| Username minimum | 1 / 0 characters | Neither | Both | TC-403 (1 only) | Doesn't meet | Automate TC-403 |
| Username maximum | 64 / 65 characters | Neither | Both | TC-403 | Doesn't meet | Automate TC-403 |
| Email maximum | 254 / 255 characters | Neither | Both | TC-405 | Doesn't meet | Automate TC-405 |
| Request body | 16,384 / 16,385 bytes | Neither | Both | TC-407 | Doesn't meet | Automate TC-407 |
| Registration attempts | 5 / 6 | Neither | Both | TC-218 | Doesn't meet | Automate TC-218 |
| Forgot-password attempts | 8 / 9 | Neither | Both | TC-219 | Doesn't meet | Automate TC-219 |
| Rate-limit window | 15 minutes | Neither | Both | None found | Doesn't meet | Record: no scenario |
| Session life | 7 days | Neither (TC-129 checks only what the cookie says) | Both | TC-225 (expired side) | Doesn't meet | Automate TC-225 (expired side). Record: still-valid side |
| Reset-link life | 30 minutes | Neither | Both | TC-235 | Doesn't meet | Automate TC-235 |
| Last day of February | 29 Feb in a leap year / other year | Neither | Both | TC-413 | Doesn't meet | Record: unit gap |
| Local midnight | 23:59 / 00:00 | Neither | Both | TC-431 | Doesn't meet | Automate TC-431 |
| DST starts (8 Mar 2026) | Before (00:30) / after (23:30) | Neither | Both | TC-431 | Doesn't meet | Automate TC-431 |
| DST ends (1 Nov 2026) | Before (00:30) / after (23:30) | Neither | Both | TC-431 | Doesn't meet | Automate TC-431 |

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
| **Decisions that meet it** | **3 of 7** | Not measured yet |
| … partly meet / don't meet | 3 / 1 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

Decisions are the headline. A row count (41 of 55) would be inflated by the 20 rows of TC-221.

#### Baseline result for each decision

Scored by AI from reading the code and tests at `baseline`. The same site + cookie row assumes that the browser sends an `Origin` header on E2E writes.

| Decision | Conditions | Tested | Missing | Rows | Result | Plan |
|---|---|---|---|---|---|---|
| Serving forbidden files | 10 paths × signed in or out | All (TC-221) | – | 20 of 20 | Meets | – |
| Page redirects | Tracker or sign-in page × signed in or out | All (TC-200, 202, 002, E2E) | – | 4 of 4 | Meets | – |
| Sign-in | Known or unknown user × right or wrong password (unknown user: the password makes no difference) | All (TC-003, 215, 301) | – | 3 of 3 | Meets | – |
| Origin check on a write or read | Origin (none, same site, app, other) × credentials (none, cookie, bearer) | 7, one by E2E only | No origin with a bearer token; same site with no credentials, or with a bearer token; app origin with no credentials; other site with no credentials | 7 of 12 | Partly meets | Automate TC-207 (no origin), adding a bearer row. Record the rest |
| Changing a section heading | Owner × locked × right part | The user's own unlocked section, their own locked section, another user's unlocked section | Another user's locked section; the user's own section requested with the wrong part, locked and unlocked (TC-205) | 3 of 6 | Partly meets | Automate TC-205 (wrong part). Other's locked section: record, unless a scenario is agreed |
| Changing a study item | Owner × section locked × right part | The user's own item in a locked section, and another user's item | The user's own item in an unlocked section; an item requested with the wrong part (TC-205) | 2 of 4 | Partly meets | Automate TC-205 (wrong part). Record: unlocked section |
| Showing items on the website | Filter (3) × search (none, some match) | Filter "all", with and without a search | Covered and uncovered, each with and without a search | 2 of 6 | Doesn't meet | Record: breadth |

- **Other user's locked section:** "not yours" (404) must win over "locked" (403), because a 403 would reveal that the section exists. The code checks ownership first, but no test would notice if the order changed.
- **No origin + bearer token** is what the Flutter app sends. Only the device tests cover it.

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
| **Things with states that meet it** | **1 of 7** | Not measured yet |
| … partly meet / don't meet | 4 / 2 | Not measured yet |
| **Moves tested** | 21 of 38 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result for each thing with states

Scored by AI from reading the code and tests at `baseline`. The states and moves are AI's judgment.

| What changes state | Tested | Missing | Moves | Result | Plan |
|---|---|---|---|---|---|
| Section open or closed | Starts closed, opens and closes, all at once, by search, when new (TC-526 to 529, 531) | – | 5 of 5 | Meets | – |
| Section heading | Added, renamed, cancelled, locked edit refused (TC-010, 519, 103) | Saved on blur (TC-110) | 4 of 5 | Partly meets | Automate TC-110 |
| Sign-in attempts | Allowed → blocked; right password while blocked (TC-217) | Blocked → allowed after 15 minutes | 2 of 3 | Partly meets | Record: no scenario |
| Study item | Marked covered; still covered after reload (TC-006) | Unmarked (TC-009); rapid changes (TC-420) | 2 of 4 | Partly meets | Automate TC-009. Record: TC-420 |
| Saving a change | Saved; failed with a message (TC-006, 525) | Session ends mid-use (TC-326); save after a failure | 2 of 4 | Partly meets | Automate TC-326. Record: save after a failure |
| Signed in or out | See below | See below | 5 of 12 | Doesn't meet | See the next table |
| Reset link | Used (TC-126, though it doesn't show that the password changed) | Requested (TC-014); used twice (TC-128); replaced (TC-127); expired | 1 of 5 | Doesn't meet | Automate TC-127, 128, 235; improve TC-126. Record: TC-014 |

##### Signed in or out

| Move | Expected | Tested | By | Plan |
|---|---|---|---|---|
| Out → in: right username or email and password | Signed in | Yes | TC-002 (TC-003, 125 and 427 check only the response) | Improve TC-003, 125, 427 |
| Stays out: wrong password or unknown user | Still signed out | No | TC-213, 215, 301 check the refusal; none checks that the user is still out | Improve TC-213, 215, 301 |
| Stays out: creating an account | Not signed in | No | TC-123, not automated | Automate TC-123 |
| Stays out: forged or malformed session | Still signed out | Yes | TC-210, 232 | – |
| In → out: log out | Signed out, old session dead | Yes | TC-015, 209, 231 | – |
| In → out: password reset | Signed out everywhere | Yes | TC-126 | Improve TC-126 |
| In → out: session expires after 7 days | Signed out | No | TC-225, not automated | Automate TC-225 |
| Stays in: reload the page | Still signed in | Yes | TC-006 | – |
| Stays in: log out in another browser | Still signed in here | No | TC-423, not automated | Automate TC-423 |
| Back in: sign in again after logging out | Signed in, same progress | No | No scenario (recorded only) | Record |
| Back in: a different user on the same browser | Sees only their own list | No | TC-234, not automated | Automate TC-234 |
| Out again: log out when already signed out | Still signed out, no error | No | No scenario (recorded only) | Record |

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
| **P0 scenarios with a test** | 23 of 23 | Not measured yet |
| **P0 API tests that meet API-01** | **16 of 21** | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result

"Passes" and "falls short" each show one real case. The result covers the whole row.

| What was judged | Example that passes | Example that falls short | Tested | Result | Plan |
|---|---|---|---|---|---|
| P0 scenarios with a test | TC-203 (another user's item can't be changed) has a test | None | 23 of 23 | Meets | Automate TC-127, 128, 234, 235 |
| P0 scenarios with a test in `smoke` | TC-203's test is marked `smoke` | None | 23 of 23 | Meets | Mark those four `smoke` |
| P0 API tests that meet API-01 | TC-203 checks the 404 and the exact message | TC-222 checks only the status codes of its responses | 16 of 21 | Partly meets | Improve TC-208, 212, 222, 229 |
| Priorities that match the definitions | TC-203 protects private data and is P0 | TC-128 stops a used reset link getting someone into an account, but was P1 | Not fully checked | Partly meets | Done for TC-127 and 128; the rest is an open question |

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
| **Automated scenarios with every expected result checked** | **53 of 57** | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result

| What was judged | Example that passes | Example that falls short | Tested | Result | Plan |
|---|---|---|---|---|---|
| Test functions that name a real scenario | `test_tc_203_…` names TC-203, which exists | None | 60 of 60 | Meets | – |
| Automated scenarios with every expected result checked | TC-203 expects a 404 message and an unchanged item; its test checks both | TC-530 expects "1/2" to become "2/2"; its test checks only "2/2" | 53 of 57 | Partly meets | Improve TC-206, 215, 530; TC-003 through API-03 |
| Scenarios whose expected results describe the outcome | TC-203 says "U1's item is unchanged" | TC-406 says only "Step 2 returns 401. Step 3 returns 200." | Not fully checked | Partly meets | Update each scenario before improving its test |

| Scenario | Expected, but not checked |
|---|---|
| TC-003 | The redirect to `/` (tested through the API instead) |
| TC-206 | "No effect" for forgot-password and reset-password |
| TC-215 | Similar response times (only a warning) |
| TC-530 | That the count starts at 1/2 |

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
| **Test functions that meet it** | **20 of 35** | Not measured yet |
| … partly meet / don't meet | 13 / 2 | Not measured yet |
| **Tests as pytest counts them** | 50 of 67 (15 partly, 2 don't) | Not measured yet |
| **Example** | TC-406 checks only 401 and 200 | Not improved yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

Use the **function** count as the headline. TC-221 (20 cases) and TC-206 (8 cases) supply 28 of the 50 cases that meet the rule.

#### Baseline result for each API test function

Scored by AI from reading the code at `baseline`.

| Test | Tested | Missing | Result | Plan |
|---|---|---|---|---|
| TC-103, 118, 126, 131, 200, 201, 202, 203, 204, 206, 209, 210, 211, 213, 217, 221, 227, 228, 230, 231 | Every required part | – | Meets (20) | – |
| TC-003, 125, 427 | Status, username | The session cookie | Partly (3) | Improve |
| TC-129, 208 | Status, cookie | The username in the body | Partly (2) | Improve last (little gain) |
| TC-215, 301 | Status, message | That no cookie is set | Partly (2) | Improve |
| TC-020 | Status, field names, token | The username's value | Partly | Improve |
| TC-212 | Status, and the note read back | The note in the save response | Partly | Improve |
| TC-229 (app origins) | Status, CORS headers | The empty body of the 204 | Partly | Improve |
| TC-229 (other origins) | The preflight response in full | The status and body of `/api/auth/me` | Partly | Improve |
| TC-232 | The 401 in full, the body of `/api/auth/me` | The status of `/api/auth/me` | Partly | Improve |
| TC-233 | Status, content type | The content of the file | Partly | Improve |
| TC-222 | Statuses (and the effect, read back) | Both bodies | Doesn't meet | Improve |
| TC-406 | Statuses | Error message, username, cookie and no cookie | Doesn't meet | Improve |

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
| **Kinds of response that meet it** | **6 of 13** | Not measured yet |
| … partly meet / don't meet | 4 / 3 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

**Deliberate bug, chosen before any test is improved:** add `user_id` to each section the server returns.

#### Baseline result for each kind of response

Scored by AI from reading the code and tests at `baseline`. "Passes" and "falls short" each show one real case.

| Response | Endpoint | Example that passes | Example that falls short | Result | Plan |
|---|---|---|---|---|---|
| Errors `{error}` | Any (example: `PATCH /api/subsections/:id`) | TC-203 compares the whole body | None | Meets | – |
| Register | `POST /api/auth/register` | TC-001 compares the whole body | None | Meets | – |
| Sign in, website | `POST /api/auth/login` | TC-227 compares the whole body | None | Meets | – |
| Log out | `POST /api/auth/logout` | TC-231 compares the whole body | None | Meets | – |
| Reset password | `POST /api/auth/reset-password` | TC-126 compares the whole body | None | Meets | – |
| `me`, signed out | `GET /api/auth/me` | TC-232 compares the whole body | None | Meets | – |
| Sign in, app | `POST /api/auth/login` with `X-Far-Notes-Client: app` | TC-020 checks the exact field names and the token's format | TC-020 doesn't check `username`'s value or type | Partly meets | Improve TC-020 |
| List of sections | `GET /api/regulations?part=` | TC-118 checks `covered is True` | No test checks all fields, or that there are no extras | Partly meets | Improve TC-118 |
| Change a section | `PATCH /api/regulations/:id?part=` | TC-211 checks the heading | `isLocked` and `subsections` unchecked | Partly meets | Improve TC-222 |
| Change a study item | `PATCH /api/subsections/:id?part=` | TC-230 checks `notes` | The other 5 fields unchecked | Partly meets | Improve TC-212 |
| `me`, signed in | `GET /api/auth/me` | None | No test reads it | Doesn't meet | Automate TC-224 |
| Forgot password | `POST /api/auth/forgot-password` | None | No test gets its 200 response | Doesn't meet | Automate TC-130 |
| Add a section | `POST /api/regulations?part=` | None | TC-010 checks only the 201 status | Doesn't meet | Improve `create_section`, the helper that gets it |
| JSON content type | Any | None | No API test checks it (TC-233 checks JavaScript) | Doesn't meet (not counted) | Improve, with the shared shape check |

The Flutter app reads these types strictly: `null` for `date` or `notes` would make it fail to load the list (`app/lib/core.dart:18`). Only the device tests read real server data through that code.

The same check can be run on the stubs in `tests/mocks/data.py` for UI-04. It's to be written once, in plain Python.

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
| **Writes that meet it** | **8 of 16** | Not measured yet |
| … partly meet / don't meet | 5 / 3 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

**Deliberate bugs, chosen before any test is improved:**

1. Resetting a password says it worked but doesn't save the new password (TC-126).
2. Asking for a reset link from another website is refused, but the user's existing link has already been replaced (TC-206).
3. Saving a note also erases the item's date (TC-230).

#### Baseline result for each write

Scored by AI from reading the code and tests at `baseline`.

| What the user tries to do | Outcome | Endpoint | A test that proves the effect | A test that doesn't | Result | Plan |
|---|---|---|---|---|---|---|
| Create an account | Allowed | `POST /api/auth/register` | TC-131: the new account has its own study lists | None | Meets | – |
| Create an account | Refused | same | TC-206: the account can't sign in, so it wasn't created | No test tries invalid or already-used details | Partly meets | Automate TC-305 and 306 |
| Sign in | Allowed | `POST /api/auth/login` | TC-020: the token it returns opens the study list | TC-003, 125, 406 and 427 never use the session they get | Partly meets | Improve all four |
| Sign in | Refused | same | TC-213: no cookie is set | TC-215 and 301 don't check for a cookie, and none of the three checks that the user is still signed out | Partly meets | Improve TC-213, 215 and 301 |
| Log out | Allowed | `POST /api/auth/logout` | TC-209: the old cookie no longer works | None | Meets | – |
| Log out | Refused | same | TC-206: the user is still signed in | None | Meets | – |
| Ask for a reset link | Allowed | `POST /api/auth/forgot-password` | None | No test does this successfully | Doesn't meet | Automate TC-127 |
| Ask for a reset link | Refused | same | None | TC-206 has a check that always passes (`lambda: True`) | Doesn't meet | Improve TC-206 |
| Set a new password from a link | Allowed | `POST /api/auth/reset-password` | TC-126: every old session is ended | TC-126 never tries the new or old password | Partly meets | Improve TC-126 |
| Set a new password from a link | Refused | same | None | TC-206 has a check that always passes, and its link is made up, so the password couldn't change anyway | Doesn't meet | Improve TC-206 |
| Add a section | Allowed | `POST /api/regulations?part=` | TC-010: the section is still there after a reload | None | Meets | – |
| Add a section | Refused | same | TC-201: the number of sections is the same | None | Meets | – |
| Rename a section | Allowed | `PATCH /api/regulations/:id?part=` | TC-222: the name changed, and it's still unlocked and in Part 91 | None | Meets | – |
| Rename a section | Refused | same | TC-204: the owner's heading is unchanged | None | Meets | – |
| Change a study item (covered, date or notes) | Allowed | `PATCH /api/subsections/:id?part=` | TC-118: exactly one item is now covered | TC-230 saves notes but doesn't check that covered and date stayed the same | Partly meets | Improve TC-230 |
| Change a study item | Refused | same | TC-203: the owner's item is unchanged | None | Meets | – |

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
| **Errors that meet it** | **7 of 28** | Not measured yet |
| … partly meet / don't meet | 1 / 20 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |
| **Real bugs found** | None | 1 so far (below), while writing this rule |

**Deliberate bug, chosen before any test is improved:** remove the date check, so an impossible date is saved (TC-432).

**Real bug found:** signing in with an empty, missing or non-text password answers 200 as HTML, with PHP warnings that show server file paths, instead of 401 as JSON. No cookie is set. Confirmed on a throwaway server on 2026-11-29, with a wrong password as the control. Not fixed: it gets a test that fails until it is.

#### Baseline result for each error

Scored by AI from reading the code and tests at `baseline`. The JSON content type and leaked detail aren't checked by any API test, so they're left out of these results and covered by API-02's content-type row.

| Error message | Status | Endpoint | API test | Result | Plan |
|---|---|---|---|---|---|
| Sign in required. | 401 | Any signed-in endpoint | TC-201 | Meets | – |
| Username or password is incorrect. | 401 | `POST /api/auth/login` | TC-301, but not with an empty password (known bug) | Partly meets | Improve TC-301 |
| Request origin is not allowed. | 403 | Any write | TC-206 | Meets | – |
| This regulation heading is protected and cannot be edited. | 403 | `PATCH /api/regulations/:id` | TC-103 | Meets | – |
| Regulation not found. | 404 | `PATCH /api/regulations/:id` | TC-204 | Meets | – |
| Subsection not found. | 404 | `PATCH /api/subsections/:id` | TC-203 | Meets | – |
| Not found. | 404 | Any page | TC-221 | Meets | – |
| Too many sign-in attempts. Please wait 15 minutes and try again. | 429 | `POST /api/auth/login` | TC-217 | Meets | – |
| API endpoint not found. | 404 | Unknown API path | None | Doesn't meet | Automate TC-321 |
| Method not allowed. | 405 | Any page | None | Doesn't meet | Automate TC-226 |
| That username or email is already in use. | 409 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-124 |
| Request body is too large. | 413 | Any with a body | None | Doesn't meet | Automate TC-407 |
| Too many account creation attempts. Please wait 15 minutes and try again. | 429 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-218 |
| Too many reset requests. Please wait 15 minutes and try again. | 429 | `POST /api/auth/forgot-password` | None | Doesn't meet | Automate TC-219 |
| Username must be 1-64 characters and use only letters, numbers, periods, underscores, or hyphens. | 400 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-305 |
| Enter a valid email address. | 400 | `POST /api/auth/register` | None | Doesn't meet | Automate TC-306 |
| Password must be at least 15 characters. | 400 | `POST /api/auth/register`, `/api/auth/reset-password` | None | Doesn't meet | Automate TC-307, 311 |
| Password must be 1024 bytes or fewer. | 400 | `POST /api/auth/register`, `/api/auth/reset-password` | None | Doesn't meet | Automate TC-402 |
| This reset link is invalid or has expired. Request a new one. | 400 | `POST /api/auth/reset-password` | None | Doesn't meet | Automate TC-310 |
| Part must be 61 or 91. | 400 | Any with `?part=` | None | Doesn't meet | Automate TC-312 |
| Regulation must be text. | 400 | `POST /api/regulations`, `PATCH /api/regulations/:id` | None | Doesn't meet | Automate TC-319 |
| Covered must be true or false. | 400 | `PATCH /api/subsections/:id` | None | Doesn't meet | Automate TC-313 |
| Date must be a valid YYYY-MM-DD date. | 400 | `PATCH /api/subsections/:id` | None | Doesn't meet | Automate TC-432 |
| Notes must be text. | 400 | `PATCH /api/subsections/:id` | None | Doesn't meet | Automate TC-315 |
| Provide at least one field to update. | 400 | `PATCH /api/subsections/:id` | None | Doesn't meet | Automate TC-316 |
| Request body must be valid JSON. | 400 | Any with a body | None | Doesn't meet | Automate TC-317 |
| Invalid request URL. | 400 | Any | None | Doesn't meet | Record |
| An unexpected server error occurred. | 500 | Any | None | Doesn't meet | Record: hard to cause safely |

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
| **Protections that meet it** | **2 of 12** | Not measured yet |
| … partly meet / don't meet | 4 / 6 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

**Deliberate bugs, chosen before any test is improved:**

1. A wrong password gets 401, but a working session cookie too (TC-215). Also used for API-01.
2. Asking for a reset link answers differently for an unknown email (TC-130).

API-03's first bug, the reset that doesn't change the password, covers the old-password row.

#### Baseline result for each protection

Scored by AI from reading the code and tests at `baseline`.

| What must be true | Endpoint | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| A wrong password doesn't sign you in | `POST /api/auth/login` | TC-215 checks the refusal | No check for a cookie, or that the user is still out | Partly meets | Improve TC-215 |
| An unknown user can't sign in | `POST /api/auth/login` | TC-213 also checks for no cookie | TC-301 doesn't; neither checks `me` | Partly meets | Improve TC-213 and 301 |
| An empty, missing or non-text password doesn't sign you in | `POST /api/auth/login` | None (TC-302 checks only that the website's form blocks it) | Everything; known bug: answers 200 | Doesn't meet | Improve TC-301 |
| An almost-right password is refused | `POST /api/auth/login` | TC-406: without its spaces, it's refused | Checks only the status; different case isn't tried | Partly meets | Improve TC-406 |
| The right password opens only that person's account | `POST /api/auth/login` | TC-002 shows their username; TC-131 shows separate lists | – | Meets | – |
| The old password stops working after a reset | `POST /api/auth/login`, after `POST /api/auth/reset-password` | None (TC-126 never tries a password) | Everything | Doesn't meet | Improve TC-126 |
| Creating an account doesn't sign you in | `POST /api/auth/register` | None | Everything | Doesn't meet | Automate TC-123 |
| Sign-in doesn't reveal which accounts exist | `POST /api/auth/login` | TC-215: the same message either way | Response time only warns, and never fails | Partly meets | Keep as a warning |
| Asking for a reset link doesn't reveal which accounts exist | `POST /api/auth/forgot-password` | None | Everything | Doesn't meet | Automate TC-130 |
| Password guessing is limited | `POST /api/auth/login` | TC-217: blocked on the 9th try, even with the right password | – | Meets | – |
| Creating accounts and asking for links are limited | `POST /api/auth/register`, `POST /api/auth/forgot-password` | None | Everything | Doesn't meet | Automate TC-218 and 219 |
| Passwords and hashes never appear in a response | `GET /api/auth/me` | None | Everything | Doesn't meet | Automate TC-224 |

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
| **Protections that meet it** | **5 of 12** | Not measured yet |
| … partly meet / don't meet | 1 / 6 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

**Deliberate bugs, chosen before any test is improved:**

1. An expired session still works, because the expiry check is removed (TC-225).
2. Resetting one password signs out every user, because the `WHERE` is removed (TC-126).

#### Baseline result for each protection

Scored by AI from reading the code and tests at `baseline`.

| What must be true | Endpoint | A test that proves it | What isn't proved | Result | Plan |
|---|---|---|---|---|---|
| Page scripts and other sites can't use the cookie | `POST /api/auth/login` | TC-129 checks the cookie's full settings | – | Meets | – |
| A website sign-in never shows the token | `POST /api/auth/login` | TC-227: it's only in the cookie | – | Meets | – |
| A made-up or malformed session is refused | Any signed-in endpoint | TC-210 (cookie), TC-232 (app token) | – | Meets | – |
| Requests from an app origin ignore the cookie | `GET /api/regulations`, `PATCH /api/subsections/:id` | TC-228 | – | Meets | – |
| Logging out ends the session on the server | `POST /api/auth/logout` | TC-209 (cookie), TC-231 (app token) | – | Meets | – |
| Resetting a password ends all of that user's sessions, and nobody else's | `POST /api/auth/reset-password` | TC-126: two website sessions are ended | An app session, and another user staying signed in | Partly meets | Improve TC-126 |
| Logging out removes the browser's cookie | `POST /api/auth/logout` | None (TC-209 and 015 check the server's side) | Everything | Doesn't meet | Improve TC-209 |
| Logging out leaves your other sessions alone | `POST /api/auth/logout` | None | Everything | Doesn't meet | Automate TC-423 |
| A session stops working after 7 days | Any signed-in endpoint | None (TC-129 checks only what the cookie says) | Everything | Doesn't meet | Automate TC-225 |
| Every sign-in gets a new token | `POST /api/auth/login` | None | Everything | Doesn't meet | Improve TC-129 |
| If the session ends while the tracker is open, you're sent to sign in | `PATCH /api/subsections/:id` | None | Everything | Doesn't meet | Automate TC-326 |
| The database stores only a hash of the token | Database | None | Everything | Doesn't meet | Record |

**Judgment calls (agreed):**

- The stored hash is recorded, not tested: it has no scenario, and it checks how the server works inside rather than anything a user can see.
- The cookie has no `Secure` setting. That's a documented choice for a local app on plain `http`, so it isn't scored as a gap.
- TD-04 asks whether each move between states is tested; SEC-02 asks whether each protection is proved. Logout, reset and expiry appear in both and aren't added together.
