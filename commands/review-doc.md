---
description: Independent review of a process artifact (PRD, SPEC, plan, db-plan, tech-stack) with a list of issues and a verdict
argument-hint: "<document path or ID, e.g. SPEC-002 / TASK-004>"
---

Review the artifact: **$ARGUMENTS**

1. Determine the path: for `SPEC-NNN` → `docs/specs/SPEC-NNN-*.md`; for `TASK-NNN` → `docs/tasks/TASK-NNN-*/plan.md` (or `task.md` if there is no plan); otherwise treat the argument as a path.
2. Delegate to the `artifact-reviewer` agent.
3. Present the issue table and the verdict. Propose which agent/command will apply the fixes — do not fix anything yourself without consent.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool).

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
