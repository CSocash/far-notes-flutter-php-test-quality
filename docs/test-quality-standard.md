# Test Quality Standard

The rules used to judge and improve the tests in this repository. Rules are added one at a time, once agreed.

- **Goal:** make the existing tests check more, and prove it.
- **Before:** `docs/evidence/baseline-assessment.md`, taken at the Git tag `baseline`.
- **Rule IDs** start with the area they come from, such as `API-01`. Each rule belongs to one of nine areas, except `GEN-01`, which applies to all of them. A test can be judged by several rules.
- **Results:** each test **meets**, **partly meets** or **doesn't meet** a rule. Some rules, such as `TD-01`, judge inputs or limits instead of tests, so their counts can't be added together.
- **Every rule has a baseline table** showing what was judged, what is tested, what is missing, and the result. Tables are filled from the code at the `baseline` tag and not changed afterward.

## All rules

Only the rules in **bold** (TD-01 to TD-03, and API-01) are written in full so far. The rest are outlines, and their details get agreed before they're used for scoring.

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
| TD-04 | State transitions | When something moves between states (signed out → signed in → expired), test the allowed moves and prove that the disallowed ones are refused | Input coverage |
| TD-05 | Risk | Test the most damaging failures first and most thoroughly | Scenario match |
| TD-06 | Traceability | Each test links to a scenario and checks all of its expected results | Scenario match |

### API testing (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| **API-01** | Agreement | Status, headers and body are all checked and tell the same story | Response agreement |
| API-02 | Schema | The response has the right fields and types, and nothing that shouldn't be there | Response agreement |
| API-03 | Side effects | Read the data back to prove what changed and what didn't | Outcome |
| API-04 | Error responses | Each kind of error gives the right status and message | Response agreement |

### Security testing (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| SEC-01 | Authentication | Wrong credentials gain nothing; right ones gain only that user's access | Outcome |
| SEC-02 | Sessions | Sessions work while valid, and stop after logout, reset or expiry | Outcome |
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

**New tests:** added only where a scenario already exists (such as TC-305, 306, 310, 312, 313, 314, 317 and 318). Other gaps are recorded, not filled. Two agreed exceptions get new scenarios: daylight saving time, and reset-link expiry (TD-02).

**Source:** ISTQB CTFL v4.0, equivalence partitioning.

#### Before and after

| | Before | After |
|---|---|---|
| **The rule** | Unwritten and followed unevenly | Written, with the checks above |
| **Inputs that meet it** | **3 of 13** | Not measured yet |
| … partly meet / don't meet | 1 / 9 | Not measured yet |
| **Groups tested** | 22 of 48 | Not measured yet |
| **Deliberate bugs caught** | Not run yet | Not run yet |

#### Baseline result for each input

Scored by AI from reading the code at `baseline`. The groups are AI's judgment, based on the server's validation code. All are API inputs except the last, and UI tests aren't counted for those: TC-006, for example, saves a valid date through the browser.

| Input | Tested | Missing | Groups | Result |
|---|---|---|---|---|
| Sign-in identifier | Username, email, other case, padded, unknown | – | 5 of 5 | Meets |
| Sign-in password | Right, wrong | – | 2 of 2 | Meets |
| Bearer token | Valid, malformed, unknown | – | 3 of 3 | Meets |
| Section heading | Text, HTML | Not text | 2 of 3 | Doesn't meet |
| Notes | Text, HTML | Not text | 2 of 3 | Doesn't meet |
| `part` | 61, 91 | Missing, unsupported | 2 of 4 | Doesn't meet |
| Registration username | Valid | Bad characters, duplicate | 1 of 3 | Doesn't meet |
| Registration email | Valid | Bad format, duplicate | 1 of 3 | Doesn't meet |
| `covered` | True | False, not true/false | 1 of 3 | Doesn't meet |
| Reset token | Valid | Malformed, unknown, expired, used | 1 of 5 | Doesn't meet |
| Request body | JSON object | Malformed, not an object | 1 of 3 | Doesn't meet |
| `date` | – | All (see below) | 0 of 8 | Doesn't meet |
| Moment an item is marked covered (time zone) | DST, by TC-006 | Standard time, zone without DST | 1 of 3 | Partly meets |

##### Groups for `date`

Results are from running `is_iso_date` (`backend/validation.php`) on 21 values on 2026-11-29.

| Group | Type | Example | Result | Scenario | Planned layer |
|---|---|---|---|---|---|
| Today | Valid | – | Accepted | TC-101 | UI, through TC-006 (already there) |
| Past | Valid | 1900-01-01 | Accepted | None alone (TC-415 has an uncovered item); to be written | API |
| Future | Valid | 9999-12-31 | Accepted | TC-414 (current behavior; open question) | Unit gap |
| Empty (clears the date) | Valid | "" | Accepted | TC-416 | Unit gap |
| Not on the calendar | Invalid | 2026-04-31, 2026-13-01 | Refused | TC-314 | API, one value |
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

