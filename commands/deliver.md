---
description: Run one task end-to-end — analysis, plan, implementation (TDD), code and security review, DoD — in step, gated or auto mode
argument-hint: "<TASK-NNN> [--mode step|gated|auto] [--pr] [--resume RUN-…] [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Deliver a single task end-to-end. Arguments: $ARGUMENTS

1. Load skill `bykai:delivery-pipeline` and follow it with scope **task**. Arguments: the task ID (required — if missing, list runnable tasks from `docs/tasks/README.md` and stop), `--mode` (default: `run_mode` from the bykai configuration, else `gated`), `--pr`, `--resume`.
2. Preconditions: the task exists, its `depends_on` are `done`, its SPEC is `approved`, the working tree is clean. Report and stop if not.
3. Create or resume the run report in `docs/runs/`.
4. Stages, skipping those the artifacts show as done:
   1. **Analysis and plan** — separate (`task-analyst`, then `implementation-planner`) or combined, per the process map §4 (`${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/process-map.md`); plan approval per mode.
   2. **Implementation to delivery** — skill `bykai:tdd-implementation` (skeleton, RED, GREEN, refactor, e2e, review loop, the single full run, DoD, delivery), with the pause and continue behaviour of the mode at every stage.
5. Finish with the run summary (see the pipeline skill).

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
