---
description: Data model assistant — derives the data model from the PRD and specs (create) or brings it in line with new/changed specs (update); writes docs/database/db-plan.md with traceability to requirements
argument-hint: "[update SPEC-NNN ... | area or notes] [--profile balanced|economy|quality|inherit]"
---

Plan the data model. Arguments: $ARGUMENTS

1. Load the `bykai:database-design` skill (Stage 1). Read `docs/prd.md`, `docs/tech-stack.md`, ADRs, database standards, `docs/specs/*`, the existing `docs/database/db-plan.md` and models/migrations.
2. Choose the mode:
   - arguments start with `update`, or `db-plan.md` exists → **update**: target the SPECs named in the arguments, or else every SPEC with `**Data impact:** new|changed` not yet listed in the plan's `specs:` (run the validator on `docs/` — it reports them). Nothing to cover → say so and stop.
   - otherwise → **create**.
3. Present to the human an initial view (create: entities, relationships and the proposed paradigm in 5–15 lines; update: the list of additive/breaking changes per SPEC) and ask questions in batches of 2–4: volumes, most frequent queries, consistency and concurrency, deletion and retention, personal data, multi-tenancy, auditing.
4. Delegate to the `database-architect` agent in `plan` or `update` mode with all the gathered material. Ask the human any questions the agent returns and repeat.
5. Present the diagram, key decisions, breaking changes with their migration approach, traceability gaps and open questions. Ask for approval (`status: approved`).
6. Next step: `/bykai:db-schema` (new or changed schema), then `/bykai:tasks` for the covered SPECs.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
