---
name: testing-strategy
description: bykai testing rules — tests from spec and contracts, test-agent isolation, when TDD and e2e, test quality and RED rules, test run policy, timing tests. Use when planning, writing or assessing tests.
---

# Testing strategy

The principles below are technology-agnostic. Frameworks, test locations, fixtures and conventions are defined by the project standards (`docs/standards/*`, skill `standards-init`) — the test agent always reads them.

## 1. Tests follow from the specification, not from the code

- The sources of test cases are: **acceptance criteria (AC)**, **business rules (BR)**, **non-functional requirements (NFR)** and **edge cases** from the SPEC, plus the **contracts** (the plan's "Contracts" section).
- A test checks **observable behaviour through the public contract**: input → output / externally visible state / event / error. It does not check private methods, the order of internal calls or the implementation's data structures.
- Mocks only at system boundaries (ports: database, HTTP, clock, randomness, queues). Prefer in-memory fakes implementing the port over mocks with call expectations.
- Every test states what it verifies (`[AC-001.2]`, `covers: SPEC-001/BR-003`).

## 2. Isolating the test-writing agent

The test agents (`contract-test-writer`, `e2e-test-writer`) never see the **implementation under test** — the production files the task creates or changes, the plan's approach and steps, their git history. They do see the surroundings: the SPEC, the plan's Contracts (with **Test setup** — how to build the system under test, fakes, data, context, a reference test), Test strategy and Test isolation, contract files, the rest of the code base read-only, test support and standards. Enforced by the order (tests before code), the `.bykai/test-isolation.json` lock with the plugin hook, the brief, and the four-eyes rule: the `implementer` never edits tests, it reports a suspected wrong test and `contract-test-writer` fixes it. An insufficient contract is reported, never guessed. Full rules: [references/test-isolation.md](references/test-isolation.md).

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

While working: **targeted tests only** (`test_commands.targeted`). End of GREEN: targeted tests + tests of dependent modules + project-wide lint and typecheck. **The full suite runs once per task, after the review loop**, recorded with its commit SHA and reused by the DoD. Pre-existing failures, machine-load (timeout) reruns and reuse rules: [references/test-run-policy.md](references/test-run-policy.md).

## 8. Timing tests for NFRs

Separate sequential run (`test_commands.perf`), p95 against the SPEC threshold, no retries, a budget and a STOP rule in the plan: [references/timing-tests.md](references/timing-tests.md).
