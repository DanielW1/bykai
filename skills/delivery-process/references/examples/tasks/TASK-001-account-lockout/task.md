---
type: task
id: TASK-001
title: Login with account lockout after failed attempts
spec: SPEC-001
requirements: [FR-001, FR-002, BR-001, NFR-001]
status: planned
kind: feature
size: M
depends_on: []
tdd: required
e2e: required
---

# TASK-001: Login with account lockout after failed attempts

## Goal
The user can log in, and the account is locked for 15 minutes after 5 failed attempts.

## Scope
### In scope
- login use case, attempts counter, lockout, endpoint `POST /auth/login`
### Out of scope
- password reset

## Acceptance criteria
- SPEC-001/AC-001.1, SPEC-001/AC-001.2
- SPEC-001/AC-002.1, SPEC-001/AC-002.2, SPEC-001/AC-002.3
- SPEC-001/BR-001, SPEC-001/NFR-001

## Dependencies
None.

## Notes
This task completes scenario E2E-1.
