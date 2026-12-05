---
type: task
id: TASK-001
title: Logowanie z blokadą konta po nieudanych próbach
spec: SPEC-001
requirements: [FR-001, FR-002, BR-001, NFR-001]
status: planned
kind: feature
size: M
depends_on: []
tdd: required
e2e: required
---

# TASK-001: Logowanie z blokadą konta po nieudanych próbach

## Cel
Użytkownik może się zalogować, a konto jest blokowane po 5 nieudanych próbach na 15 minut.

## Zakres
### W zakresie
- przypadek użycia logowania, licznik prób, blokada, endpoint `POST /auth/login`
### Poza zakresem
- reset hasła

## Kryteria akceptacji
- SPEC-001/AC-001.1, SPEC-001/AC-001.2
- SPEC-001/AC-002.1, SPEC-001/AC-002.2, SPEC-001/AC-002.3
- SPEC-001/BR-001, SPEC-001/NFR-001

## Zależności
Brak.

## Uwagi
Zadanie domyka scenariusz E2E-1.
