---
description: Pogłębiona analiza zadania przed planowaniem (analysis.md z rekomendacją go/split/blocked)
argument-hint: "<TASK-NNN>"
---

Przeanalizuj zadanie **$ARGUMENTS**.

1. Znajdź `docs/tasks/$ARGUMENTS-*/task.md`. Jeśli nie istnieje — wyświetl listę zadań z `docs/tasks/README.md` i zakończ.
2. Deleguj do agenta `task-analyst`.
3. Przedstaw rekomendację, ryzyka i pytania. Pytania blokujące zadaj człowiekowi; odpowiedzi nanieś do `analysis.md` (a jeśli zmieniają wymagania — zaproponuj aktualizację SPEC).
4. Przy `split` — zaproponuj nowe zadania i po akceptacji utwórz je przez agenta `task-planner`.
5. Następny krok przy `go`: `/bykai:plan-task $ARGUMENTS`.
