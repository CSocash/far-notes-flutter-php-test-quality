# Case study: using AI to improve test quality

Progress report, 30 November 2026. Figures come from `improvements.md`, `../test-quality-standard.md` and the bug results in `bugs/`.

## Summary

The project started with a copy of an existing app whose 93 tests all passed. To find out what those passes were worth, 23 bugs were put into a separate copy of the app, one at a time. The 91 non-device tests caught **3** of them.

Fifteen existing tests have since been improved and six scenarios have been given a test, without changing the app. The suite now catches **21 of the 23**, and a real sign-in bug was found along the way.

**This isn't a general detection rate.** Most of the 23 bugs were chosen at weak spots already suspected, so they show whether known gaps were closed, not how good the whole suite is.

## Latest results

Run on 30 November 2026 at 13:07, with the six new tests.

| Tests | Passed | Failed as expected | Failed | Time |
|---|---|---|---|---|
| API tests | 101 of 104 | 3 | 0 | 8.0 s |
| Component tests | 19 of 19 | 0 | 0 | 5.0 s |
| E2E tests | 8 of 8 | 0 | 0 | 2.9 s |
| Android device test (TC-023) | 1 of 1 | 0 | 0 | 51.7 s |
| iOS device test (TC-022) | 1 of 1 | 0 | 0 | 46.5 s |
| **All pytest tests** | **130 of 133** | **3** | **0** | **114.2 s** |

The 3 expected failures are the real sign-in bug, which isn't fixed. The 6 Flutter unit tests, Ruff and the Flutter analysis also passed. The Locust load tests weren't run. The same suite had 93 test cases before the work. Of the extra 40, 19 are more cases of scenarios that already had a test, and 21 are for the six newly automated scenarios.

## Deliberate bugs caught

| Stage | Caught | Missed |
|---|---|---|
| Baseline | 3 of 23 | 20 |
| After improving TC-126 and TC-206 (password reset) | 8 of 23 | 15 |
| After improving TC-003, 125, 215, 301 and 406 (sign-in) | 9 of 23 | 14 |
| After improving TC-213 and TC-427 (sign-in) | 9 of 23 | 14 |
| After improving TC-204 and TC-221 (access) | 11 of 23 | 12 |
| After improving TC-118 and TC-230 (saving changes) | 13 of 23 | 10 |
| After improving TC-006 and TC-525 (dates and pop-up messages) | 15 of 23 | 8 |
| After the new tests TC-127, 128, 130, 223, 225 and 235 (sessions, reset links and extra fields) | 21 of 23 | 2 |

Device tests aren't part of these runs.

## How it was done

1. Assess the original tests and record the result before changing anything.
2. Write rules for a good test, each with a baseline score and a plan for every gap. 19 of 41 rules are written in full.
3. Choose bugs and predict whether the original tests would catch each one. Of the first 22 predictions, 21 were right.
4. Prove that each bug is real, then run it against the original tests.
5. Update the scenario, then improve the test.
6. Run the same bugs again, and record the new scores, including surprises and corrections.

## Four examples

**A password reset that didn't change the password.** TC-126 checked the success message and that sessions ended. A copy of the app that never saved the new password passed it. TC-126 now tries the old and new passwords.

**A SQL injection test that couldn't detect SQL injection.** TC-213, a top-priority test, sent a wrong password, so sign-in was refused even when the SQL ran. With that bug planted, it passed, and so did all 91 non-device baseline tests. It now has a case with the right password. The app itself isn't vulnerable here.

**A path test that sent a different path.** TC-221 was meant to request paths containing `..`, but Playwright rewrote them before sending, so 4 of its 20 runs repeated another case. It now sends every path exactly as written. Six bugs aimed at TC-204 and TC-221 were run before editing, along with two earlier ones; all 8 predictions were right.

**A save test that couldn't see lost data.** TC-230 saved a note on an item that had nothing else to lose. A copy of the app that erased the item's date on every save of a note passed it. TC-230 now starts with every field filled in, saves each field alone, and checks the rest of the list and another user's list.

## Scores that have changed

