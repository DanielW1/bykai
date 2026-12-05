---
name: testing-strategy
description: The bykai testing strategy — when to use TDD and when not; tests derived from the specification and contracts (not from code); isolating the test-writing agent from the implementation; test levels (unit, integration, e2e) and when e2e is mandatory; naming conventions and AC traceability in tests. Use when planning tests, writing tests, deciding on TDD/e2e and assessing test quality.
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

TDD cycle: **RED** (the test fails for the right reason — an assertion, not a compile/import error) → **GREEN** (minimal code) → **REFACTOR** (no behaviour change, tests green).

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
- Forbidden: tests without assertions, assertions on `toString`/snapshots of internal structures, `skip`/`only` in delivered code, "adjusting" expectations to match the implementation's output.

## 6. AC → test matrix

The plan's test strategy contains an AC/BR/NFR → level → contract → test file table. `quality-gate` verifies it by grepping for the identifiers in the test directories. An AC without a test = DoD not met (unless the plan justifies manual verification and the human has accepted it).
