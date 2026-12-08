---
type: db-plan
title: Data model plan <project>
version: 0.1.0
status: draft            # draft | review | approved
paradigm: relational     # relational | document | key-value | wide-column | graph | mixed
engine: <e.g. PostgreSQL 16 / MongoDB 7 / DynamoDB>
specs: [SPEC-001]        # specifications whose data needs this plan covers
sources: [docs/prd.md, docs/tech-stack.md]
---

# Data model plan

## Context and requirements
<What data, volumes (now / 12 months), consistency requirements, retention, GDPR, multi-tenancy, audit. Why this paradigm and engine (link the ADR).>

## Domain model
<Storage-independent model in the language of the SPEC glossary: aggregates (consistency boundaries), entities, value objects, domain events; invariants with the business rules they enforce.>

| Aggregate | Root entity | Entities / value objects | Invariants (BR) |
|-----------|-------------|--------------------------|-----------------|

## Entities
<One H3 per stored entity / table / collection / item type.>
### <Entity>
- **Source:** <SPEC-001/FR-001, SPEC-001/BR-001, US-003 — the requirements that need this data>
- **Description:** <what it is; aggregate it belongs to>
- **Attributes:** <name: type — constraints; personal data marked (PII)>
- **Key:** <primary key; natural/unique keys; for NoSQL: partition key / sort key / document id>
- **Lifecycle:** <creation, state changes, deletion (soft/hard), retention>

## Relationships
<Relational: foreign keys. Document: embed vs reference. Key-value/wide-column: how relations are resolved (duplication, secondary keys). Graph: edge types.>

| From | To | Cardinality | Representation (FK / embedded / reference / duplicated / edge) | On delete |
|------|----|-------------|----------------------------------------------------------------|-----------|

## Data model diagram
```mermaid
erDiagram
```

## Access patterns
<Every significant read/write the system performs, derived from the FRs. For non-relational stores the model is designed from this table.>

| ID | Operation (read/write) | Query / access | Frequency | Requirement | Served by (key / index) |
|----|------------------------|----------------|-----------|-------------|-------------------------|
| AP-01 | read | <e.g. account by e-mail> | <high> | SPEC-001/FR-001 | <uq_accounts__email> |

## Integrity rules
<Uniqueness, CHECK, referential integrity, BR enforced in the store vs. in the application (and why). For stores without constraints: where each invariant is enforced.>

## Indexes and performance
| Collection / table | Index / key | Access pattern served |
|--------------------|-------------|-----------------------|

## Security and privacy
<Personal data, encryption, permissions/RLS, audit, retention, masking outside production.>

## Migration strategy
<Tool, naming conventions, expand → migrate → contract; for schemaless stores: schema version field, lazy vs. batch migration, validators (JSON Schema). Seed data.>

## Design decisions
- <decision> — <rationale / alternatives>

## Traceability
<Every entity, relationship, integrity rule and index traces to the requirements that need it; every data-bearing FR/BR is covered.>

| Model element | Requirement(s) | Note |
|---------------|----------------|------|
| <Entity / rule / index> | SPEC-001/FR-001 | |

## Open questions
- [ ] <question>

## Change history
| Version | Date | Change | Specs |
|---------|------|--------|-------|
| 0.1.0 | 2026-01-01 | Initial model | SPEC-001 |
