# Isolating the test-writing agent

Part of skill `testing-strategy` (§2). Read by the test agents' orchestrator and by anyone setting up or reviewing test isolation.

**The boundary is the implementation under test, not the code base.** A good test needs the surroundings: how to construct the system under test, which fakes and builders exist, how the database and authentication are set up in tests, existing domain types. It must not know **how** the behaviour it checks will be (or is) implemented — otherwise it mirrors the code instead of the SPEC.

The `contract-test-writer` agent (and `e2e-test-writer`):

| May read | May not read |
|----------|--------------|
| SPEC (AC, BR, NFR, edge cases, glossary) | the production files the task creates or changes (plan "Files to change"), except pure contract files |
| `task.md`, plan sections: Contracts (with **Test setup**), Test strategy, Test isolation | plan sections: Approach, Implementation steps, Files to change |
| contract files (types, interfaces, API schemas — no logic) | git history and diffs of the task's implementation |
| the rest of the code base, read-only: existing modules, entities, ports, adapters, composition root / app factory, migrations | |
| tests, helpers, fakes, builders, fixtures, test configuration (incl. the test support added in the skeleton step), AGENTS.md, `docs/architecture.md`, `docs/standards/*` | |

## How the planner makes tests writable without the implementation
1. **Contracts** — signatures, error semantics, side effects, ports (skill `implementation-planning`).
2. **Test setup** (subsection of Contracts) — the planner, who has read the code, writes how a test enters the system: how to build the system under test and pass dependencies, which fakes/builders exist and which are added, database and data setup, authentication/clock/config in tests, and a reference test to follow. No algorithm.
3. **Test support in the skeleton** — the skeleton step (skill `tdd-implementation` step 1) adds the missing fakes of new ports, builder fields and the test wiring of the new module, so the test agent finds them ready.
4. **Isolation list** — `deny` = every production file in "Files to change"; `allow` = the pure contract files among them and the test support. The validator warns when a changed production file is neither denied nor allowed. A broad `deny` (e.g. `src/**`) is still allowed for a new code base, where there is nothing to read anyway.

A file the task modifies stays denied even before the change: its current content shows where and how the change will land. What the tests need from it (signatures, existing behaviour relied on) goes into the contract.

## Enforcement
1. **Order** — tests are written *before* the implementation (RED phase), so there is nothing to peek at.
2. **The `.bykai/test-isolation.json` lock** — the orchestrator copies the plan's "Test isolation" lists to the file; the plugin's hook blocks reads of denied paths while the file exists, also for later test fixes when the implementation exists. After the test phase the orchestrator deletes the file.
3. **Brief** — the orchestrator passes the red context pack (contracts with Test setup, strategy, isolation), never the approach or the steps.
4. **Four-eyes principle** — the `implementer` does not modify tests. If it considers a test wrong, it reports this with a justification referring to the SPEC/contract; the orchestrator decides and `contract-test-writer` makes the fix.

If the contract or the Test setup is insufficient (e.g. missing error semantics, no way to construct the system under test), the test agent **does not guess and does not read the implementation**: it reports the gap and the planner completes the plan.
