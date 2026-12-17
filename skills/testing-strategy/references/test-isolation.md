# Isolating the test-writing agent

Part of skill `testing-strategy` (§2). Read by the test agents' orchestrator and by anyone setting up or reviewing test isolation.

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
