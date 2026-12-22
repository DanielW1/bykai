---
name: implementation-planning
description: Implementation plan for a TASK — approach, contracts for the test agent, AC→test strategy, TDD/e2e decision, test isolation, steps, risks, task DoD. Use after task analysis, before implementation.
---

# Task implementation plan

## Preconditions
- `task.md` has status `analyzed` with a `go` / `go-with-conditions` recommendation (otherwise run `/bykai:analyze-task` first) — **or** the task qualifies for a combined analysis + plan (the process map §4 (`delivery-process/references/process-map.md`): size S/M, known area, no permissions/authentication/personal data/money/data migration, no data impact). Then the planner writes the analysis as the plan's `## Analysis` section (`analysis: inline`), following `task-analysis` in condensed form, and no `analysis.md` is created.
- Read: `task.md`, `analysis.md`, the relevant parts of the SPEC, AGENTS.md, the `engineering-principles` and `testing-strategy` skills.

## Plan sections ([plan](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/plan.md) schema)

### Approach
Design decisions with alternatives and rationale; consistency with the layers and patterns identified in the analysis. A decision that is hard to reverse → an ADR as well.

### Project standards
A table of the documents that apply to the task (skill `standards-init`): `docs/architecture.md` + the standards whose `scope` matches the files in "Files to change" and the test files, with the 1–3 most important rules for this task. No standards → write "No project standards — bykai defaults apply" and suggest `/bykai:standards-init`.

### Contracts — the most important section
A contract is everything the test agent needs to know to write tests **without reading the implementation**:
- location of the contract/skeleton file (interface, type, signature, OpenAPI/JSON Schema),
- the exact signature: names, input/output types, return values,
- preconditions and postconditions, invariants,
- **error semantics**: which error/code/exception type in which situation,
- observable side effects (a write visible through another API, an emitted event, a port call),
- ports (dependency interfaces) that tests may replace with a fake — with their contract,
- for HTTP: method, path, headers, request/response body, status codes, error format,
- mapping: which ACs/BRs the contract implements.

A contract **does not contain** the algorithm, internal structures or private functions. The test of whether a contract is sufficient: "can complete tests be written from the contract and the ACs alone?".

**Test setup** (mandatory subsection `### Test setup`, unless `tdd: not-applicable`) — you have read the code, so you tell the test agent how a test enters the system, without the algorithm:
- **system under test** — how to construct it and pass dependencies (factory, container, app factory for HTTP),
- **dependencies** — which ports get which existing fakes/adapters (paths), and which fakes or builders the skeleton step adds,
- **data** — builders/fixtures, database setup (migrations, transaction per test, test containers),
- **context** — authentication, tenant, clock, configuration in tests,
- **reference test** — an existing test of an analogous feature to follow.
Missing test support (a fake for a new port, builder fields, test wiring of a new module) goes into step 1 (skeleton) and "Files to change".

### Test strategy
A table AC/BR/NFR → level (unit/integration/e2e) → contract → description → test file. Every AC from `task.md` must appear in it. The TDD decision (`tdd` + `tdd_rationale`) and e2e according to `testing-strategy` §3–4.

**Passing on skeleton** (mandatory subsection, a closed list): for each contract decide the stub — a neutral value of the declared type or a throw (`testing-strategy` §3) — and list exactly the new tests that will pass against the skeleton, each with the reason; "None" if all fail. For tests with a negative expectation (`null`, `[]`, absent, not called) describe the positive control in the test description.

**Timing NFRs** (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/timing-tests.md`): for each timing test — the NFR ID with its threshold, the number of samples N, p95 as the asserted statistic, the time budget of the perf run and the STOP rule.

### Test isolation
A JSON block `{"deny": [...], "allow": [...]}` with path globs relative to the repository root:
- `deny` — **every production file in "Files to change"** (new and modified — a modified file's current content reveals the change); a new directory may be denied as a whole,
- `allow` — the pure contract files among them (types, interfaces, API schemas — no logic) and the test support.
Everything else stays readable — the surroundings the tests build on (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-isolation.md`). The validator warns about a changed production file that is neither denied nor allowed. A broad `deny` such as `src/**` fits only a new code base.
The orchestrator copies this block to `.bykai/test-isolation.json` while tests are being written.

### Implementation steps
Numbered, small, each with verification. A typical TDD layout:
1. Contract skeletons and the test support from Test setup (compile; stubs return a neutral value or throw, matching "Passing on skeleton"; the existing full suite stays green).
2. RED — tests from the contracts (test agent).
3. GREEN — successive implementation steps, each naming the tests that should start passing.
4. REFACTOR.
5. E2E (if `e2e: required`).
6. Documentation.

### Increments (size L — mandatory; optional otherwise)
A large task is split **here, not into more tasks**. `## Increments` lists `### INC-n: <observable result>` in order; each increment:
- is a **vertical part of the outcome** — through every layer it needs (migration/SQL, server, API), never "all SQL first",
- names its ACs/BRs (every task AC in exactly one increment), the contracts it introduces or extends (K-n) and its files,
- runs its own skeleton → RED → GREEN → REFACTOR cycle and leaves the suite green when committed,
- typically: INC-1 the main path end to end (incl. the schema it needs), then rules, error paths, variants.
The review loop, the single full run and the DoD stay once per task, after the last increment.

### Files to change, Migrations and data, Risks and rollback
Concrete paths. Migrations: backward compatibility, rollback plan. "Not applicable" if none.

### Definition of Done
A `- [ ]` checklist **specific to the task**: key implementation requirements (e.g. "password hashed with argon2id", "endpoint returns 409 on duplicate", "list query uses the `idx_orders__customer_id` index", "operation idempotent on `request_id`"), NFRs to measure, required e2e. The general DoD from `code-delivery` applies automatically — do not copy it.

## After saving
1. Validate the plan with the script from `delivery-process`.
2. Self-review: does every AC have a test? are the contracts and Test setup enough to write the tests without the implementation? does `deny` cover every changed production file? is "Passing on skeleton" consistent with the stubs, and do negative expectations have a control? do timing NFRs have a budget and a STOP rule? are the steps small? does the plan stay within the task's scope? (There is no separate plan review — this self-check and the validator are the gate.)
3. Refer to code by file and symbol (`src/auth/login.ts` → `login()`), never by line number (`delivery-process` §4).
4. `task.md` → `status: planned`; plan `status: draft`. Ask the human for approval (`approved`), unless `autonomy: high` and size S.
