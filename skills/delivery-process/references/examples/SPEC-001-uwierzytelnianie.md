---
type: spec
id: SPEC-001
title: Uwierzytelnianie użytkowników
version: 1.0.0
status: approved
prd: docs/prd.md
sources: [docs/requirements/wymagania-bezpieczenstwo.md]
e2e: required
---

# SPEC-001: Uwierzytelnianie użytkowników

## Kontekst i cel
Użytkownik loguje się adresem e-mail i hasłem. Realizuje cel G-02 (bezpieczeństwo kont) i historyjkę US-003.

## Źródła
| ID | Źródło | Fragment / sekcja | Streszczenie wymagania |
|----|--------|-------------------|------------------------|
| REQ-001 | docs/requirements/wymagania-bezpieczenstwo.md | §2.1 | Logowanie e-mailem i hasłem |
| REQ-002 | docs/requirements/wymagania-bezpieczenstwo.md | §2.4 | Blokada konta po 5 nieudanych próbach na 15 minut |

## Zakres
### W zakresie
- logowanie e-mail + hasło, blokada konta po nieudanych próbach
### Poza zakresem
- logowanie przez dostawców zewnętrznych (osobna SPEC w wersji 2)

## Słownik pojęć
| Pojęcie | Definicja |
|---------|-----------|
| Nieudana próba | Próba logowania z poprawnym e-mailem istniejącego konta i błędnym hasłem |
| Blokada | Stan konta, w którym logowanie jest odrzucane niezależnie od hasła |

## Aktorzy
| Aktor | Opis | Uprawnienia |
|-------|------|-------------|
| Użytkownik | Posiadacz konta | logowanie |

## Wymagania funkcjonalne

### FR-001: Logowanie e-mailem i hasłem
- **Źródło:** REQ-001
- **Priorytet:** Must
- **Opis:** System MUSI uwierzytelnić użytkownika na podstawie e-maila i hasła i zwrócić token sesji.
- **Kryteria akceptacji:**
  - **AC-001.1** — poprawne dane
    - *Given* aktywne konto `anna@example.com` z hasłem `Tajne!123`
    - *When* użytkownik loguje się tymi danymi
    - *Then* otrzymuje token sesji, a licznik nieudanych prób wynosi 0
  - **AC-001.2** — błędne hasło
    - *Given* aktywne konto `anna@example.com`
    - *When* użytkownik loguje się hasłem `zle`
    - *Then* otrzymuje błąd `INVALID_CREDENTIALS` bez informacji, czy konto istnieje

### FR-002: Blokada konta
- **Źródło:** REQ-002
- **Priorytet:** Must
- **Opis:** System MUSI zablokować konto na 15 minut po 5 kolejnych nieudanych próbach (BR-001).
- **Kryteria akceptacji:**
  - **AC-002.1** — blokada po piątej próbie
    - *Given* konto z 4 kolejnymi nieudanymi próbami
    - *When* następuje piąta nieudana próba
    - *Then* konto jest zablokowane do czasu próby + 15 min, a odpowiedź to `ACCOUNT_LOCKED`
  - **AC-002.2** — logowanie w trakcie blokady
    - *Given* konto zablokowane do 12:15
    - *When* o 12:10 użytkownik loguje się poprawnym hasłem
    - *Then* otrzymuje `ACCOUNT_LOCKED` z czasem końca blokady
  - **AC-002.3** — wygaśnięcie blokady
    - *Given* konto zablokowane do 12:15
    - *When* o 12:15 użytkownik loguje się poprawnym hasłem
    - *Then* logowanie się udaje, a licznik prób jest wyzerowany

## Reguły biznesowe
| ID | Reguła | Dotyczy |
|----|--------|---------|
| BR-001 | Próg blokady: 5 kolejnych nieudanych prób; czas blokady: 15 minut | FR-002 |

## Wymagania niefunkcjonalne
| ID | Kategoria | Wymaganie (mierzalne) | Sposób weryfikacji |
|----|-----------|----------------------|--------------------|
| NFR-001 | Bezpieczeństwo | Hasła przechowywane jako skrót argon2id | przegląd kodu + test integracyjny |

## Model danych (pojęciowy)
Konto: e-mail, skrót hasła, licznik nieudanych prób, blokada do (opcjonalnie). Patrz docs/database/db-plan.md.

## Interfejsy i integracje
`POST /auth/login` — wejście: e-mail, hasło; wyjście: token lub błąd `INVALID_CREDENTIALS` / `ACCOUNT_LOCKED`.

## Przypadki brzegowe i obsługa błędów
| Sytuacja | Oczekiwane zachowanie | AC |
|----------|----------------------|----|
| Nieistniejący e-mail | `INVALID_CREDENTIALS`, licznik nie istnieje | AC-001.2 |

## Scenariusze end-to-end
- **E2E-1:** blokada i odblokowanie konta — 5 błędnych haseł, próba poprawnym hasłem, upływ 15 minut, logowanie — pokrywa: AC-002.1, AC-002.2, AC-002.3

## Założenia
- Czas systemowy w UTC.

## Otwarte pytania
- [x] Czy licznik zeruje się po udanym logowaniu? — Tak (AC-001.1).

## Macierz śledzenia
| REQ | FR | AC | TASK |
|-----|----|----|------|
| REQ-001 | FR-001 | AC-001.1, AC-001.2 | TASK-001 |
| REQ-002 | FR-002 | AC-002.1, AC-002.2, AC-002.3 | TASK-001 |

## Historia zmian
| Wersja | Data | Zmiana | Autor |
|--------|------|--------|-------|
| 1.0.0 | 2026-01-10 | Zatwierdzenie | zespół |
