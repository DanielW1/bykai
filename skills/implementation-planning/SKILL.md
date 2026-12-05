---
name: implementation-planning
description: Preparing the implementation plan for a TASK-NNN — approach and architectural decisions, contracts (public API, types, errors) as the only input for the test agent, AC→test strategy, the TDD/e2e decision with rationale, test isolation rules, RED/GREEN/REFACTOR steps, files to change, migrations, risks and the task's Definition of Done. Use after task analysis, before implementation.
---

# Task implementation plan

## Preconditions
- `task.md` has status `analyzed` with a `go` / `go-with-conditions` recommendation (otherwise run `/bykai:analyze-task` first).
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

### Test strategy
A table AC/BR/NFR → level (unit/integration/e2e) → contract → description → test file. Every AC from `task.md` must appear in it. The TDD decision (`tdd` + `tdd_rationale`) and e2e according to `testing-strategy` §3–4.

### Test isolation
A JSON block `{"deny": [...], "allow": [...]}` with path globs relative to the repository root:
- `deny` — the implementation: usually the source directories of the modules the task touches (or all of `src/**`),
- `allow` — exceptions: contract/skeleton files, types, API schemas, test helpers.
The orchestrator copies this block to `.bykai/test-isolation.json` while tests are being written.

### Implementation steps
Numbered, small, each with verification. A typical TDD layout:
1. Contract skeletons (compile, methods throw `NotImplemented`).
2. RED — tests from the contracts (test agent).
3. GREEN — successive implementation steps, each naming the tests that should start passing.
4. REFACTOR.
5. E2E (if `e2e: required`).
6. Documentation.

### Files to change, Migrations and data, Risks and rollback
Concrete paths. Migrations: backward compatibility, rollback plan. "Not applicable" if none.

### Definition of Done
A `- [ ]` checklist **specific to the task**: key implementation requirements (e.g. "password hashed with argon2id", "endpoint returns 409 on duplicate", "list query uses the `idx_orders__customer_id` index", "operation idempotent on `request_id`"), NFRs to measure, required e2e. The general DoD from `code-delivery` applies automatically — do not copy it.

## After saving
1. Validate the plan with the script from `delivery-process`.
2. Self-review: does every AC have a test? are the contracts enough to write the tests? are the steps small? does the plan stay within the task's scope?
3. `task.md` → `status: planned`; plan `status: draft`. Ask the human for approval (`approved`), unless `autonomy: high` and size S.
