---
description: Run one task end-to-end — analysis, plan, implementation (TDD), code and security review, DoD — in step, gated or auto mode
argument-hint: "<TASK-NNN> [--mode step|gated|auto] [--pr] [--resume RUN-…] [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Deliver a single task end-to-end. Arguments: $ARGUMENTS

1. Load skill `bykai:delivery-pipeline` and follow it with scope **task**. Parse the arguments: the task ID (required — if missing, list runnable tasks from `docs/tasks/README.md` and stop), `--mode` (default: `run_mode` from the bykai configuration, else `gated`), `--pr`, `--resume`.
2. Check preconditions: the task exists, its `depends_on` are `done`, its SPEC is `approved`, the working tree is clean. No test run before the task (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`). Report and stop if not.
3. Create or resume the run report in `docs/runs/`.
4. Run the stages, skipping those already completed according to the artifacts:
   1. **Analysis** — agent `task-analyst` (skill `bykai:task-analysis`). **Skipped** when the task qualifies for a combined analysis + plan (the process map §4 (`delivery-process/references/process-map.md`): size S/M, known area, no permissions/authentication/personal data/money/data migration, no stored-data change) — then stage 2 does both with `analysis: inline`. Size L and security- or data-sensitive tasks always get a separate analysis.
   2. **Plan** — agent `implementation-planner` (no separate plan review — reviews apply to code); approval per mode. Then generate the context packs (`bykai_tool.py context-pack TASK-NNN --for full|red`).
   3. **Implementation** — skill `bykai:tdd-implementation` steps 1–4 (contract skeletons, RED with test isolation, GREEN, REFACTOR, e2e).
   4. **Review** — skill `bykai:implementation-review` (code ∥ security, max 3 rounds).
   5. **DoD** — agent `quality-gate`.
   6. **Delivery** — `task.md` status, traceability, commits; push/PR only per mode rules.
   Apply the pause/continue behaviour of the chosen mode at every stage and gate; update the run report after each stage.
5. Finish with the run summary (see the skill), including every unresolved HIGH/MEDIUM finding and every auto-decision.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
