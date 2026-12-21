---
type: plan
task: TASK-001
spec: SPEC-001
status: approved
tdd: required
tdd_rationale: Business rule (BR-001) and authentication security — decision logic with unambiguous ACs.
e2e: required
analysis: separate
---

# Implementation plan TASK-001

## Goal and scope
As in task.md; analysis in analysis.md.

## Approach
`Login` use case in the application layer, lockout policy as a pure domain function, ports `AccountRepository` and `Clock`.

## Project standards
| Document | Scope | Key rules for the task |
|----------|-------|------------------------|
| docs/architecture.md | `**` | `auth` module in the domain/application/infrastructure/api layout |
| docs/standards/typescript-node.md | `src/**` | domain errors as `*Error` classes, zod validation at the API boundary |
| docs/standards/testing.md | `tests/**` | vitest, factories in `tests/factories`, `[AC-...]` tag in the test name |

## Contracts

### K-1: Login use case
- **Location:** `src/auth/application/login.ts`
- **Signature:**
  ```ts
  login(cmd: { email: string; password: string }): Promise<{ token: string }>
  ```
- **Preconditions:** email not empty.
- **Postconditions:** on success the attempts counter = 0; on a wrong password the counter +1; on the 5th failure `lockedUntil = now + 15 min`.
- **Errors:** `InvalidCredentialsError` — wrong email/password; `AccountLockedError { lockedUntil }` — account locked.
- **Implements:** AC-001.1, AC-001.2, AC-002.1, AC-002.2, AC-002.3, BR-001

### K-2: Ports
- **Location:** `src/auth/application/ports.ts`
- **Signature:**
  ```ts
  interface AccountRepository { findByEmail(e: string): Promise<Account | null>; save(a: Account): Promise<void> }
  interface Clock { now(): Date }
  ```
- **Implements:** enables fakes in tests

### K-3: HTTP
- **Location:** `src/auth/api/openapi.yaml`
- **Signature:** `POST /auth/login` → 200 `{token}` | 401 `{code: "INVALID_CREDENTIALS"}` | 423 `{code: "ACCOUNT_LOCKED", lockedUntil}`
- **Implements:** E2E-1

### Test setup
- **System under test:** `login` from K-1, built with `makeLogin({ accounts, clock, hasher })` — the factory is created in the skeleton step next to `login.ts`; the HTTP layer through `createTestApp()` from `tests/support/app.ts` (existing).
- **Dependencies:** `AccountRepository` → `InMemoryAccountRepository` (`tests/support/fakes/account-repository.ts`, existing); `Clock` → `FakeClock` (`tests/support/fakes/clock.ts`, added in the skeleton step, `advance(ms)`); password hashing → the real `Argon2Hasher` (`src/shared/crypto/argon2-hasher.ts`, existing, not changed).
- **Data:** `anAccount()` builder (`tests/support/builders/account.ts`, existing) — gets `failedAttempts` and `lockedUntil` in the skeleton step; integration tests use the test database from `tests/support/db.ts` (migrations once per run, transaction rolled back per test).
- **Context:** no authentication needed (login is public); time only through `FakeClock`.
- **Reference test:** `tests/unit/auth/register.test.ts` (same use-case style and fakes).

## Test strategy
| AC / BR / NFR | Level | Contract | Test description | Test file |
|---------------|-------|----------|------------------|-----------|
| AC-001.1 | unit | K-1 | success resets the counter | tests/unit/auth/login.test.ts |
| AC-001.2 | unit | K-1 | wrong password | tests/unit/auth/login.test.ts |
| AC-002.1, BR-001 | unit | K-1 | lockout after 5 attempts (parameterized 4/5) | tests/unit/auth/login.test.ts |
| AC-002.2, AC-002.3 | unit | K-1, K-2 | lockout and expiry (fake clock) | tests/unit/auth/login.test.ts |
| NFR-001 | integration | K-2 | argon2id hash in the repository | tests/integration/auth/account-repo.test.ts |
| E2E-1 | e2e | K-3 | lockout scenario via the API | tests/e2e/auth-lockout.spec.ts |

### Passing on skeleton
- None — the `login` stub throws `NotImplemented`, so every new unit test fails on the skeleton; the repository adapter test fails because the adapter stub stores no hash.

## Test isolation
```json
{ "deny": ["src/auth/application/login.ts", "src/auth/domain/**", "src/auth/infrastructure/account-repository.pg.ts", "src/auth/api/login.route.ts"],
  "allow": ["src/auth/application/ports.ts", "src/auth/api/openapi.yaml"] }
```

## Implementation steps
1. Skeletons K-1..K-3 and the test support from "Test setup" (`FakeClock`, builder fields, `makeLogin`).
2. RED — tests from contracts.
3. GREEN — lockout policy in the domain, use case, repository adapter, endpoint.
4. REFACTOR.
5. E2E — E2E-1.
6. Documentation — AGENTS.md: no changes.

## Files to change
| File | Change | Step |
|------|--------|------|
| src/auth/application/ports.ts | `Clock` port, `Account` lockout fields (contract K-2) | 1 |
| src/auth/api/openapi.yaml | 401/423 responses (contract K-3) | 1 |
| src/auth/application/login.ts | `login`, `makeLogin` — skeleton, then use case | 1, 3 |
| src/auth/domain/lockout-policy.ts | new | 3 |
| src/auth/infrastructure/account-repository.pg.ts | lockout columns | 3 |
| src/auth/api/login.route.ts | 423 mapping | 3 |
| tests/support/fakes/clock.ts | new `FakeClock` | 1 |
| tests/support/builders/account.ts | lockout fields | 1 |

## Migrations and data
Columns `failed_attempts int not null default 0`, `locked_until timestamptz null` in `accounts`.

## Risks and rollback
Rollback via the `down` migration; no feature flag.

## Definition of Done
- [ ] All ACs in the "Test strategy" section have passing tests
- [ ] Passwords hashed with argon2id (NFR-001)
- [ ] Same response for a non-existent email and a wrong password (no account enumeration)
- [ ] Test E2E-1 passes
