---
name: tdd-implementation
description: Orchestrates a task's implementation — skeletons, isolated contract tests (RED), GREEN, refactor, e2e, review loop, one full test run, DoD, delivery. Use for /bykai:implement or a task from docs/tasks/.
---

# TDD implementation — orchestration

The main thread (you) is the **orchestrator**: you do not write tests or logic yourself, you drive the loop, delegating to agents and enforcing the gates. Exceptions: the **mechanical skeleton** (step 1) and `tdd: not-applicable` tasks of size S, which you may implement yourself, still finishing with the review loop and DoD verification.

**Helper script** — use it instead of hand-made awk/sed/python edits (it keeps line endings, never introduces CRLF):
`TOOL = python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/bykai_tool.py` (on Windows `python` or `py -3`). Subcommands used below: `isolation-on/off`, `context-pack`, `lf-check`, `full-run`, `test-run record/check`, `add-low`, `resolve-finding`, `approve`, `run-log`, `deliver`.

**Before every commit** (skeleton, RED, GREEN, refactor, fixes): `TOOL lf-check --staged --fix` — agents writing through other tools can produce CRLF files; the check reads the bytes of the staged files and respects `.gitattributes`.

**Test runs** follow `${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`: agents run **targeted** tests while working; the **full suite** runs **once**, after the review loop (step 5a) — not before the task, not at the end of GREEN, not per fix round — and it is recorded with its commit.

## 0. Preconditions (check them; stop if not met)
- `plan.md` has `status: approved` (or explicit approval from the human in this conversation).
- Dependencies in `depends_on` have status `done`.
- Clean working tree (untracked documents of other tasks prepared in parallel — see `delivery-pipeline` — are allowed); branch according to `code-delivery` (create it if needed).
- **No baseline run.** The full suite is not run before the task starts. Pre-existing failures surface in the single full run and are handled there (step 5a).
- **Context packs:** `TOOL context-pack TASK-NNN --for full` and `--for red` (`.bykai/context/`). Agents get the pack path in the brief and read it instead of the whole SPEC/db-plan/plan; they open a source document only for what the pack lacks. Regenerate the packs when the plan's Contracts change.
- `task.md` → `status: in-progress`.

