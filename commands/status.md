---
description: Project state in the bykai process — existing artifacts, statuses, validation, blockers and the recommended next step
argument-hint: "[TASK-NNN | SPEC-NNN — optional]"
---

Show the project state in the bykai process. Narrowing (empty = the whole project): $ARGUMENTS

1. Load the `bykai:delivery-process` skill and read its process map (`${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/process-map.md`).
2. Inventory the artifacts (README.md, AGENTS.md, `docs/brainstorm`, `docs/prd.md`, `docs/tech-stack.md`, `docs/adr`, `docs/database`, `docs/codebase`, `docs/specs`, `docs/tasks`, `docs/runs`) and read their frontmatter (status).
3. Run the validator on `docs/` and collect the errors.
4. Display concisely:
   - the project phase and an artifact table (file, status, validation),
   - tasks: count by status, `blocked` tasks with the reason, tasks ready to work on (dependencies met),
   - tasks in progress/review: review verdicts and rounds (`review-code.md`, `review-security.md`), open HIGH/MEDIUM findings, DoD result,
   - AC coverage by tasks (AC without a TASK),
   - data model coverage: SPECs with `**Data impact:** new|changed` not listed in `docs/database/db-plan.md` `specs:` (the validator reports them) → propose `/bykai:db-plan update`,
   - pipeline runs: runs in `docs/runs/` with status `running` or `paused` (mode, scope, target, last stage, `Next steps`) → propose the `--resume RUN-…` command,
   - blocking open questions,
   - **the recommended next step** — a specific command.
Do not modify any files.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
