---
description: Stan projektu w procesie bykai — istniejące artefakty, statusy, walidacja, blokady i następny zalecany krok
argument-hint: "[TASK-NNN | SPEC-NNN — opcjonalnie]"
---

Pokaż stan projektu w procesie bykai. Zawężenie (puste = cały projekt): $ARGUMENTS

1. Wczytaj skill `bykai:delivery-process`.
2. Zinwentaryzuj artefakty (README.md, AGENTS.md, `docs/brainstorm`, `docs/prd.md`, `docs/tech-stack.md`, `docs/adr`, `docs/database`, `docs/codebase`, `docs/specs`, `docs/tasks`) i odczytaj ich frontmatter (status).
3. Uruchom walidator na `docs/` i zbierz błędy.
4. Wyświetl zwięźle:
   - fazę projektu i tabelę artefaktów (plik, status, walidacja),
   - zadania: liczba wg statusu, zadania `blocked` z powodem, zadania gotowe do pracy (zależności spełnione),
   - pokrycie AC zadaniami (AC bez TASK),
   - otwarte pytania blokujące,
   - **następny zalecany krok** — konkretną komendę.
Nie modyfikuj żadnych plików.
