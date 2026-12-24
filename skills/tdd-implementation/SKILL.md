---
name: tdd-implementation
description: Orchestrates a task's implementation — skeletons, isolated contract tests (RED), GREEN, refactor, e2e, review loop, one full test run, DoD, delivery. Use for /bykai:implement or a task from docs/tasks/.
---

# TDD implementation — orchestration

This is the **canonical flow of a task** from an approved plan to delivery; commands and the pipeline refer to it and do not restate it. The main thread (you) is the **orchestrator**: you delegate to agents and enforce the gates; you write no tests or logic yourself, except the mechanical skeleton (step 1) and `tdd: not-applicable` tasks of size S (still followed by review and DoD).

`TOOL = python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/bykai_tool.py` (Windows: `python` or `py -3`) — use it for every mechanical edit; it keeps line endings.

**Throughout the task:**
- **Tests:** agents run targeted tests while working; the full suite runs once, in step 5a (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`).
- **Commits:** before each one `TOOL lf-check --staged --fix`; stage files by explicit path (another task's documents may be prepared in the working tree); Conventional Commits with `Refs: TASK-NNN`.
- **Logging:** inside a pipeline run, after every delegation `TOOL run-log <report> --stage … --target TASK-NNN --result … --model … --tokens … --duration …` with the usage the tool reports for the agent (Claude Code: `subagent_tokens`, `duration_ms`).
- **Notes:** every deviation from the plan goes to `implementation-notes.md` → "Deviations from plan"; problems outside the scope become proposed tasks; a test is never disabled or loosened to get green.
- **Special cases** (a disputed test, a failed DoD, failures outside the task, resuming): [references/special-cases.md](references/special-cases.md).

## 0. Start
- Preconditions — stop if not met: `plan.md` `status: approved` (or the human's explicit approval here); `depends_on` tasks `done`; clean working tree; branch per `code-delivery`. No baseline test run.
- `TOOL context-pack TASK-NNN --for full` and `--for red`. Agents read the pack instead of the whole SPEC/db-plan/plan and open a source only for what it lacks; regenerate the packs when the plan's Contracts change.
- `task.md` → `status: in-progress`.
- **Increments** (plan has `## Increments`, size L): run steps 1–4 once per increment, in order — the test agent gets only that increment's ACs and contracts, each increment ends green and committed. Steps 5–7 run once, after the last increment. Note each finished increment in the notes' Summary.
- With `tdd: not-applicable`: step 3, then 5–7.

## 1. Contract skeletons
Create the plan's Contracts and the test support Test setup marks as added in this step, with stub bodies (`testing-strategy` §3): a neutral value of the declared type or a throw, exactly as "Passing on skeleton" assumes.
- Mechanical (signatures and types from the contracts) → yourself; needs design decisions (wiring, generics, framework registration) → `implementer` with the plan's step 1 only.
- The skeleton only adds symbols or stubs new paths; existing behaviour and the existing suite stay intact.
- Verify: typecheck + targeted tests of the touched modules. Commit `chore(<scope>): add contract skeletons` (or together with step 2).

## 2. RED — tests from contracts (`contract-test-writer`)
1. `TOOL isolation-on <plan.md>`.
2. Brief: the red context pack (with Test setup), the contract files, the plan's standards (test standards first), the targeted test command — never the approach, the steps or the implementation.
3. `TOOL isolation-off` when it finishes, also after an error.
4. Verify with a targeted run: no syntax/import/configuration failures; the tests passing on the skeleton are **exactly** the "Passing on skeleton" list (an unexpected pass = a vacuous test or a stub doing real work → back to the agent); every AC of the strategy has a test (grep `AC-`); negative assertions have a positive control (spot-check).
5. Reported gaps in Contracts or Test setup → complete the plan, regenerate the packs, repeat for the missing tests.
6. Commit `test(<scope>): add contract tests for TASK-NNN [RED]`.

## 3. GREEN (`implementer`)
Brief: the full context pack, the whole plan, the analysis (or the plan's Analysis), the plan's standards, the tests to turn green, the targeted test command. The implementer follows the plan's steps with targeted tests after each, never edits RED tests and reports a test it considers wrong (→ special cases). Commit(s) `feat(<scope>): …`.

## 4. REFACTOR, end of GREEN, e2e
1. Refactor (implementer), targeted tests green; commit `refactor(…)` if anything changed.
2. End of GREEN: targeted tests + tests of the modules depending on the change + lint and typecheck of the whole project. Red → back to step 3. Create `implementation-notes.md` (`status: in-progress`) if missing.
3. `e2e: required` → `e2e-test-writer` with the `E2E-n` scenarios, the task's ACs, the public entry points from the contracts and the e2e standards; run them; a failure is diagnosed as implementation, test or environment. Commit `test(<scope>): add e2e tests for E2E-n`.
4. Timing NFRs → `test_commands.perf` sequentially, with the plan's budget and STOP rule (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/timing-tests.md`).

## 5. Review loop (skill `implementation-review`)
Rounds r = 1..3, `code-reviewer` ∥ `security-reviewer` (brief: task ID, round, base commit, full context pack, plan, standards, the existing report in rounds 2–3):
- both `approved` → step 5a;
- otherwise: new LOW → `TOOL add-low <notes> --id … --source … --location … --issue …`; open HIGH/MEDIUM → `implementer` (code) or `contract-test-writer` (tests, with isolation as in step 2), targeted tests, lint, typecheck; commit `fix(<scope>): address review findings (round r)`; next round;
- after round 3 with HIGH/MEDIUM open: `verdict: escalated`, the findings go to the notes' "Unresolved findings", continue to step 5a. No 4th round.

## 5a. The single full run
On committed code: `TOOL full-run --notes <notes> [--side NAME|all]`, in the background, reading only its summary. It runs `test_commands.full_<side>` (default `test_command` + lint + typecheck), logs to `.bykai/runs/`, reruns timeouts in unchanged files with `test_commands.rerun` and records the run. Without configured commands run them yourself and `TOOL test-run record`.
- Green → step 6.
- Failures caused by the task → `implementer` fixes (targeted), commit, a short re-review of that diff by both reviewers (no new round), step 5a again.
- Failures only in files the task did not change → special cases.

## 6. DoD (`quality-gate`)
Brief: task ID, the full context pack. It reuses the recorded full run when `TOOL test-run check` allows, builds the AC→test matrix, checks reviews and notes, reviews the diff against plan and rules and writes `dod-report.md`. `passed` → step 7; `failed` → special cases.

## 7. Delivery
1. Documentation the plan requires (README, AGENTS.md, ADR, standards), the SPEC's traceability matrix; long-lived documents changed by the task get **one** version bump and one "Change history" entry (`delivery-process` §4).
2. `TOOL deliver TASK-NNN --summary "<one sentence>" [--run RUN-…] [--status review]` — task `done` (`review` while a PR awaits merge), notes `final` and tidied, task index, run report rows; validates, refuses without DoD `passed` or with CRLF, prints the files to commit. Commit exactly those: `docs(<scope>): deliver TASK-NNN`.
3. Push and PR per `code-delivery` only when the human asks or `autonomy: high`.
4. Summary for the human in `communication_language`: what was done, tests (count, ACs covered, full runs with commits), review results (rounds, ratings, fixed findings), LOW findings, DoD result, deviations from the plan and — prominently — **every unresolved HIGH/MEDIUM finding** with location and recommendation.
