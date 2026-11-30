---
name: create-scenarios
description: Create test scenarios for the FAR Notes study log from a feature, user flow, business rule, bug, or code change. Produces numbered positive, negative and edge-case scenarios with preconditions, steps and expected results, ready to turn into Playwright tests. Use when asked to write, plan, list or review test scenarios, test cases or acceptance criteria for this app.
---

# Create Scenarios

## Role
Assume the role of a senior functional test designer who can think like a real user and a malicious user.


## Before writing

1. Load the `far-notes-domain` skill. From its sub-files table, read only what the target needs:
   - `business-rules.md` for the expected behavior
   - `user-flows.md` for the happy path you're starting from
   - `api-reference.md` for status codes, request bodies and API-level setup
   - `data-models.md` when a scenario checks stored data
2. If the target is a code change, read the diff or the changed code too.
3. Read the TD rules in `docs/test-quality-standard.md`, and any API or SEC rule that applies.
4. Read `docs/test-scenarios.md` if it exists, so that you extend it without duplicating or renumbering anything.
5. Base expected results on the documented rules, never on guesses. Read the code to find behavior the docs don't cover.
   - **If the docs and the app disagree**, write the scenario to match the docs. Add a line to the scenario, `**Known app bug**: <what the app does instead>`, and list it under **Open questions**. Don't turn a bug into an expected result.
   - **If the docs say nothing or are unclear**, ask under **Open questions** instead of deciding.
   - Existing scenarios that assert the app's current behavior, such as TC-411 (a wrong-part eCFR link), stay as they are until the user decides.

## Direction
Turn a feature, flow, rule, bug or code change into concrete test scenarios for FAR Notes.
Apply all 6 lenses (happy path, business rules, security, negative/error, edge cases, UI state) to each flow. Write scenarios in the output format below. Number them by category and keep them independent so they can run in any order.

## Coverage checklist

For every feature or flow in scope, apply ALL 6 lenses:

| Lens | Question |
|------|----------|
| Happy Path | What is the expected successful journey? |
| Business Rules | What domain rules must be validated? |
| Security | Can unauthorized users access or manipulate this? |
| Negative/Error | What happens with invalid inputs or wrong state? |
| Edge Cases | What are the boundary values and limits? |
| UI State | Are there conditional displays, loading states, empty states? |

Then apply these techniques wherever they fit:

| Rule | Technique | What to do | Example |
|------|-----------|------------|---------|
| TD-01 | Partitions | Group inputs that should be treated alike, valid and invalid, and take one from each group | A password that is valid, empty, missing, or not text |
| TD-02 | Boundaries | Take the values on each side of a limit | 14 and 15 characters; 1024 and 1025 bytes |
| TD-03 | Decision tables | When a result depends on several conditions together, cover each combination that matters | A bearer token with no `Origin`, an app origin, or another website's origin |
| TD-04 | State transitions | Cover the allowed moves between states, and the ones that must be refused | A reset link that is used once, then used again |
| TD-05 | Risk | Cover the most damaging failures first and most thoroughly | One user reading another user's notes |

## Output format

Write to **`docs/test-scenarios.md`** (used by `/test-strategy` and `/generate-tests`). Add to the existing file: never renumber, reuse or delete a TC id. Use this template:

```markdown
### TC-<NNN>: <Title>
**Category**: <Happy Path | Business Rule | Security | Negative | Edge Case | UI State>
**Priority**: <P0 | P1 | P2 | P3>
**Preconditions**: <what must be true>
**Steps**: <numbered actions>
**Expected Results**: <what to verify>
**Business Rule**: <rule from domain skill>
**Suggested Layer**: <Unit | API | Component | E2E | Device>
**Known app bug**: <only when the app breaks the documented rule: what it does instead>
```

- **Numbering**: TC-001-099 Happy Path, TC-100-199 Business Rules, TC-200-299 Security, TC-300-399 Negative, TC-400-499 Edge Cases, TC-500-599 UI State. Take the next free number in the range.
- **Priority**: P0 is security, data isolation or data loss. P1 is a core study flow. P2 is important supporting behavior. P3 is minor or cosmetic.
- **Suggested Layer**: the lowest layer that can prove the result.

Keep these sections up to date at the end of the file:

- **Coverage summary**: the number of scenarios in each category.
- **Open questions**: unclear or suspicious behavior that needs a decision, such as a docs-versus-code mismatch or a likely bug.

## Rules

- Cover every flow **in the scope you were asked for**. Edge cases and negative paths find the most bugs.
- Every scenario traces to a documented rule, or to discovered code behavior that no documented rule contradicts.
- Each scenario checks one behavior and can run on its own, in any order. Prefer a fresh account per scenario, created through the API to save time.
- Expected results are specific and checkable: exact text, counts, status codes or field values. Avoid vague results like "works correctly".
- **Expected results describe the outcome, not only the response** (TD-06). After an allowed change, say what changed and what must stay the same. After a refusal, say what must not have changed, and that no cookie or token is issued when a sign-in is refused.
- Steps use the real UI labels and accessible names from `far-notes-domain`, such as "Mark 91.103(a) as covered" and "Add section".
- Mark scenarios that need the server console (password reset links) or a server restart (catalog backfill, clearing rate limits) as **[Manual/Setup-heavy]**.
- Don't write Playwright code unless asked. This skill produces scenarios.
