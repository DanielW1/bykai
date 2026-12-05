---
description: Plan implementacji zadania — kontrakty, strategia testów AC→test, TDD/e2e, izolacja testów, kroki, DoD zadania
argument-hint: "<TASK-NNN>"
---

Przygotuj plan implementacji zadania **$ARGUMENTS**.

1. Znajdź `docs/tasks/$ARGUMENTS-*/`. Wymagane `analysis.md` z rekomendacją `go`/`go-with-conditions`; jeśli brak — najpierw uruchom proces z `/bykai:analyze-task $ARGUMENTS` (zapytaj człowieka).
2. Deleguj do agenta `implementation-planner`.
3. Deleguj do agenta `artifact-reviewer` recenzję planu — szczególnie: czy kontrakty wystarczą do napisania testów bez implementacji, czy każde AC ma test, czy DoD zadania jest konkretne. Problemy blocker/major → poprawka przez `implementation-planner` (max 2 rundy).
4. Przedstaw człowiekowi: podejście (2–5 zdań), kontrakty, decyzję TDD/e2e z uzasadnieniem, kroki, DoD zadania, ryzyka.
5. Po akceptacji ustaw w `plan.md` `status: approved` (przy `autonomy: high` i rozmiarze S możesz zatwierdzić sam — poinformuj o tym).
6. Następny krok: `/bykai:implement $ARGUMENTS`.
