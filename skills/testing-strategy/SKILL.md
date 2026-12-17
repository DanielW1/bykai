---
name: testing-strategy
description: The bykai testing strategy — when to use TDD and when not; tests derived from the specification and contracts (not from code); isolating the test-writing agent from the implementation; test levels (unit, integration, e2e) and when e2e is mandatory; naming conventions and AC traceability in tests; skeleton stubs and RED quality; the test run policy (targeted vs full runs, reuse of a recorded full run, machine-load reruns); timing tests for NFRs. Use when planning tests, writing tests, deciding on TDD/e2e and assessing test quality.
---

# Testing strategy

The principles below are technology-agnostic. Frameworks, test locations, fixtures and conventions are defined by the project standards (`docs/standards/*`, skill `standards-init`) — the test agent always reads them.

## 1. Tests follow from the specification, not from the code

- The sources of test cases are: **acceptance criteria (AC)**, **business rules (BR)**, **non-functional requirements (NFR)** and **edge cases** from the SPEC, plus the **contracts** (the plan's "Contracts" section).
- A test checks **observable behaviour through the public contract**: input → output / externally visible state / event / error. It does not check private methods, the order of internal calls or the implementation's data structures.
- Mocks only at system boundaries (ports: database, HTTP, clock, randomness, queues). Prefer in-memory fakes implementing the port over mocks with call expectations.
- Every test states what it verifies (`[AC-001.2]`, `covers: SPEC-001/BR-003`).

## 2. Isolating the test-writing agent

The `contract-test-writer` agent (and `e2e-test-writer`) **knows only the contracts**:

| May read | May not read |
|----------|--------------|
| SPEC (AC, BR, NFR, edge cases, glossary) | implementation files (`src/**` except contracts) |
| `task.md`, plan sections: Contracts, Test strategy, Test isolation | plan sections: Approach, Implementation steps, Files to change |
| contract/skeleton files listed in the plan (signatures, types, schemas) | git history of implementation changes |
| existing helpers, fixtures, test configuration, AGENTS.md, `docs/architecture.md`, `docs/standards/*` | |

Enforcement:
1. **Order** — tests are written *before* the implementation (RED phase), so there is nothing to peek at.
2. **The `.bykai/test-isolation.json` lock** — the orchestrator (skill `tdd-implementation`) creates the file with the `deny`/`allow` lists from the plan's "Test isolation" section; the plugin's hook blocks reads of forbidden paths while the file exists. After the test phase the orchestrator deletes the file.
3. **Brief** — the orchestrator passes the agent only the allowed paths.
4. **Four-eyes principle** — the `implementer` does not modify tests. If it considers a test wrong, it reports this with a justification referring to the SPEC/contract; the orchestrator decides and `contract-test-writer` makes the fix.

If a contract is insufficient to write a test (e.g. missing error semantics), the test agent **does not guess**: it reports the gap and the planner completes the contract.

## 3. When to use TDD

| TDD required (`required`) | TDD recommended (`recommended`) | No TDD (`not-applicable`) |
|---------------------------|---------------------------------|---------------------------|
| domain logic and business rules | infrastructure adapters (integration tests against the port contract) | documentation, README, comments |
| calculations, validations, data transformations | UI components with logic (state, conditions) | configuration, CI, dependency changes |
| public APIs (HTTP, library, CLI) | data migrations with transformation | purely visual changes (styles, layout) |
| bug fixes (reproducing test first) | refactoring without safety-net tests (characterization tests first) | scaffolding, generated code, spikes (throwaway code) |
| permissions and security | | renames/text changes without logic |

Rule: if a change contains a **decision** (an if/calculation/rule) that can be phrased as an AC — TDD. `not-applicable` requires a one-sentence justification in the plan's `tdd_rationale`. No TDD does not exempt you from running the existing tests and the linter.

TDD cycle: **RED** (the test fails for the right reason — an assertion or a stub, not a compile/import error) → **GREEN** (minimal code) → **REFACTOR** (no behaviour change, tests green).

**Skeleton stubs.** A contract skeleton compiles and its bodies are stubs: they either **return a neutral value** of the declared type (`[]`, `null`/`None`, `0`, `false`, an empty object) or **throw** (`NotImplemented` or the language's equivalent). A neutral stub can make some new tests pass on the skeleton (e.g. "returns an empty list for a new user"); the plan lists them in a closed list "Passing on skeleton" (§5). A skeleton only adds new symbols or stubs new code paths — it must not change the behaviour of existing code, so **the skeleton commit never breaks the existing full test suite**.

## 4. Test levels

| Level | What it tests | Share | Who writes it |
|-------|---------------|-------|---------------|
| **unit** | domain and use cases through the module's public API, ports replaced with fakes | the majority | contract-test-writer |
| **integration** | adapter + real dependency (database in a container/testcontainers, HTTP stub), API contracts | every adapter and endpoint | contract-test-writer |
| **e2e** | a full user path through the running system (UI/API), black box | key paths | e2e-test-writer |

### E2E is mandatory (`e2e: required`) when at least one condition holds:
- the feature implements a **critical user path** (sign-up, login, purchase/payment, the product's main flow),
- the flow crosses **≥ 2 modules or layers** with integration (UI → API → database → external service),
- it concerns **money, permissions, security or data loss**,
- the SPEC has priority `Must` and defines scenarios in the "End-to-end scenarios" section.

E2E tests are written from the specification's `E2E-n` scenarios, cover the happy path + the most important error paths, are deterministic (controlled test data, no order dependence, no `sleep` — wait for conditions) and independent of each other.

## 5. Test quality

- **Arrange–Act–Assert** structure (Given–When–Then), one reason to fail per test.
- The test name describes behaviour in the domain language: `rejects_order_when_out_of_stock`.
- Deterministic tests: controlled time (fake clock), seeded randomness, no network in unit tests.
- Fast tests: unit < 100 ms each; heavy resources only in integration/e2e.
- Parameterized tests for case tables (boundary values from BRs).
- Coverage is a signal, not a goal: **100% AC coverage** is required (every AC has a test), plus the project's configured line-coverage threshold for changed domain code.
- **RED is meaningful.** Every new test **fails on the skeleton** or is on the plan's closed list "Passing on skeleton" — no other test may pass before the implementation exists.
- **Negative assertions need a control.** Every negative assertion (result is `null`, `[]`, empty, absent, not called, no event) has, **in the same test**, a positive control proving the setup could have produced the opposite (e.g. the same query for another user returns the item; the fake records calls at all). Without it the test passes vacuously on a stub.
- Forbidden: tests without assertions, assertions on `toString`/snapshots of internal structures, `skip`/`only` in delivered code, "adjusting" expectations to match the implementation's output.

## 6. AC → test matrix

The plan's test strategy contains an AC/BR/NFR → level → contract → test file table. `quality-gate` verifies it by grepping for the identifiers in the test directories. An AC without a test = DoD not met (unless the plan justifies manual verification and the human has accepted it).

## 7. Test run policy

Running the whole suite after every edit is the biggest waste of time in a task. Commands come from the bykai configuration: `test_command` (full suite), `test_commands.targeted` (selected files; `{files}` is replaced by the paths), `test_commands.perf` (timing tests, §8).

- **During work** (skeleton, RED, GREEN steps, REFACTOR, single fixes) agents run **only the targeted tests**: the new/changed test files and the test files of the changed modules. No `test_commands.targeted` configured → derive it from `test_command` plus file paths if the runner accepts them, else use the closest filter the runner offers.
- **End of GREEN** (before the review loop) — **no full run**: targeted tests **plus the tests of the modules that depend on the changed code** (modules importing what changed), and **lint + typecheck of the whole project** (the typecheck catches most cross-module breakage cheaply).
- **Review-fix rounds** — targeted tests only.
- **The full suite runs once per task: after the review loop ends**, before the DoD (after the last fix round, or right after round 1 if it approved). Never before a task starts (no baseline run). A failure there → fix, a short re-review of that fix by both reviewers (no new round), and the full run again.
- **Record every full run** with the commit it ran on: `bykai_tool.py test-run record --result passed|failed --command "<cmd>" --summary "<counts>" --notes <implementation-notes.md>` (row in "Test runs" + `.bykai/last-full-run.json`). Commit first — a run on uncommitted code changes is recorded as not reusable.
- **Reuse as evidence.** `quality-gate` does not rerun the full suite if `bykai_tool.py test-run check` reports the last passing run reusable: only documentation changed since its commit. The DoD requirement "the project's full test suite passes" is unchanged — only how the evidence is delivered changes. Any code change since that commit → a new full run.
- **Pre-existing failures.** With no baseline run, a failure found in the full run may predate the task. If it is only in test files the task did not change (and is not a timeout, see below), run those files on the task's base commit (e.g. a temporary `git worktree add .bykai/base <base-sha>`). Failing there too → pre-existing: record it as a follow-up, do not fix it in the task, report it; it keeps the DoD from passing unless the human accepts it. Passing there → the task caused it → fix it.
- **Machine load.** If a full run fails **only** in test files the task did not change, and only because of **timeouts**, rerun just those files with fewer workers (e.g. `--maxWorkers=2`, `-n 2`, `--workers=1`) and report **both** results. Passing on the rerun → record the run as passed with the note "timeout rerun: <files>, <workers>"; failing again → a real failure. Never rerun failures that are not timeouts, and never rerun files the task changed.

## 8. Timing tests for NFRs

For NFRs with a time limit (latency, throughput, duration):
- **Separate run.** Timing tests are tagged (e.g. `perf`) and excluded from the normal suite; they run **sequentially** (one worker, no parallel load) via `test_commands.perf`, on the full-suite moments of §7 when the task touches the measured path, and in the DoD.
- **Measure, then assert.** Warm up, take N samples (N in the plan), report **p95** (and min/median/max) in the test output; assert p95 against the **threshold from the SPEC NFR** — never a threshold invented in the test.
- **No retries.** Timing tests are never retried or marked flaky-tolerant; a miss is a result.
- **Budget and STOP rule in the plan.** The plan's test strategy states for each timing test: the threshold (NFR ID), N, the time budget of the perf run, and the STOP rule — e.g. "p95 above the threshold after the GREEN implementation → stop optimising, report the measurement and the suspected cause to the orchestrator (task `blocked` or a follow-up), do not loosen the threshold". Exceeding the run budget is treated the same way.
