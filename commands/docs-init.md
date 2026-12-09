---
description: Generate README.md, AGENTS.md and CLAUDE.md for a new project based on the PRD and the technology stack
argument-hint: "[additional notes]"
---

Generate the initial documentation for a new project. Notes: $ARGUMENTS

1. Load the `bykai:project-docs` skill. Check that `docs/prd.md` and `docs/tech-stack.md` (required), `docs/adr/*`, `docs/database/*` (optional) are available. If the repo already contains substantial code, propose `/bykai:analyze-codebase` instead.
2. Delegate to the `docs-writer` agent in `new` mode.
3. Show the human the list of files, the commands marked as planned, and the `bykai configuration` section for confirmation (especially `autonomy` and the test commands).
4. If `docs/architecture.md` / `docs/standards/` are missing, propose `/bykai:standards-init`.
5. If the project has no code yet, propose creating a scaffolding task (e.g. via `/bykai:spec` for the "Project foundations" area, or directly as an `infra` task).

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool).

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