| Limit | Boundary pair | Tested | Missing | Scenario | Result |
|---|---|---|---|---|---|
| Sign-in attempts | 8 / 9 | Both | – | TC-217 | Meets |
| Password minimum | 15 / 14 characters | Neither | Both | TC-400, 307 | Doesn't meet |
| Password maximum | 1024 / 1025 bytes | Neither | Both | TC-402 | Doesn't meet |
| Username minimum | 1 / 0 characters | Neither | Both | TC-403 (1 only) | Doesn't meet |
| Username maximum | 64 / 65 characters | Neither | Both | TC-403 | Doesn't meet |
| Email maximum | 254 / 255 characters | Neither | Both | TC-405 | Doesn't meet |
| Request body | 16,384 / 16,385 bytes | Neither | Both | TC-407 | Doesn't meet |
| Registration attempts | 5 / 6 | Neither | Both | TC-218 | Doesn't meet |
| Forgot-password attempts | 8 / 9 | Neither | Both | TC-219 | Doesn't meet |
| Rate-limit window | 15 minutes | Neither | Both | None found | Doesn't meet |
| Session life | 7 days | Neither (TC-129 checks only what the cookie says) | Both | TC-225 (expired side) | Doesn't meet |
| Reset-link life | 30 minutes | Neither | Both | None found (to be written) | Doesn't meet |
| Last day of February | 29 Feb in a leap year / other year | Neither | Both | TC-413 | Doesn't meet |
| Local midnight | 23:59 / 00:00 | Neither | Both | None found (to be written) | Doesn't meet |
| DST starts (8 Mar 2026) | Before / after 02:00 | Neither | Both | None found (to be written) | Doesn't meet |
| DST ends (1 Nov 2026) | Before / after 02:00 | Neither | Both | None found (to be written) | Doesn't meet |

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

| Decision | Conditions | Tested | Missing | Rows | Result |
|---|---|---|---|---|---|
| Serving forbidden files | 10 paths × signed in or out | All (TC-221) | – | 20 of 20 | Meets |
| Page redirects | Tracker or sign-in page × signed in or out | All (TC-200, 202, 002, E2E) | – | 4 of 4 | Meets |
| Sign-in | Known or unknown user × right or wrong password (unknown user: the password makes no difference) | All (TC-003, 215, 301) | – | 3 of 3 | Meets |
| Origin check on a write or read | Origin (none, same site, app, other) × credentials (none, cookie, bearer) | 7, one by E2E only | No origin + bearer; same site + none, + bearer; app + none; other + none | 7 of 12 | Partly meets |
| Changing a section heading | Owner × locked × right part | Own unlocked, own locked, other's unlocked | Other's locked; own with the wrong part, locked and unlocked (TC-205) | 3 of 6 | Partly meets |
| Changing a study item | Owner × section locked × right part | Own in a locked section, other user's | Own in an unlocked section; wrong part (TC-205) | 2 of 4 | Partly meets |
| Showing items on the website | Filter (3) × search (none, some match) | Filter "all", with and without a search | Covered and uncovered, each with and without a search | 2 of 6 | Doesn't meet |

- **Other user's locked section:** "not yours" (404) must win over "locked" (403), because a 403 would reveal that the section exists. The code checks ownership first, but no test would notice if the order changed.
- **No origin + bearer token** is what the Flutter app sends. Only the device tests cover it.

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

| Test | Tested | Missing | Result |
|---|---|---|---|
| TC-103, 118, 126, 131, 200, 201, 202, 203, 204, 206, 209, 210, 211, 213, 217, 221, 227, 228, 230, 231 | Every required part | – | Meets (20) |
| TC-003, 125, 427 | Status, username | The session cookie | Partly (3) |
| TC-129, 208 | Status, cookie | The username in the body | Partly (2) |
| TC-215, 301 | Status, message | That no cookie is set | Partly (2) |
| TC-020 | Status, field names, token | The username's value | Partly |
| TC-212 | Status, and the note read back | The note in the save response | Partly |
| TC-229 (app origins) | Status, CORS headers | The empty body of the 204 | Partly |
| TC-229 (other origins) | The preflight response in full | The status and body of `/api/auth/me` | Partly |
| TC-232 | The 401 in full, the body of `/api/auth/me` | The status of `/api/auth/me` | Partly |
| TC-233 | Status, content type | The content of the file | Partly |
| TC-222 | Statuses (and the effect, read back) | Both bodies | Doesn't meet |
| TC-406 | Statuses | Error message, username, cookie and no cookie | Doesn't meet |

**Judgment calls (agreed):**

- TC-217: the 8 failed attempts count as setup for the 9th, so checking only their status is enough.
- TC-118 and TC-131: the save counts as setup for the read that follows.
- TC-209: the logout counts as setup for the replayed cookie.
