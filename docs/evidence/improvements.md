# Test improvements

A record of each improved test, with what it checked before and what it checks now. The rules are in `docs/test-quality-standard.md`, and the deliberate bugs are in `docs/evidence/bugs/`.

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

| Rule | Baseline | After |
|---|---|---|
| API-03: prove the side effect | 8 of 16 writes | 11 of 16 writes |
| SEC-01: authentication | 2 of 12 protections | 3 of 12 protections |
| SEC-02: sessions | 5 of 12 protections | 6 of 12 protections |
| SEC-03: access control | 7 of 15 protections | 8 of 15 protections |
| TD-06: traceability | 53 of 57 scenarios | 54 of 57 scenarios |

Scored by AI from reading the code, like the baseline.

### Extra bugs

Ten more bugs, each a different way for these features to go wrong, were all caught by TC-126 or TC-206 (`docs/evidence/bugs/extra_password_reset.py`). They were chosen after the tests were written and weren't run against the old tests, so they show that the new checks work but aren't before-and-after evidence.

### Left for later

- "Username or password is incorrect." now has another copy, in `test_password_reset.py` (CODE-04).
- TC-126's check of session B and the app stops at the first failure (CODE-02).
- The device tests weren't rerun, because no app or device test code changed.
