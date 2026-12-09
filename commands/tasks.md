---
description: Break an approved specification down into TASK-NNN tasks with dependencies, ordering and a TDD/e2e decision
argument-hint: "<SPEC-NNN>"
---

Break specification **$ARGUMENTS** down into tasks.

1. Load the `bykai:task-breakdown` skill. Find `docs/specs/$ARGUMENTS-*.md`; check for `status: approved` (if not, stop and explain why).
2. Delegate to the `task-planner` agent in "proposal only" mode (unless `autonomy: high` in AGENTS.md).
3. Present the breakdown table and the ordering to the human; incorporate corrections.
4. Delegate to `task-planner` the creation of the `task.md` files, the `docs/tasks/README.md` index, and the completion of the traceability matrix.
5. Run the validator on `docs/tasks/`. Propose the next step: `/bykai:analyze-task <first task>`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool).

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
