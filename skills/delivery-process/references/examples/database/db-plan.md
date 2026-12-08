---
type: db-plan
title: Data model plan — example
version: 1.0.0
status: approved
paradigm: relational
engine: PostgreSQL 16
specs: [SPEC-001]
sources: [docs/prd.md, docs/tech-stack.md, docs/specs/SPEC-001-authentication.md]
---

# Data model plan

## Context and requirements
Accounts for e-mail/password login with lockout. Volume: ~50k accounts in 12 months, login is read-heavy with a write on every failed attempt. Strong consistency for the attempt counter (concurrent failed logins). Personal data: e-mail (GDPR). Relational store chosen for transactional updates and unique constraints (ADR-002).

## Domain model
| Aggregate | Root entity | Entities / value objects | Invariants (BR) |
|-----------|-------------|--------------------------|-----------------|
| Account | Account | Email (VO), PasswordHash (VO), Lockout (VO: failed attempts, locked until) | BR-001: 5 consecutive failures lock the account for 15 minutes |

## Entities
### Account
- **Source:** SPEC-001/FR-001, SPEC-001/FR-002, SPEC-001/BR-001, SPEC-001/NFR-001
- **Description:** A user's login identity; root of the Account aggregate.
- **Attributes:** id: uuid; email: text — unique, lower-case (PII); password_hash: text — argon2id; failed_attempts: int — ≥ 0, default 0; locked_until: timestamptz — nullable; created_at, updated_at: timestamptz
- **Key:** id (surrogate); unique email
- **Lifecycle:** created at registration; counter and lock updated on login attempts; hard delete on GDPR erasure request

## Relationships
| From | To | Cardinality | Representation (FK / embedded / reference / duplicated / edge) | On delete |
|------|----|-------------|----------------------------------------------------------------|-----------|
| — | — | — | Single-entity model in this version | — |

## Data model diagram
```mermaid
erDiagram
  ACCOUNT {
    uuid id PK
    text email UK
    text password_hash
    int failed_attempts
    timestamptz locked_until
  }
```

## Access patterns
| ID | Operation (read/write) | Query / access | Frequency | Requirement | Served by (key / index) |
|----|------------------------|----------------|-----------|-------------|-------------------------|
| AP-01 | read | account by e-mail | high | SPEC-001/FR-001 | uq_accounts__email |
| AP-02 | write | increment failed attempts / set lock, atomically | medium | SPEC-001/FR-002 | primary key + row lock |

## Integrity rules
- Unique e-mail (case-insensitive) — `uq_accounts__email` on `lower(email)`.
- `ck_accounts__failed_attempts` ≥ 0.
- BR-001 thresholds enforced in the domain (lockout policy); the store guarantees atomic updates.

## Indexes and performance
| Collection / table | Index / key | Access pattern served |
|--------------------|-------------|-----------------------|
| accounts | uq_accounts__email (lower(email)) | AP-01 |

## Security and privacy
E-mail is PII: not logged, masked in non-production dumps. Password stored only as an argon2id hash (NFR-001). Erasure: hard delete.

## Migration strategy
Prisma migrations, one migration per change, expand → migrate → contract for live changes; no seed in production.

## Design decisions
- Lock state stored on the account, not in a separate table — one aggregate, one transaction (alternative: attempts log table; rejected as unnecessary for BR-001).

## Traceability
| Model element | Requirement(s) | Note |
|---------------|----------------|------|
| Account.email, uq_accounts__email | SPEC-001/FR-001 | login identity |
| Account.password_hash | SPEC-001/FR-001, SPEC-001/NFR-001 | argon2id |
| Account.failed_attempts, Account.locked_until | SPEC-001/FR-002, SPEC-001/BR-001 | lockout |

## Open questions
- [x] Case-sensitive e-mails? — No, compared lower-case.

## Change history
| Version | Date | Change | Specs |
|---------|------|--------|-------|
| 1.0.0 | 2026-01-12 | Initial model | SPEC-001 |
