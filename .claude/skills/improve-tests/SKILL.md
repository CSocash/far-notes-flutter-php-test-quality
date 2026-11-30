---
name: improve-tests
description: Improve existing FAR Notes tests so that they check more, and prove it with deliberate bugs. Scores tests against docs/test-quality-standard.md, runs bugs on the original test first, strengthens the scenario and then the test, reruns the bugs, and records before and after results in docs/evidence. Use when asked to improve, strengthen, rescore or find weak spots in existing tests. Use generate-tests to write new tests.
argument-hint: "[TC ids, rule ids such as API-03, or a test file]"
---

# Improve Tests

Make existing tests check more, and show evidence that they do. A test is **improved** when it catches a relevant bug that it missed before, or fully checks something its scenario promises that it only partly checked.

## Sources

| Source | Use it for |
|---|---|
| `docs/test-quality-standard.md` | The rules, how each is scored, and the baseline tables |
| `docs/evidence/improvements.md` | What has been improved so far, and what was left for later |
| `docs/evidence/bugs/` | The deliberate bugs, `run_bugs.py` and earlier results |
| `docs/test-scenarios.md` | The expected results each test must check |
| `playwright-best-practices`, `far-notes-domain` skills | How to write the test, and what the app should do |

## Process

**The user decides when to move on.** Stop and wait for agreement after steps 1 and 7.

### 1. Plan

- Choose a small group of tests. Read each test, its scenario and the rules that apply.
- List what each test checks, what it misses, and which bug would slip through.
- **Compare the planned checks with everything each rule asks for**, line by line, and say which are left out and why. Without this step, the first improved TC-230 ignored other users, which API-03 requires.
- Write down the bugs, and whether each will be caught or missed, **before running anything**.
- Give the plan to the user, and wait.

### 2. Prepare a copy

- Branch from `main`.
- Run bugs only in a separate copy (`git worktree`), never in the working folder. Application code in the working folder doesn't change.
- Use one clean copy with the original tests, and later another with the improved tests. `run_bugs.py` needs a copy with no uncommitted changes, so commit the improved tests in that throwaway copy only.
- Stop any server on port 3100 first. The tests reuse a server that is already there, so they would run against an app without the bug.

### 3. Run the bugs on the ORIGINAL tests

- **Control:** with no bug, every test passes.
- **Proof:** a separate check finds each bug when it is added, and not before. A bug that changes nothing proves nothing.
- Record whether the original tests caught or missed each bug. Reading a test isn't enough: the original TC-213 looked right, but couldn't detect SQL injection.
- If a result contradicts the baseline score, report it. Correct the score only with the user's agreement and a note under the table.

### 4. Strengthen the scenario, then the test

- If a stronger check is needed, update the scenario's expected results first (TD-06), then the test.
- Check the outcome, not only the response: read the data back through a separate request, and check what did **not** change (API-03).
- Use a refused request that is otherwise valid, so that only the protection under test can stop it.
- Keep every case that the original covered. The first rewrite of TC-125 lost the fully capitalized username.

### 5. Rerun, and try extra bugs

- Run the same bugs on the improved tests.
- Then choose **extra bugs** aimed at the new checks, and run them on the original and the improved tests. Report any that are still missed.
- Run each improved test 3 times, then the whole suite and Ruff.

### 6. Rescore

- Rescore only the rules that were measured again, and count the same things as at the baseline.
- Say what is counted, in full: "Sign-in and password protections that a test fully proves (SEC-01): 3 of 12".
- The bug results come from running tests. The other scores come from reading them, so say that they involve judgment.

### 7. Report, and wait

Give the user these results **before** committing:

- each test, with what it checked before and checks now
- each bug, with the prediction and the result before and after, including predictions that were wrong
- the scores before and after, and any corrections
- what is still missed, and why

After the user agrees, record it in `docs/evidence/improvements.md`, the "Before and after" tables in the standard and the bug results. Commit and push only when asked. Update the case study only when asked, and then all its copies together.

## Rules

- **Never shape a score to fit.** Baseline results don't change, except to correct a mistake, with a note saying why.
- **The share of bugs caught isn't a general detection rate.** Most bugs were chosen at known weak spots. Say so wherever the number appears.
- **A real bug in the app isn't fixed here.** Report it, and mark its test as described in `playwright-best-practices` › Known bugs.
- **Never** use port 3000 or `data/part91.sqlite`.
- Write tables in whole phrases, with every endpoint named and no shorthand.