**Increments.** If the plan has `## Increments` (size L), run steps 1–4 **once per increment, in order** — skeleton, RED (the test agent gets only that increment's ACs and contracts), GREEN, REFACTOR, end-of-increment checks (targeted + dependent tests, lint, typecheck) and commits; the next increment starts from green. Steps 5–7 (review loop, the single full run, DoD, delivery) run once, after the last increment. Record each finished increment in `implementation-notes.md` → Summary.

## 1. Contract skeletons
Create the files from the plan's "Contracts" section, plus the test support listed in **Test setup** as "added in the skeleton step" (fakes of new ports, builder fields, test wiring of the new module): types, interfaces, signatures, API schemas, with **stub bodies** (`testing-strategy` §3): a neutral value of the declared type (`[]`, `null`, `0`, empty object) or a throw (`NotImplemented` or equivalent), exactly as the plan's "Passing on skeleton" list assumes.
- **Who:** when the skeleton is mechanical (copying signatures and types from the contracts) do it yourself — no agent needed. When it needs design decisions (wiring into existing modules, generics, framework registration), delegate it to `implementer` with the plan's step 1 only.
- **Rule:** the skeleton only adds new symbols / stubs new paths; it must not change existing behaviour. **The skeleton commit must not break the existing full suite.** If a stub replaces or wraps existing code, keep the old behaviour behind it.
- **Verify:** compile/typecheck + targeted tests of the touched modules (not the full suite).
- Commit: `chore(<scope>): add contract skeletons` (or combine with the test commit).

With `tdd: not-applicable` → go to step 3 (implementation), then 5 (review) and 6 (DoD).

## 2. RED — tests from contracts (agent `contract-test-writer`)
1. `TOOL isolation-on <plan.md>` (writes `.bykai/test-isolation.json` with the task ID, makes sure `.bykai/` is gitignored).
2. Invoke `contract-test-writer` with a brief containing **only**: the **red context pack** path, the paths of the contract files, the standards from the plan's "Project standards" section (especially test standards), the targeted test command. The pack carries the plan's Test setup (system under test, fakes, data, context, reference test). Do **not** pass the implementation, the approach or the implementation steps.
3. When it finishes: `TOOL isolation-off`.
4. **Verify RED** (targeted run of the new tests):
   - nothing fails because of syntax/import/configuration errors,
   - the new tests that **pass** on the skeleton are **exactly** the plan's "Passing on skeleton" list — an unexpected pass means a vacuous test (or a stub doing real work) → back to `contract-test-writer`; an expected pass that fails is fine only if the plan is corrected,
   - every AC in the strategy has a test (grep for `AC-`),
   - negative assertions have a positive control in the same test (spot-check).
5. If the agent reported gaps in the contracts or Test setup → complete the plan (Contracts section, an entry in the plan), regenerate the packs and repeat step 2 for the missing tests.
6. Commit: `test(<scope>): add contract tests for TASK-NNN [RED]`.

## 3. GREEN — implementation (agent `implementer`)
1. Invoke `implementer` with: the full context pack, the plan path (all of it), the analysis (or the plan's inline Analysis), the list of standards from the plan, the list of tests to turn green, the targeted and full test commands.
2. Rules for the implementer (in its definition): minimal code to pass the tests, plan steps in order, **targeted tests after each step**, **no modifying the tests** from the RED phase, compliance with `engineering-principles`.
3. If the implementer reports that a test is wrong: assess the report against the SPEC and the contract.
   - test inconsistent with the SPEC/contract → `contract-test-writer` fixes the test (again with isolation),
   - test consistent, contract insufficient/wrong → update the plan (Contracts), then the tests, then the code,
   - SPEC unclear/wrong → `task.md: blocked`, a question for the human. Stop.
4. Commit(s): `feat(<scope>): ... ` with `Refs: TASK-NNN`.

## 4. REFACTOR, end of GREEN and E2E
1. Refactor (implementer) without changing behaviour; targeted tests green. Commit `refactor(...)` if there were changes.
2. **End of GREEN (no full run):** on the committed code run the targeted tests plus the tests of the modules that depend on the changed code, and lint + typecheck of the whole project. Red → back to GREEN. Create `implementation-notes.md` (schema `implementation-notes`, `status: in-progress`) if it does not exist.
3. If `e2e: required`: invoke `e2e-test-writer` with the `E2E-n` scenarios, the task's ACs, the public entry points (from the contracts) and the e2e standards. Run the e2e tests. Failure → diagnosis: implementation bug (implementer) vs. test bug (e2e-test-writer) vs. environment.
4. Timing tests (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/timing-tests.md`): run `test_commands.perf` sequentially if the task has timing NFRs; apply the plan's budget and STOP rule.
5. Commit: `test(<scope>): add e2e tests for E2E-n`.

## 5. Code review and security review (skill `implementation-review`)
Precondition: the end-of-GREEN checks (step 4.2) are green.
1. **Round r = 1..3:** invoke `code-reviewer` and `security-reviewer` **in parallel** (brief: task ID, round, base commit, full context pack, `plan.md`, standards from the plan, existing report in rounds 2–3). They write `review-code.md` and `review-security.md`.
2. Both verdicts `approved` → step 5a.
3. Otherwise:
   - every new **LOW** finding → `TOOL add-low <implementation-notes.md> --id … --source … --location … --issue …` and status `noted` in the report,
   - open **HIGH/MEDIUM** findings → `implementer` (code) or `contract-test-writer` (tests; test isolation active as in step 2); targeted tests while fixing; the implementer still must not weaken tests,
   - commit `fix(<scope>): address review findings (round r)` with `Refs: TASK-NNN` (targeted tests, lint and typecheck green — no full run),
   - next round (reviewers verify fixes and review the new diff).
4. **After round 3** with HIGH/MEDIUM still open: the reports carry `verdict: escalated`; copy the findings to "Unresolved findings" in `implementation-notes.md` and continue to step 5a. Do not start a 4th round.

## 5a. The single full run
After the review loop (approved or escalated), on the committed code: `TOOL full-run --notes <implementation-notes.md> [--side NAME|all]` — runs the configured full-run commands (`test_commands.full_<side>`, default: `test_command` + lint + typecheck), writes logs to `.bykai/runs/`, applies the machine-load rule itself (timeouts only in files the task did not change → rerun with `test_commands.rerun`, both results recorded) and records the run (`test-run record`). Run it in the background and read only its summary. Without full-run commands in the configuration run the commands yourself and `TOOL test-run record`.
- Green → step 6 (`quality-gate` reuses this run).
- Timeouts only in unchanged files → the machine-load rerun (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`) — done by `full-run` when `test_commands.rerun` is set.
- Other failures only in files the task did not change → check whether they are **pre-existing** (test run policy: run those files on the task's base commit); pre-existing → record them in `implementation-notes.md` ("Follow-up proposals"), do not fix them in this task, report them — they keep the DoD from passing unless the human accepts them.
- Failures caused by the task → `implementer` fixes them (targeted tests), commit, a **short re-review of that fix** by both reviewers (no new round count), then this step again.

## 6. DoD verification (agent `quality-gate`)
1. Invoke `quality-gate` with the task ID and the full context pack. It reuses the last recorded full run when `TOOL test-run check` says only documentation changed since; otherwise it runs the full suite itself. It builds the AC→test matrix, checks the review reports and implementation notes, reviews the diff against the plan and the rules, assesses the general DoD + task DoD and writes `dod-report.md`.
2. `result: failed` because of tests/implementation/documentation → go back to the relevant step with the "Required actions" list (at most 3 DoD iterations; code changes after the review loop get a short re-review of that diff by both reviewers, without starting a new round count, and step 5a again). `result: failed` only because of **unresolved review findings** → do not loop; go to step 7 and report them to the human, who may accept them (status `accepted` + reason in the notes, then `/bykai:dod` again) or ask for more work. An unresolved finding fixed later → `TOOL resolve-finding <implementation-notes.md> --text-match "<unique text>" --by <fix commit>` (moves it to Decisions with the commit).
3. `result: passed` → step 7.

## 7. Delivery
1. Documentation: README/AGENTS.md/ADR/standards if the plan requires it; complete the traceability matrix in the SPEC. **Version bumps once, here:** long-lived documents changed by the task (db-plan, contract documents, standards) get one `version` bump and one "Change history" entry for the whole task (`delivery-process` §4).
2. **Close the task with one command** (only with DoD `passed` — the tool refuses otherwise): `TOOL deliver TASK-NNN --summary "<one sentence>" [--run RUN-…] [--status review]`. It sets `task.md` → `done` (`review` while a PR awaits merge), `implementation-notes.md` → `final` with template placeholders removed and empty sections set to "None", the status in `docs/tasks/README.md`, the run report's Tasks row and a Stage log row; validates the documents, refuses CRLF in changed files and prints the files to commit. Warnings about unresolved findings go into the summary for the human. Commit exactly the printed files: `docs(<scope>): deliver TASK-NNN`.
3. Push and PR according to `code-delivery` (only if the human asks for it or `autonomy: high`). PR description from the template, with the review and DoD results.
4. **Summary for the human** (in the configured `communication_language`): what was done, tests (count, ACs covered, full runs with their commits), review results (rounds, ratings, fixed findings), LOW findings recorded, DoD result, deviations from the plan and — prominently — **every unresolved HIGH/MEDIUM finding** with location and recommendation.

## Loop rules
- Record every deviation from the plan in `implementation-notes.md` ("Deviations from plan") with the reason.
- Do not expand the scope. Problems found outside the task → propose a new TASK.
- Never disable or "loosen" a test to get a green result.
- Stage files explicitly by path when committing (another task's documents may be prepared in parallel in the working tree).
