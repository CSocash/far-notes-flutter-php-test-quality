# Test Quality Standard

The rules used to judge and improve the tests in this repository. Rules are added one at a time, once agreed.

- **Goal:** make the existing tests check more, and prove it.
- **Before:** `docs/evidence/baseline-assessment.md`, taken at the Git tag `baseline`.
- **Rule IDs** start with the area they come from, such as `API-01`. Each rule belongs to one of nine areas, except `GEN-01`, which applies to all of them. A test can be judged by several rules.
- **Results:** each test **meets**, **partly meets** or **doesn't meet** a rule.

## All rules

Only **API-01** is written in full so far. The rest are outlines, and their details get agreed before they're used for scoring.

**Categories** are how scores are reported: response agreement, outcome, fault detection, input coverage, scenario match, reliability and realism, clarity. Fault detection is mainly measured by the deliberate bugs rather than by rules. Rules marked *whole suite* don't score single tests.

### General

| Rule | Name | What it's about | Category |
|---|---|---|---|
| GEN-01 | Prove the outcome | A test checks the real result, not only that something responded or appeared | Outcome |

GEN-01 is the principle behind many rules, such as API-03 and SEC-01 to SEC-03. To avoid counting a weakness twice, a test is scored on GEN-01 only when no area rule covers that outcome.

### ISTQB/test design (pass 1)

| Rule | Name | What it's about | Category |
|---|---|---|---|
| TD-01 | Partitions | Group inputs that should be treated alike and test one from each group, valid and invalid | Input coverage |
| TD-02 | Boundaries | Test the values on each side of a limit, such as 14 and 15 characters | Input coverage |
| TD-03 | Decision tables | When the result depends on a combination of conditions, test each combination that matters | Input coverage |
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

| Result | Tests |
|---|---|
| **Meets (20)** | TC-103, 118, 126, 131, 200, 201, 202, 203, 204, 206, 209, 210, 211, 213, 217, 221, 227, 228, 230, 231 |
| **Partly meets (13)** | See below |
| **Doesn't meet (2)** | TC-222 and TC-406: status only |

| Partly meets | Missing |
|---|---|
| TC-003, 125, 427 | The session cookie on a successful sign-in |
| TC-208, 129 | The username in the sign-in body |
| TC-215, 301 | No cookie on a refused sign-in |
| TC-020 | The username's value (only the field's presence is checked) |
| TC-212 | The note in the save response (the note is checked by reading it back) |
| TC-229 (app origins) | The empty body of the 204 |
| TC-229 (other origins) | The status and body of `/api/auth/me` |
| TC-232 | The status of `/api/auth/me` |
| TC-233 | The content of the file |

**Judgment calls (agreed):**

- TC-217: the 8 failed attempts count as setup for the 9th, so checking only their status is enough.
- TC-118 and TC-131: the save counts as setup for the read that follows.
- TC-209: the logout counts as setup for the replayed cookie.
