---
name: tdd-implementation
description: Orchestrating the implementation of a task according to the approved plan — contract skeletons, tests written by an isolated agent that knows only the contracts (RED), implementation (GREEN), refactoring, e2e tests for key features, code and security review (max 3 fix rounds), Definition of Done verification by quality-gate and preparing delivery. Use when implementing a task from docs/tasks/ (the /bykai:implement command).
---

# TDD implementation — orchestration

The main thread (you) is the **orchestrator**: you do not write tests or logic yourself, you drive the loop, delegating to agents and enforcing the gates. Exception: `tdd: not-applicable` tasks of size S you may implement yourself, still finishing with the review loop and DoD verification.

## 0. Preconditions (check them; stop if not met)
- `plan.md` has `status: approved` (or explicit approval from the human in this conversation).
- Dependencies in `depends_on` have status `done`.
- Clean working tree; branch according to `code-delivery` (create it if needed).
- Test/lint commands from AGENTS.md (`## bykai configuration`) work — run the full test suite to know the baseline. Report red tests at the start before beginning.
- `task.md` → `status: in-progress`.

## 1. Contract skeletons
Create the files from the plan's "Contracts" section: types, interfaces, signatures with a body that throws `NotImplemented` (or an equivalent), API schemas. The code compiles/imports. Commit: `chore(<scope>): add contract skeletons` (or combine with the test commit).

With `tdd: not-applicable` → go to step 3 (implementation), then 5 (review) and 6 (DoD).

## 2. RED — tests from contracts (agent `contract-test-writer`)
1. Create `.bykai/test-isolation.json` from the JSON block in the plan's "Test isolation" section, adding the field `"task": "TASK-NNN"`. Make sure `.bykai/` is in `.gitignore`.
2. Invoke the `contract-test-writer` agent with a brief containing **only**:
   - the SPEC path and the task's list of ACs/BRs/NFRs,
   - the `plan.md` path with an instruction to read only the sections: Contracts, Test strategy, Test isolation,
   - the paths of the contract/skeleton files,
   - the standards from the plan's "Project standards" section (especially test standards) and the location of helpers/fixtures,
   - the test run command.
   Do **not** pass the implementation, the approach or the implementation steps.
3. When it finishes: delete `.bykai/test-isolation.json`.
4. Verify RED: run the new tests — they must **fail because of assertions / NotImplemented**, not syntax/import errors. Every AC in the strategy has a test (grep for `AC-`).
5. If the agent reported gaps in the contracts → complete the plan (Contracts section, an entry in the plan) and repeat step 2 for the missing tests.
6. Commit: `test(<scope>): add contract tests for TASK-NNN [RED]`.

## 3. GREEN — implementation (agent `implementer`)
1. Invoke `implementer` with: the plan path (all of it), the analysis, the SPEC, the list of standards from the plan, the list of tests to turn green, the commands.
2. Rules for the implementer (contained in its definition): minimal code to pass the tests, plan steps in order, **no modifying the tests** from the RED phase, compliance with `engineering-principles`.
3. If the implementer reports that a test is wrong: assess the report against the SPEC and the contract.
   - test inconsistent with the SPEC/contract → `contract-test-writer` fixes the test (again with isolation),
   - test consistent, contract insufficient/wrong → update the plan (Contracts), then the tests, then the code,
   - SPEC unclear/wrong → `task.md: blocked`, a question for the human. Stop.
4. After GREEN: full test suite, lint, typecheck. Commit(s): `feat(<scope>): ... ` with `Refs: TASK-NNN`.

## 4. REFACTOR and E2E
1. Refactor (implementer) without changing behavior; tests green. Commit `refactor(...)` if there were changes.
2. If `e2e: required`: invoke `e2e-test-writer` with the `E2E-n` scenarios from the SPEC, the task's ACs, a description of the public entry points (URLs, endpoints, CLI commands — from the contracts) and the e2e standards from the plan/AGENTS.md. The agent writes black-box tests; run them. Failure → diagnosis: implementation bug (implementer) vs. test bug (e2e-test-writer) vs. environment.
3. Commit: `test(<scope>): add e2e tests for E2E-n`.

## 5. Code review and security review (skill `implementation-review`)
Precondition: full test suite, lint and typecheck green. Create `implementation-notes.md` (schema `implementation-notes`, `status: in-progress`) if it does not exist yet.
1. **Round r = 1..3:** invoke `code-reviewer` and `security-reviewer` **in parallel** (brief: task ID, round, base commit, SPEC, `plan.md`, standards from the plan, existing report in rounds 2–3). They write `review-code.md` and `review-security.md`.
2. Both verdicts `approved` → step 6.
3. Otherwise:
   - every new **LOW** finding → "Low-severity findings" in `implementation-notes.md`, status `noted` in the report,
   - open **HIGH/MEDIUM** findings → `implementer` (code) or `contract-test-writer` (tests; test isolation active as in step 2); the implementer still must not weaken tests,
   - full test suite, lint, typecheck green → commit `fix(<scope>): address review findings (round r)` with `Refs: TASK-NNN`,
   - next round (reviewers verify fixes and review the new diff).
4. **After round 3** with HIGH/MEDIUM still open: the reports carry `verdict: escalated`; copy the findings to "Unresolved findings" in `implementation-notes.md` and continue to step 6. Do not start a 4th round.

## 6. DoD verification (agent `quality-gate`)
1. Invoke `quality-gate` with the task ID. The agent runs the commands, builds the AC→test matrix, checks the review reports and implementation notes, reviews the diff against the plan and the rules, assesses the general DoD + task DoD and writes `dod-report.md`.
2. `result: failed` because of tests/implementation/documentation → go back to the relevant step with the "Required actions" list (at most 3 DoD iterations; changes to code after the review loop get a short re-review of that diff by both reviewers, without starting a new round count). `result: failed` only because of **unresolved review findings** → do not loop; go to step 7 and report them to the human, who may accept them (status `accepted` + reason in the notes, then `/bykai:dod` again) or ask for more work.
3. `result: passed` → step 7.

## 7. Delivery
1. Documentation: README/AGENTS.md/ADR/standards if the plan requires it; complete the traceability matrix in the SPEC. `implementation-notes.md` → `status: final`.
2. `task.md` → `status: review` (only with DoD `passed`; otherwise leave `in-progress`). Update `docs/tasks/README.md`.
3. Push and PR according to `code-delivery` (only if the human asks for it or `autonomy: high`). PR description from the template, with the review and DoD results.
4. **Summary for the human** (in the configured `communication_language`): what was done, tests (count, ACs covered), review results (rounds, ratings, fixed findings), LOW findings recorded, DoD result, deviations from the plan and — prominently — **every unresolved HIGH/MEDIUM finding** with location and recommendation.

## Loop rules
- Record every deviation from the plan in `implementation-notes.md` ("Deviations from plan") with the reason.
- Do not expand the scope. Problems found outside the task → propose a new TASK.
- Never disable or "loosen" a test to get a green result.
