---
type: plan
task: TASK-001
spec: SPEC-001
status: draft            # draft | approved
tdd: required            # required | recommended | not-applicable
tdd_rationale: <why TDD is / is not justified>
e2e: not-required        # required | not-required
analysis: separate       # separate (analysis.md) | inline (## Analysis below — small, low-risk tasks only)
base_commit: <sha>       # optional: HEAD when the plan was written (prefetched/provisional plans; used by plan-drift)
---

# Implementation plan TASK-001

## Analysis
<Only with `analysis: inline` — otherwise delete this section. Condensed task analysis (skill task-analysis): requirements understood, code context and the pattern to follow, impact, edge cases, risks, questions. End with a line `**Recommendation:** go` or `go-with-conditions`.>

## Goal and scope
<Briefly; reference to task.md and analysis.md.>

## Approach
<Design and architecture decisions, alternatives and the reason for the choice. References to ADRs and engineering-principles rules.>

## Project standards
<Standards documents that apply to this task — selected by the scope of the changed files; passed in the brief to the test and implementation agents. If the project has none: "No project standards — bykai defaults apply".>
| Document | Scope | Key rules for the task |
|----------|-------|------------------------|
| docs/architecture.md | `**` | <...> |
| docs/standards/<slug>.md | `<glob>` | <...> |

## Contracts
<The only source of knowledge for the test-writing agent. Public interfaces that will be created or changed: function/method signatures, input/output types, endpoints (method, path, request, response, error codes), events, preconditions/postconditions, error semantics, externally observable side effects. NO internal implementation details.>

### K-1: <contract name>
- **Location:** `src/.../file.ts` (contract/skeleton file)
- **Signature:**
  ```
  <signature / schema>
  ```
- **Preconditions:** <...>
- **Postconditions:** <...>
- **Errors:** <error type → when>
- **Implements:** AC-001.1, BR-001

### Test setup
<How a test enters the system — written by the planner, who has read the code, so the test agent never has to. NO algorithm, only the surroundings.>
- **System under test:** <how to construct it and pass dependencies — factory, container, `createTestApp()`, constructor>
- **Dependencies:** <ports → existing fakes/adapters to use (path); fakes or builders to add in the skeleton step (path)>
- **Data:** <builders/fixtures/factories (path); database setup — migrations, transaction per test, test containers; seed>
- **Context:** <authentication/tenant/clock/config in tests — helper and path; "Not applicable">
- **Reference test:** <an existing test of an analogous feature to follow (path), or "None — first test of its kind">

## Test strategy
| AC / BR / NFR | Level (unit/integration/e2e) | Contract | Test description | Test file |
|---------------|------------------------------|----------|------------------|-----------|
| AC-001.1 | unit | K-1 | | |

### Passing on skeleton
<Closed list of new tests that are expected to PASS against the contract skeletons (stubs returning a neutral value such as `[]`/`null`/`0`), each with the reason — e.g. "lists_nothing_for_new_user [AC-003.2] — stub returns []". Every other new test must FAIL on the skeleton. "None" if every new test fails.>
- None

## Test isolation
<`deny` = every production file in "Files to change" (the implementation being written or changed); `allow` = the pure contract files among them (types, interfaces, API schemas — no logic) and the test support added in the skeleton. The rest of the code base stays readable: it is the surroundings the tests build on, not the implementation under test.>
```json
{ "deny": ["src/<module>/<file-being-changed>.ts", "src/<module>/<new-dir>/**"], "allow": ["src/<module>/<new-dir>/<name>.contract.ts"] }
```

## Implementation steps
1. **Contract skeletons** — <files>; they compile; stubs return a neutral value or throw (see "Passing on skeleton").
2. **RED** — tests from contracts (contract-test-writer).
3. **GREEN** — <implementation step> — tests passing: <...>
4. **REFACTOR** — <what to clean up>
5. **E2E** — <if applicable>
6. **Documentation** — <README/AGENTS.md/ADR, if applicable>

## Increments
<Mandatory for a size L task, optional otherwise — delete the section if not used. Vertical parts of the outcome, in order; every task AC in exactly one increment.>

### INC-1: <observable result, e.g. "lockout after 5 failures, end to end">
- **ACs:** AC-001.1, AC-002.1
- **Contracts:** K-1, K-2
- **Files:** <migration, server, API files of this increment>
- **Done when:** <tests of these ACs green, suite green, committed>

## Files to change
| File | Change | Step |
|------|--------|------|

## Migrations and data
<Migrations, seed, backward compatibility, rollback plan. "Not applicable" if none.>

## Risks and rollback
<What can go wrong, how to roll back (rollback, feature flag).>

## Definition of Done
<The general DoD (code-delivery skill) always applies. Only task-specific criteria go here — key implementation requirements the reviewer must check.>
- [ ] All ACs in the "Test strategy" section have passing tests
- [ ] <key implementation requirement, e.g. "passwords hashed with argon2id">
- [ ] <NFR, e.g. "the query uses the idx_... index">