| What was counted | Baseline | Now |
|---|---|---|
| API-01: API test functions that check that the status, headers and body agree | 20 of 35 | 26 of 35 |
| API-02: kinds of response whose fields and types are fully checked | 6 of 13 | 9 of 13 |
| API-03: actions where a test proves what changed and what didn't | 8 of 16 | 15 of 16 |
| API-04: error responses that a test fully checks | 7 of 28 | 8 of 28 |
| SEC-01: sign-in and password protections that a test fully proves | 2 of 12 | 8 of 12 |
| SEC-02: protections about staying signed in or being signed out that a test fully proves | 5 of 12 | 7 of 12 |
| SEC-03: protections that stop people or other websites from reaching or changing what they shouldn't, which a test fully proves | 6 of 15 (corrected from 7) | 10 of 15 |
| SEC-04: places where harmful input is proven to be handled safely | 2 of 10 (corrected from 3) | 5 of 10 |
| TD-01: inputs where every group of values is tested | 2 of 13 | 3 of 13 |
| TD-02: limits where both sides are tested | 1 of 16 | 3 of 16 |
| TD-03: decisions where every combination that matters is tested | 2 of 7 | 3 of 7 |
| TD-04: things that change state where every listed move is tested | 1 of 7 | 2 of 7 |
| TD-06: scenarios where the test checks every expected result | 53 of 57 | 54 of 57 |
| CODE-02: properties of how tests use lists of inputs that are right across the suite | 1 of 6 | 2 of 6 |
| CODE-03: properties of test labels that are right across the suite | 4 of 7 | 5 of 7 |

Of the other 4 rules, TD-05 now has a test for 26 of its 27 P0 scenarios (23 of 23 at the baseline, before four more became P0), and the other 3 haven't been measured again. Scores come from AI reading the tests, so they involve judgment. They can't be added together, because one fix can improve several rows.

## Who did what

| The project owner | AI (Claude Code) |
|---|---|
| Set the goal: depth first, and evidence before and after | Read the code and drafted rules, scores and plans |
| Questioned and agreed each rule, and asked for changes, such as daylight saving dates and clearer wording | Chose the bugs, wrote the script that runs them, and predicted the results |
| Approved each set of test fixes and results before it was committed | Wrote the test improvements and reported what failed or surprised it |
| Merged the pull requests into `main` | Prepared the pull requests |

### Where AI was wrong, and how it was found

| What went wrong | What found it |
|---|---|
| TC-213 was scored as complete at baseline, but couldn't detect SQL injection | Running a real bug |
| TC-221 was scored as complete for the server's own files, but missed a bug that let anyone download a database | Running a real bug |
| TD-03-1 was predicted to be missed, but TC-230 caught it: the bug was broader than intended | Running the bug |
| The first version of the improved TC-125 dropped a check that the original had | Extra bugs, before committing |
| The first version of the improved TC-301 couldn't tell if an empty password was accepted | Extra bugs, before committing |
| The first version of the improved TC-230 ignored other users' data | Extra bugs, before committing |

**The main lesson:** reading a test isn't enough to know that it works. Breaking the app on purpose showed what reading had missed, by AI as well as in the original tests.

## A real bug found

Signing in with an empty, missing or non-text password answers 200 with PHP warnings that show server file paths, instead of 401. Nobody gets signed in. It hasn't been fixed, because this project improves tests. Three expected failures record it, and the run fails once it's fixed until their mark is removed.

## Limits and what's left

- 2 of the 23 bugs are still missed, and both need new tests: a 14-character password is accepted, and an impossible date is saved.
- Some of the other bugs tried are still missed too, such as a wrong date just after the clocks change, and a session that lasts another 7 days each time it's used.
- A second app bug, already known, was confirmed in a browser: the heading box of a new section doesn't get focus. It isn't fixed either, and has no test yet.
- Most of the rules for UI, mobile, accessibility, performance and process are only outlined.
- Tests don't run automatically yet: the pipeline isn't connected.
- Other bugs, beyond the 23, were chosen to test the improvements. They are in `improvements.md` and aren't counted in these results.
