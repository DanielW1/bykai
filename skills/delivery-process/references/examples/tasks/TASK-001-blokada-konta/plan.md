---
type: plan
task: TASK-001
spec: SPEC-001
status: approved
tdd: required
tdd_rationale: Reguła biznesowa (BR-001) i bezpieczeństwo uwierzytelniania — logika decyzyjna z jednoznacznymi AC.
e2e: required
---

# Plan implementacji TASK-001

## Cel i zakres
Zgodnie z task.md; analiza w analysis.md.

## Podejście
Przypadek użycia `Login` w warstwie application, polityka blokady jako czysta funkcja domenowa, port `AccountRepository` i `Clock`.

## Standardy projektu
| Dokument | Zakres | Najważniejsze reguły dla zadania |
|----------|--------|----------------------------------|
| docs/architecture.md | `**` | moduł `auth` w układzie domain/application/infrastructure/api |
| docs/standards/typescript-node.md | `src/**` | błędy domenowe jako klasy `*Error`, walidacja zod na granicy API |
| docs/standards/testing.md | `tests/**` | vitest, fabryki w `tests/factories`, oznaczanie `[AC-...]` w nazwie testu |

## Kontrakty

### K-1: Przypadek użycia Login
- **Lokalizacja:** `src/auth/application/login.ts`
- **Sygnatura:**
  ```ts
  login(cmd: { email: string; password: string }): Promise<{ token: string }>
  ```
- **Warunki wstępne:** e-mail niepusty.
- **Warunki końcowe:** przy sukcesie licznik prób = 0; przy błędnym haśle licznik +1; przy 5. błędzie `lockedUntil = now + 15 min`.
- **Błędy:** `InvalidCredentialsError` — zły e-mail/hasło; `AccountLockedError { lockedUntil }` — konto zablokowane.
- **Realizuje:** AC-001.1, AC-001.2, AC-002.1, AC-002.2, AC-002.3, BR-001

### K-2: Porty
- **Lokalizacja:** `src/auth/application/ports.ts`
- **Sygnatura:**
  ```ts
  interface AccountRepository { findByEmail(e: string): Promise<Account | null>; save(a: Account): Promise<void> }
  interface Clock { now(): Date }
  ```
- **Realizuje:** umożliwia fake'i w testach

### K-3: HTTP
- **Lokalizacja:** `src/auth/api/openapi.yaml`
- **Sygnatura:** `POST /auth/login` → 200 `{token}` | 401 `{code: "INVALID_CREDENTIALS"}` | 423 `{code: "ACCOUNT_LOCKED", lockedUntil}`
- **Realizuje:** E2E-1

## Strategia testów
| AC / BR / NFR | Poziom | Kontrakt | Opis testu | Plik testu |
|---------------|--------|----------|------------|------------|
| AC-001.1 | unit | K-1 | sukces zeruje licznik | tests/unit/auth/login.test.ts |
| AC-001.2 | unit | K-1 | błędne hasło | tests/unit/auth/login.test.ts |
| AC-002.1, BR-001 | unit | K-1 | blokada po 5 próbach (parametryzowany 4/5) | tests/unit/auth/login.test.ts |
| AC-002.2, AC-002.3 | unit | K-1, K-2 | blokada i wygaśnięcie (fake clock) | tests/unit/auth/login.test.ts |
| NFR-001 | integration | K-2 | skrót argon2id w repozytorium | tests/integration/auth/account-repo.test.ts |
| E2E-1 | e2e | K-3 | scenariusz blokady przez API | tests/e2e/auth-lockout.spec.ts |

## Izolacja testów
```json
{ "deny": ["src/auth/**"], "allow": ["src/auth/application/ports.ts", "src/auth/application/login.ts", "src/auth/api/openapi.yaml"] }
```

## Kroki implementacji
1. Szkielety K-1..K-3.
2. RED — testy z kontraktów.
3. GREEN — polityka blokady w domenie, przypadek użycia, adapter repozytorium, endpoint.
4. REFACTOR.
5. E2E — E2E-1.
6. Dokumentacja — AGENTS.md: brak zmian.

## Pliki do zmiany
| Plik | Zmiana | Krok |
|------|--------|------|
| src/auth/domain/lockout-policy.ts | nowy | 3 |

## Migracje i dane
Kolumny `failed_attempts int not null default 0`, `locked_until timestamptz null` w `accounts`.

## Ryzyka i wycofanie
Wycofanie migracji `down`; brak flagi funkcji.

## Definition of Done
- [ ] Wszystkie AC z sekcji „Strategia testów” mają przechodzące testy
- [ ] Hasła haszowane argon2id (NFR-001)
- [ ] Ta sama odpowiedź dla nieistniejącego e-maila i błędnego hasła (brak enumeracji kont)
- [ ] Test E2E-1 przechodzi
