---
type: spec
id: SPEC-001
title: <Nazwa funkcjonalności / obszaru>
version: 0.1.0
status: draft            # draft | review | approved | superseded
prd: docs/prd.md
sources: [docs/requirements/<dokument>]
e2e: required            # required | not-required — czy obszar wymaga testów e2e
---

# SPEC-001: <Nazwa>

## Kontekst i cel
<Po co ta funkcjonalność, który cel PRD (G-xx) i historyjki (US-xxx) realizuje.>

## Źródła
| ID | Źródło | Fragment / sekcja | Streszczenie wymagania |
|----|--------|-------------------|------------------------|
| REQ-001 | docs/requirements/<plik> | §3.2 | <co mówi dokument> |

## Zakres
### W zakresie
- <...>
### Poza zakresem
- <...>

## Słownik pojęć
| Pojęcie | Definicja |
|---------|-----------|

## Aktorzy
| Aktor | Opis | Uprawnienia |
|-------|------|-------------|

## Wymagania funkcjonalne

### FR-001: <Nazwa wymagania>
- **Źródło:** REQ-001
- **Priorytet:** Must | Should | Could
- **Opis:** <System MUSI ... — jedno zachowanie, jednoznacznie.>
- **Kryteria akceptacji:**
  - **AC-001.1** — <nazwa scenariusza>
    - *Given* <stan początkowy>
    - *When* <akcja>
    - *Then* <obserwowalny rezultat>
  - **AC-001.2** — <scenariusz błędu / brzegowy>
    - *Given* ...
    - *When* ...
    - *Then* ...

## Reguły biznesowe
| ID | Reguła | Dotyczy |
|----|--------|---------|
| BR-001 | <reguła, np. limit, formuła, warunek> | FR-001 |

## Wymagania niefunkcjonalne
| ID | Kategoria | Wymaganie (mierzalne) | Sposób weryfikacji |
|----|-----------|----------------------|--------------------|
| NFR-001 | Wydajność | p95 odpowiedzi < 300 ms przy 50 rps | test obciążeniowy |

## Model danych (pojęciowy)
<Encje i atrybuty istotne dla tej specyfikacji; odwołanie do docs/database/db-plan.md.>

## Interfejsy i integracje
<Endpointy/komendy/zdarzenia na poziomie zachowania: wejście, wyjście, błędy. Bez szczegółów implementacji.>

## Przypadki brzegowe i obsługa błędów
| Sytuacja | Oczekiwane zachowanie | AC |
|----------|----------------------|----|

## Scenariusze end-to-end
<Kluczowe ścieżki użytkownika przechodzące przez wiele FR — podstawa testów e2e.>
- **E2E-1:** <nazwa> — kroki: ... — pokrywa: AC-001.1, AC-002.1

## Założenia
- <założenie przyjęte przy braku informacji>

## Otwarte pytania
- [ ] <pytanie> (blokuje: FR-00x)

## Macierz śledzenia
| REQ | FR | AC | TASK |
|-----|----|----|------|
| REQ-001 | FR-001 | AC-001.1, AC-001.2 | (uzupełniane przez /bykai:tasks) |

## Historia zmian
| Wersja | Data | Zmiana | Autor |
|--------|------|--------|-------|
| 0.1.0 | | Pierwsza wersja | |
