# Baseline Assessment

How good the tests were **before** any improvement, so that later changes can be compared with it.

| | |
|---|---|
| **Assessed** | 2026-11-29 |
| **Code assessed** | Git tag `baseline` (commit `a334f16`), an unchanged copy of far-notes-flutter-php at `aae432e` |
| **Changes since the tag, when assessed** | `README.md` only; no test or app code |
| **Goal of the project** | Make the existing tests check more (depth). Automating more scenarios (breadth) is secondary. |
| **How it was made** | AI (Claude Code) read the Python tests, the Locust script and the Dart unit tests, then rated each practice. The numbers in section 1 come from commands; the levels in section 3 are AI's judgment. |

Don't edit the findings later to match the results. If something here proves wrong, add it to section 5.

## 1. Measurements

| Measure | Value | Source |
|---|---|---|
| Python tests collected | 93: 67 API, 19 component, 5 E2E, 2 device | `pytest --collect-only` with each layer marker |
| Full run without device tests | **91 passed**, 2 deselected, 1 warning, 11.22 s | `.venv/bin/pytest -q` |
| Device tests | **Not run** | Need the Simulator and emulator |
| Load test | **Not run** | Read only |
| Dart unit tests | **6 passed** | `flutter test` in `app/` |
| Lint | All checks passed | `.venv/bin/ruff check tests` |
| Tests marked `smoke` / `mobile` | 56 / 15 | `pytest --collect-only --run-device -m <marker>` |
| API tests asserting 400, 405, 413, or 500 | None found | Search and reading of `tests/api` |
| GitHub issues in this repo | 0 | `gh issue list --state all` |

Versions: Python 3.14.5, PHP 8.4.1, Ruff 0.17.6, pytest 9.2.0, Playwright 1.64.1.

The one warning is `PytestRemovedIn10Warning`, about the session-scoped `base_url` fixture.

### Scenarios with at least one test (57 of 180)

| By priority | Automated | | By category | Automated |
|---|---|---|---|---|
| P0 | 23 of 23 | | Happy Path | 9 of 22 |
| P1 | 19 of 57 | | Business Rule | 6 of 33 |
| P2 | 11 of 57 | | Security | 23 of 34 |
| P3 | 4 of 43 | | Negative | 3 of 28 |
| | | | Edge Case | 2 of 31 |
| | | | UI State | 14 of 32 |

This is breadth. It doesn't say how much each test checks.

## 2. Rules in place

There was no single test quality standard with rule IDs. Some practices were described in `docs/test-strategy.md` and the `.claude/skills/` files. Others were habits visible only in the tests, so the rules in section 3 are stated here for comparison.

## 3. Practices

**Levels:** 🟢 used consistently · 🟡 used in places · 🔴 little or none

### 3.1 ISTQB/test design

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Equivalence partitions | Test one value from each group treated alike | TC-232 malformed and unknown tokens, TC-125 letter case; no invalid-input groups for registration | 🟡 |
| Boundaries | Test each side of a limit | TC-217 (8 attempts allowed, 9th blocked); no password, username or body-size limits | 🔴 |
| Decision tables | Test the combinations that matter | TC-221 covers 10 paths × signed in or out; no table written down (see section 4) | 🟡 |
| State transitions | Test allowed and disallowed changes of state | Logout (TC-209, 231), reset (TC-126), expand and collapse (TC-527 to 529); no expired session, or expired or reused reset link | 🟡 |
| Risk | Test the riskiest first | Every scenario has P0–P3; all 23 P0 scenarios have a test | 🟢 |
| Traceability | Link each test to a requirement | TC IDs in test names; some rule references still name `server.js` | 🟢 |

### 3.2 API testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Status, headers and body agree | Check that all three tell the same story | Often good for errors (TC-213, 217); incomplete in TC-406, 222, 233 | 🟡 |
| Response schema | Check fields and types | TC-020 checks login's exact fields; no test checks the full section or study item shape | 🔴 |
| Side effects | Re-read to prove what changed or didn't | Strong in TC-103, 203, 204, 228; incomplete in TC-126 and two TC-206 cases | 🟡 |
| Error responses | Check status and exact message | 401, 403, 404 and 429 covered; 400, 405 and 413 not | 🟡 |

### 3.3 UI testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| User-facing locators | Find elements as users do | Mostly roles and labels; some CSS, usually explained | 🟢 |
| Auto-waiting assertions | Wait for state, not time | `expect` throughout; layout tests read positions and styles once | 🟢 |
| Page objects | Page details in one place, assertions in tests | No `expect` assertions in page objects | 🟢 |
| Realistic stubs | Stubs behave like the server | Hand-written, with no automated check against the real API; an unknown part gets 200 and an empty list, where the API reference says 400 | 🔴 |

### 3.4 Mobile testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Real app and device | Test the built app | Two tests, on a simulator and an emulator, not physical devices | 🟡 |
| Platform differences | Cover where iOS and Android differ | Separate page objects; the same scenario on each | 🟡 |
| Offline | Test lost connections | None | 🔴 |
| Interruptions | Test backgrounding and relaunch | Relaunch only | 🔴 |

Of the 15 tests marked `mobile`, 2 test the Flutter app. The other 13 are 4 website layout tests in Chromium and 9 API tests, so the marker overstates Flutter app testing.

### 3.5 Security testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Authentication | Wrong credentials gain nothing | TC-213, 215, 217; TC-215 and 301 don't check that no cookie is set | 🟡 |
| Sessions | Invalid sessions stop working | TC-126, 209, 210, 231, 232; no expiry test | 🟡 |
| Access control | Users reach only their own data | TC-200 to 204, 222; TC-203 and 204 check both the refusal and the owner's unchanged data | 🟢 |
| Injection | Input is never run as code | SQL in one field (TC-213), HTML (TC-211, 212), paths (TC-221) | 🟡 |

