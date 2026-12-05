---
name: database-design
description: Assistant for database planning and schema creation — from requirements (PRD/SPEC) through the conceptual model, entities, relationships, integrity rules, indexes and security (docs/database/db-plan.md), to the physical schema and migrations in the chosen tool (docs/database/schema.md + migration files). Use when designing a new database, extending the data model or reviewing an existing schema.
---

# Database design

Two stages with a gate in between: **plan** (what and why — `/bykai:db-plan`) → approval → **schema** (how — `/bykai:db-schema`).

## Stage 1: database plan (assistant)

Run a dialogue in batches of 2–4 questions. First read `docs/prd.md`, `docs/tech-stack.md`, the specifications in `docs/specs/` and — for an existing project — the current migrations/models.

1. **Data requirements**: which things and facts the system must remember; volumes (now / in 12 months); access patterns (most frequent queries, read/write ratio); consistency requirements (transactions, concurrency); retention, archiving, deletion (GDPR: right to be forgotten); multi-tenancy; auditing and change history.
2. **Conceptual model**: entities and relationships in the domain language (glossary from the SPEC). Identify aggregates (what changes together in a single transaction).
3. **Logical model**: attributes with logical types and constraints, keys (surrogate vs natural — surrogate UUID/bigint by default + uniqueness of natural keys), cardinalities, on-delete behaviour, normalization to 3NF; denormalization only with a performance justification.
4. **Cross-cutting decisions**: soft delete vs. hard delete, `created_at/updated_at` (UTC), optimistic versioning, enums (type vs lookup table), money (decimal/minor units + currency, never float), time (timestamptz), JSON only for truly schemaless data.
5. **Indexes**: derive them from access patterns — every index names the query it serves. Foreign keys indexed.
6. **Security**: data classification (personal, sensitive), encryption, permissions (DB roles, RLS), masking in non-production environments.
7. **Migration strategy**: a tool consistent with the stack, naming conventions, the expand → migrate → contract rule for changes on a live system, data seeding.
8. **Write-up**: `docs/database/db-plan.md` following the [db-plan](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/db-plan.md) schema with an ERD diagram (mermaid `erDiagram`), validation, request for approval.

## Stage 2: schema

Requires `db-plan.md` with status `approved` (or the human's explicit consent).

1. Choose a format consistent with the stack and the project: tool migrations (Prisma, Drizzle, Alembic, Flyway, Liquibase, EF Core, Rails, golang-migrate...) or plain SQL DDL. If the project already has a tool, use it.
2. Generate the schema: tables, types, PK/FK with `ON DELETE` actions, `NOT NULL`, `UNIQUE`, `CHECK` for BR rules, indexes from the plan, table/column comments referring to the plan's entities.
3. Naming conventions (default): plural `snake_case` tables, `snake_case` columns, FK `<entity>_id`, indexes `idx_<table>__<columns>`, unique `uq_...`, check `ck_...`.
4. Initial migration + (optionally) development seed data. Migrations must be reversible (down) or have a described rollback plan.
5. **Verification**: if an environment is available (Docker/local database), apply the migrations to a clean database and roll them back; run the tool's validation (e.g. `prisma validate`). Record the result.
6. **Documentation**: `docs/database/schema.md` — list of tables with descriptions, an ERD diagram matching the actual schema, plan entity → table mapping, deviations from the plan with justification, migration commands. Update AGENTS.md (commands section: migrations).

## Schema review checklist

- [ ] Every entity from the plan has a table (or a justified deviation)
- [ ] FKs with an explicit on-delete action and an index
- [ ] BR rules enforced in the database where possible (CHECK/UNIQUE)
- [ ] No float for money; time in UTC/timestamptz
- [ ] Indexes justified by queries; no duplicates
- [ ] Personal data flagged; retention plan
- [ ] Migrations apply and roll back on a clean database
