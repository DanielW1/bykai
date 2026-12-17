---
description: Deliver a whole specification — data model update, task breakdown, then every task one by one (analysis → plan → implementation → review → DoD) in step, gated or auto mode
argument-hint: "<SPEC-NNN> [--mode step|gated|auto] [--max-tasks N] [--pr] [--resume RUN-…] [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Deliver a specification task by task. Arguments: $ARGUMENTS

1. Load skill `bykai:delivery-pipeline` and follow it with scope **spec**. Parse the arguments: SPEC ID (required), `--mode` (default: `run_mode` from the bykai configuration, else `gated`), `--max-tasks`, `--pr`, `--resume`.
2. The SPEC must exist. If it is not `approved`: in `step`/`gated` mode ask the human to approve it (or run `/bykai:spec`) and stop; in `auto` mode run `artifact-reviewer` on it and auto-approve per the skill's auto rules (open questions → recorded assumptions or deferred FRs).
3. Create or resume the run report in `docs/runs/`.
4. **Data model** — if the SPEC declares `**Data impact:** new|changed` and `docs/database/db-plan.md` does not list it: agent `database-architect` in `update` mode (skill `bykai:database-design`), then `artifact-reviewer`; approval per mode.
5. **Breakdown** — if the SPEC has no tasks yet: agent `task-planner` (skill `bykai:task-breakdown`); in `step`/`gated` mode show the proposed breakdown and wait for confirmation; in `auto` mode create the tasks directly.
6. **Task loop** — repeatedly take the next runnable task (dependencies `done`, order from `docs/tasks/README.md`) and run the single-task pipeline exactly as `/bykai:deliver` describes (`${CLAUDE_PLUGIN_ROOT}/commands/deliver.md` — read it, the command cannot be invoked by the model), with the same mode. Skip tasks whose dependencies are `blocked`. Respect `--max-tasks` and the skill's stop conditions. Update the run report after every stage.
7. Finish with the run summary: tasks done/blocked/skipped, review and DoD results, unresolved findings, auto-decisions and assumptions, the command to resume if anything is left.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