### 3.6 Accessibility testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Names | Controls have correct names | Directly in TC-520, and indirectly through locators | 🟡 |
| Keyboard | Features work without a mouse | Enter and Escape in TC-519 | 🔴 |
| Focus | Focus goes where expected | TC-300, 511, 527 | 🟡 |
| Target size | Controls are big enough to tap | None (TC-524 checks layout) | 🔴 |
| Contrast | Text is readable | None | 🔴 |

### 3.7 Performance testing

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Realistic load | Act like real users | 1–3 second pauses and a 50/20/30 mix; saves only ever set `covered: true` | 🟡 |
| Pass/fail limits | Define "too slow" | None; a next step in `docs/load-testing.md` | 🔴 |
| Content checks | Check the answers under load | None | 🔴 |

### 3.8 Test code (pytest and Python)

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Fixtures | Isolated setup and cleanup | Fresh users, cleanup, and a new test database per run | 🟢 |
| Parametrization | One check, many inputs | 8 `parametrize` uses; overlapping tests remain, such as TC-301/215 and TC-129/208 | 🟡 |
| Markers | Labels are registered and accurate | Registered, but no `--strict-markers`; `mobile` is too broad | 🟡 |
| No duplication | Define things once | Error constants and `wait_for_saved` are repeated | 🟡 |
| Linting | Catch mistakes automatically | Ruff core checks, through an edit hook and the pipeline file | 🟢 |

### 3.9 Process and CI

| Practice | Rule | How it was applied | Level |
|---|---|---|---|
| Pipeline | Tests run on every change | `azure-pipelines.yml` exists, but the pipeline isn't set up for this repo (reported by the project owner; not checked in Azure) | 🔴 |
| Reports | Results are visible | JUnit in the pipeline file, Allure configured; no history setting in `allurerc.mjs` | 🟡 |
| Coverage | Know what is and isn't tested | Scenario coverage is countable (section 1); no code coverage | 🟡 |
| Defect tracking | Bugs are recorded | No GitHub issues in this repo | 🔴 |
| Exit criteria | Define "done" | None found in `docs/` (older reviews aside), `progress_reports/` or `README.md` | 🔴 |

## 4. Example: origin × credentials

Pieced together from the API tests, because no decision table existed:

| Origin | No credentials | Cookie | Bearer token |
|---|---|---|---|
| **None** | 401 (TC-201) | Works (most API tests) | **Not tested at the API layer** |
| **App** | **Not tested** (TC-232 covers bad tokens) | 401 (TC-228) | Works (TC-020, 230) |
| **Other site** | Not tested signed out (TC-206 sends login and sign-up from a signed-in client) | 403 on writes (TC-206) | 403 on writes (TC-230) |

The Flutter app sends a bearer token and sets no `Origin` header (`app/lib/api.dart`). So the combination it relies on is reached only by the two device tests, which a normal run leaves out.

## 5. Known weak spots and corrections

### In existing tests

| Test | Priority | Weakness |
|---|---|---|
| TC-126 | P0 | Doesn't check that the password changed: new one works, old one doesn't |
| TC-206 | P0 | The forgot-password and reset-password cases use `lambda: True` instead of checking for an effect. The forgot-password comment says its only effect is a console line, but the endpoint also replaces the user's `password_resets` row. The reset-password case sends a made-up token, so the password couldn't change anyway. |
| TC-222 | P0 | Doesn't check the 403 and 200 bodies |
| TC-003 | P1 | Doesn't prove that the session works |
| TC-215 | P1 | Doesn't check that no cookie is set |
| TC-125 | P2 | Doesn't prove that the session works |
| TC-301 | P2 | Doesn't check that no cookie is set |
| TC-406 | P2 | Checks the status only |
| TC-427 | P3 | Doesn't prove that the session works |
| Locust script | – | No content checks |

Scenarios without a test that fill a related gap: TC-307 and TC-400 (P1), TC-402, TC-403 and TC-407 (P2).

### Corrections to the first audit

| First audit said | Checked against the code |
|---|---|
| TC-129 checks only Max-Age | **Wrong.** It matches the whole cookie and meets its scenario. No test proves that the server enforces the 7 days. |
| TC-206 has two `lambda: True` checks | **Right, but incomplete.** See the TC-206 row above. |

### Found after the assessment

| Date | Found |
|---|---|
| 2026-11-29 | **A known app bug that no baseline test catches:** signing in with an empty, missing or non-text password returns 200 with PHP warnings showing server file paths, instead of 401. No cookie is set. Confirmed on a throwaway server, with a wrong password as the control (401). Present in the `baseline` code. See `docs/test-scenarios.md`, Open questions 15. |

### Documentation that no longer matches the code

- `docs/test-strategy.md` sends TC-307, 400, 402 and 403 to JavaScript unit tests, but validation is now PHP.
- The `api-reference.md` skill file still describes `server.js` and in-memory rate limits.
- A docstring in `tests/api/test_rate_limits.py` says that rate limits live in server memory. They are now in the database.

## 6. Limits of this assessment

- The levels are one reviewer's judgment. Use counts of rule-following tests and caught bugs as the main results.
- A weakness in one test doesn't mean the whole suite would miss the bug. Each deliberate bug will be run against both the old test and the whole baseline suite.
- "Not tested" means no test was found by reading. No deliberate bugs have been run yet.
