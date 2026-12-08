---
name: database-design
description: Data model assistant — derives the data model from the PRD and specifications (domain model, entities, relationships, access patterns, integrity, indexes, security) for relational and non-relational stores, traces every model element to requirements, keeps the model in sync when new specs change data (update mode), and turns the approved plan into a physical schema and migrations. Use when designing a new database, when a SPEC adds or changes stored data, or when reviewing an existing schema.
---

# Data model design

Two stages with a gate in between: **plan** (what and why — `/bykai:db-plan`, document `docs/database/db-plan.md`) → approval → **schema** (how — `/bykai:db-schema`).

The data model is **requirements-driven**: every entity, attribute group, relationship, integrity rule and index exists because a requirement (US/FR/BR/NFR) needs it, and every data-bearing requirement is covered by the model. The **Traceability** section and the `**Source:**` line of each entity record this; the validator enforces it.

## When the model is created and updated

| Situation | Mode |
|-----------|------|
| New project, after PRD + tech stack (specs may not exist yet) | `create` — model from PRD user stories; refined later |
| New/changed SPEC with `**Data impact:** new` or `changed` | `update` — before `/bykai:tasks` for that SPEC |
| Existing project | `create` from current migrations/models (describe what is), then `update` per SPEC |

Every SPEC declares `**Data impact:** none | new | changed` in its "Data model (conceptual)" section. `db-plan.md` lists the specs it covers in the `specs:` frontmatter. A SPEC with impact `new`/`changed` that is not listed is reported by the validator (directory mode) and by `/bykai:status`, and `task-breakdown` adds a data-model task before tasks that depend on the new data.

## Stage 1: data model plan

Run a dialogue in batches of 2–4 questions. First read `docs/prd.md`, `docs/tech-stack.md`, ADRs, project standards for the database, the specifications in `docs/specs/` and — for an existing project — the current migrations/models.

1. **Data requirements** — walk through the requirements and list what the system must remember: for each US/FR/BR the facts it reads or writes. Ask about what the documents do not say: volumes (now / 12 months), consistency (transactions, concurrency), retention, archiving, deletion (GDPR: right to erasure), multi-tenancy, audit and history.
2. **Paradigm and engine** — take them from the tech stack/ADR; if undecided, recommend one from the access patterns and consistency needs (relational by default; document, key-value, wide-column or graph only with a reason) and propose an ADR. Set `paradigm` in the frontmatter (`mixed` when several stores are used — then say which data lives where).
3. **Domain model** (storage-independent) — aggregates as consistency boundaries, entities, value objects, domain events, invariants mapped to BRs. This is the shared language for code and storage.
4. **Access patterns** — derive `AP-NN` from the FRs: operation, query/key, frequency, requirement. In non-relational stores the model is designed *from* this table.
5. **Logical model by paradigm:**
   - **relational** — tables per entity, attributes with logical types and constraints, surrogate keys (UUID/bigint) + unique natural keys, FKs with on-delete behaviour, 3NF; denormalise only with a justification from an access pattern or NFR.
   - **document** — one collection per aggregate root as a rule; **embed** what is read together and bounded in size, **reference** what is shared, large or unbounded; document id strategy; JSON Schema validators; a `schemaVersion` field for evolution.
   - **key-value / wide-column** — partition key and sort key per access pattern; secondary indexes or duplicated items for additional patterns (single-table design when the engine favours it); avoid hot partitions; TTL for retention.
   - **graph** — node labels and edge types with properties; which traversals serve which access patterns.
6. **Cross-cutting decisions** — soft vs. hard delete, timestamps in UTC, optimistic versioning, enums (type vs. lookup table), money (decimal/minor units + currency, never float), time zones, JSON blobs only for truly schemaless data.
7. **Integrity** — where each invariant is enforced: in the store (UNIQUE, CHECK, FK, conditional writes, validators) or in the domain (and why).
8. **Indexes / keys** — each one names the access pattern it serves; FKs indexed; no unused indexes.
9. **Security** — data classification (PII, sensitive), encryption, permissions (DB roles, RLS), masking outside production, retention.
10. **Migration strategy** — tool from the stack/standards, naming, expand → migrate → contract; for schemaless stores lazy vs. batch migration and the schema version field; seed data.
11. **Traceability** — fill the table: model element → requirements. Check both directions: no element without a requirement (or justify it, e.g. audit columns from a standard) and no data-bearing FR/BR without a model element.
12. **Write-up** — `docs/database/db-plan.md` following the [db-plan](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/db-plan.md) schema (example: [examples/database/db-plan.md](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/examples/database/db-plan.md)), diagram in mermaid, validation, request for approval.

### Update mode
1. Read the SPEC(s) to cover and the current `db-plan.md`.
2. Diff: new entities/attributes/relationships/access patterns/rules required by the SPEC; changed semantics of existing ones; conflicts with existing invariants (→ open questions).
3. Classify every change as **backward compatible** (additive) or **breaking** (rename, type change, split, removal); breaking changes need an expand → migrate → contract plan in "Migration strategy".
4. Update the sections and the traceability, add the SPEC to `specs:`, bump `version` (minor for additive, major for breaking), add a "Change history" row, set `status: review` and ask for approval.
5. Never silently change an approved element that other specs rely on — list the affected specs and tasks.

## Stage 2: schema

Requires `db-plan.md` with status `approved` (or the human's explicit consent).

1. Use the project's tool (from the standards/stack); otherwise propose one per paradigm: SQL migrations (Prisma, Drizzle, Alembic, Flyway, Liquibase, EF Core, Rails, golang-migrate…), document stores (JSON Schema validators + index definitions + migration scripts, e.g. migrate-mongo), key-value/wide-column (table/key definitions in IaC or CQL, GSIs/LSIs), graph (constraints and indexes, e.g. Cypher).
2. Generate: structures, types, keys, constraints for BRs where the store supports them, indexes from the plan, comments referring to the plan's entities.
3. Naming conventions — from the project standards; defaults for SQL: plural `snake_case` tables, `snake_case` columns, FK `<entity>_id`, indexes `idx_<table>__<columns>`, unique `uq_…`, check `ck_…`.
4. Migrations reversible (down) or with a described rollback plan; schema changes in update mode follow the plan's expand → migrate → contract steps.
5. **Verification** — if an environment is available (Docker/local), apply to a clean store and roll back; run the tool's validation. Record the result.
6. **Documentation** — `docs/database/schema.md`: structures with descriptions, diagram matching the actual schema, plan element → physical structure mapping, deviations from the plan with justification, migration commands. Update AGENTS.md (commands: migrations).

## Schema review checklist

- [ ] Every entity from the plan has a physical structure (or a justified deviation)
- [ ] Every access pattern is served by a key or index; no index without a pattern
- [ ] Relational: FKs with an explicit on-delete action and an index
- [ ] BR rules enforced in the store where possible; the rest named in "Integrity rules"
- [ ] No float for money; time in UTC
- [ ] PII flagged; retention and erasure implementable
- [ ] Migrations apply and roll back on a clean store
- [ ] Traceability complete in both directions
