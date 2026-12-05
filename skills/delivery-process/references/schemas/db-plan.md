---
type: db-plan
title: Database plan <project>
version: 0.1.0
status: draft            # draft | review | approved
engine: <e.g. PostgreSQL 16>
sources: [docs/prd.md, docs/tech-stack.md]
---

# Database plan

## Context and requirements
<What data, volumes, access patterns (read/write), consistency requirements, retention, GDPR.>

## Entities
### <Entity>
- **Description:** <what it is>
- **Attributes:** <name: type — constraints>
- **Key:** <PK, natural keys>
- **Lifecycle:** <creation, state changes, deletion (soft/hard)>

## Relationships
| From | To | Cardinality | Description | On delete (CASCADE/RESTRICT/SET NULL) |
|------|----|-------------|-------------|---------------------------------------|

## ERD diagram
```mermaid
erDiagram
```

## Integrity rules
<Uniqueness constraints, CHECK, business rules enforced in the database vs. in the application.>

## Indexes and performance
| Table | Index | Query it serves |
|-------|-------|-----------------|

## Security and privacy
<Personal data, encryption, RLS/permissions, audit, retention.>

## Migration strategy
<Migration tool, naming conventions, rules for backward-compatible changes, initial data (seed).>

## Design decisions
- <decision> — <rationale / alternatives>

## Open questions
- [ ] <question>
