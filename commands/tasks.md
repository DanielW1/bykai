---
description: Podział zatwierdzonej specyfikacji na zadania TASK-NNN z zależnościami, kolejnością i decyzją TDD/e2e
argument-hint: "<SPEC-NNN>"
---

Podziel specyfikację **$ARGUMENTS** na zadania.

1. Wczytaj skill `bykai:task-breakdown`. Znajdź `docs/specs/$ARGUMENTS-*.md`; sprawdź `status: approved` (jeśli nie — zatrzymaj się i wyjaśnij dlaczego).
2. Deleguj do agenta `task-planner` w trybie „tylko propozycja” (chyba że `autonomy: high` w AGENTS.md).
3. Przedstaw człowiekowi tabelę podziału i kolejność; uwzględnij poprawki.
4. Deleguj do `task-planner` utworzenie plików `task.md`, indeksu `docs/tasks/README.md` i uzupełnienie macierzy śledzenia.
5. Uruchom walidator na `docs/tasks/`. Zaproponuj następny krok: `/bykai:analyze-task <pierwsze zadanie>`.
