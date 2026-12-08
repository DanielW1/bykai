---
type: spec
id: SPEC-001
title: User authentication
version: 1.0.0
status: approved
prd: docs/prd.md
sources: [docs/requirements/security-requirements.md]
e2e: required
---

# SPEC-001: User authentication

## Context and goal
The user logs in with an email address and password. Delivers goal G-02 (account security) and user story US-003.

## Sources
| ID | Source | Excerpt / section | Requirement summary |
|----|--------|-------------------|---------------------|
| REQ-001 | docs/requirements/security-requirements.md | §2.1 | Login with email and password |
| REQ-002 | docs/requirements/security-requirements.md | §2.4 | Account lockout for 15 minutes after 5 failed attempts |

## Scope
### In scope
- email + password login, account lockout after failed attempts
### Out of scope
- login via external providers (separate SPEC in version 2)

## Glossary
| Term | Definition |
|------|------------|
| Failed attempt | A login attempt with the correct email of an existing account and a wrong password |
| Lockout | Account state in which login is rejected regardless of the password |

## Actors
| Actor | Description | Permissions |
|-------|-------------|-------------|
| User | Account holder | login |

## Functional requirements

### FR-001: Login with email and password
- **Source:** REQ-001
- **Priority:** Must
- **Description:** The system MUST authenticate the user based on email and password and return a session token.
- **Acceptance criteria:**
  - **AC-001.1** — valid credentials
    - *Given* an active account `anna@example.com` with password `Secret!123`
    - *When* the user logs in with these credentials
    - *Then* they receive a session token and the failed attempts counter is 0
  - **AC-001.2** — wrong password
    - *Given* an active account `anna@example.com`
    - *When* the user logs in with the password `wrong`
    - *Then* they receive the error `INVALID_CREDENTIALS` with no indication whether the account exists

### FR-002: Account lockout
- **Source:** REQ-002
- **Priority:** Must
- **Description:** The system MUST lock the account for 15 minutes after 5 consecutive failed attempts (BR-001).
- **Acceptance criteria:**
  - **AC-002.1** — lockout after the fifth attempt
    - *Given* an account with 4 consecutive failed attempts
    - *When* a fifth failed attempt occurs
    - *Then* the account is locked until the attempt time + 15 min, and the response is `ACCOUNT_LOCKED`
  - **AC-002.2** — login during lockout
    - *Given* an account locked until 12:15
    - *When* at 12:10 the user logs in with the correct password
    - *Then* they receive `ACCOUNT_LOCKED` with the lockout end time
  - **AC-002.3** — lockout expiry
    - *Given* an account locked until 12:15
    - *When* at 12:15 the user logs in with the correct password
    - *Then* the login succeeds and the attempts counter is reset

## Business rules
| ID | Rule | Applies to |
|----|------|------------|
| BR-001 | Lockout threshold: 5 consecutive failed attempts; lockout duration: 15 minutes | FR-002 |

## Non-functional requirements
| ID | Category | Requirement (measurable) | Verification method |
|----|----------|--------------------------|---------------------|
| NFR-001 | Security | Passwords stored as an argon2id hash | code review + integration test |

## Data model (conceptual)
**Data impact:** new

Account: email (FR-001), password hash (FR-001, NFR-001), failed attempts counter (FR-002, BR-001), locked until — optional (FR-002). Covered by docs/database/db-plan.md.

## Interfaces and integrations
`POST /auth/login` — input: email, password; output: token or error `INVALID_CREDENTIALS` / `ACCOUNT_LOCKED`.

## Edge cases and error handling
| Situation | Expected behavior | AC |
|-----------|-------------------|----|
| Non-existent email | `INVALID_CREDENTIALS`, no counter exists | AC-001.2 |

## End-to-end scenarios
- **E2E-1:** account lockout and unlock — 5 wrong passwords, attempt with the correct password, 15 minutes elapse, login — covers: AC-002.1, AC-002.2, AC-002.3

## Assumptions
- System time in UTC.

## Open questions
- [x] Is the counter reset after a successful login? — Yes (AC-001.1).

## Traceability matrix
| REQ | FR | AC | TASK |
|-----|----|----|------|
| REQ-001 | FR-001 | AC-001.1, AC-001.2 | TASK-001 |
| REQ-002 | FR-002 | AC-002.1, AC-002.2, AC-002.3 | TASK-001 |

## Change history
| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-01-10 | Approval | team |
