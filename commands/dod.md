---
description: Weryfikacja Definition of Done zadania i zapis dod-report.md
argument-hint: "<TASK-NNN>"
---

Zweryfikuj Definition of Done zadania **$ARGUMENTS**.

1. Znajdź `docs/tasks/$ARGUMENTS-*/` (wymagany `plan.md`).
2. Deleguj do agenta `quality-gate`.
3. Przedstaw wynik: `result`, tabelę poleceń, AC bez testów, ustalenia blocker/major i listę „Wymagane działania”.
4. Przy `passed` zaproponuj: aktualizację statusu zadania na `review`, PR według `bykai:code-delivery`. Przy `failed` — zaproponuj powrót do `/bykai:implement $ARGUMENTS` z listą działań.
