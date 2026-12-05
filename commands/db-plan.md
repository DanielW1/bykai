---
description: Database planning assistant — dialogue about data and access patterns, writes docs/database/db-plan.md with an ERD
argument-hint: "[area or notes]"
---

Plan the database. Notes: $ARGUMENTS

1. Load the `bykai:database-design` skill (Stage 1). Read `docs/prd.md`, `docs/tech-stack.md`, `docs/specs/*`, and existing models/migrations.
2. Present an initial conceptual model to the human (a list of entities and relationships, 5–15 lines) and ask questions in batches of 2–4: volumes, most frequent queries, consistency and concurrency, deletion and retention, personal data, multi-tenancy, auditing.
3. Delegate to the `database-architect` agent in `plan` mode with all the gathered material. Ask the human any questions the agent returns and repeat.
4. Present the ERD diagram, key decisions and open questions. Ask for approval (`status: approved`).
5. Next step: `/bykai:db-schema`.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
