# Definition of Done — general part

Applies to every task. Mark items not relevant to the task kind (e.g. tests for `docs`) as `n/a` with a justification.

## Functionality
- [ ] All AC listed in `task.md` are implemented and each has at least one passing test (or an accepted manual verification)
- [ ] Business rules (BR) and NFRs relevant to the task are met and verified
- [ ] Edge cases and errors from the SPEC handled as specified
- [ ] All criteria from the "Definition of Done" section in `plan.md` met

## Tests
- [ ] Tests written from contracts/specification by the test agent; the implementer did not change tests (or the changes were approved and described)
- [ ] With `tdd: required` — tests were written before the implementation (RED phase confirmed)
- [ ] With `e2e: required` — e2e tests for the SPEC scenarios exist and pass
- [ ] The project's full test suite passes (not just the new tests)
- [ ] No `skip`/`only`/disabled tests; no flaky tests
- [ ] Coverage of changed domain code ≥ the project threshold

## Review
- [ ] Code review and security review performed (`review-code.md`, `review-security.md`), at most 3 rounds
- [ ] No open HIGH/MEDIUM findings — or each remaining one explicitly accepted by the human (status `accepted`, reason in `implementation-notes.md`)
- [ ] LOW findings recorded in `implementation-notes.md`

## Code quality
- [ ] Lint, formatter and typecheck without errors
- [ ] Build passes
- [ ] Conforms to the project standards from the plan's "Project standards" section (`docs/architecture.md`, `docs/standards/*`) and to `engineering-principles`
- [ ] A new pattern meant to apply going forward is described in the relevant standard
- [ ] No commented-out code, debug prints, or TODOs without a task ID
- [ ] No secrets or sensitive data in code, logs or tests

## Data and deployment
- [ ] Schema changes via migrations; migrations reversible or with a described rollback plan
- [ ] New configuration documented (`.env.example`, README)

## Documentation and delivery
- [ ] README / AGENTS.md / ADRs updated if commands, architecture or conventions changed
- [ ] Status in `task.md` updated; the traceability matrix in the SPEC updated with the TASK
- [ ] Commits in Conventional Commits format with `Refs: TASK-NNN`
- [ ] PR described per the template, with the DoD result
