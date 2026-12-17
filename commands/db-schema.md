---
description: Create the physical database schema and migrations from the approved plan (docs/database/schema.md)
argument-hint: "[migration tool, if different from the stack] [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Generate the database schema and migrations. Notes: $ARGUMENTS

1. Load the `bykai:database-design` skill (Stage 2). Check whether `docs/database/db-plan.md` has `status: approved`; if not, ask the human whether to continue anyway.
2. Determine the migration tool (existing in the project > `docs/tech-stack.md` > argument).
3. Delegate to the `database-architect` agent in `schema` mode.
4. Present the result: migration files, verification result (apply/roll back on a clean database), deviations from the plan.
5. Propose a commit (`feat(db): initial schema` / `feat(db): ...`) according to `bykai:code-delivery` — make it only with the human's consent.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
