---
description: Implementacja zadania według zatwierdzonego planu — kontrakty, testy z kontraktów (RED), kod (GREEN), refaktor, e2e, weryfikacja DoD
argument-hint: "<TASK-NNN>"
---

Zaimplementuj zadanie **$ARGUMENTS**.

Wczytaj skill `bykai:tdd-implementation` i wykonaj go krok po kroku jako orkiestrator, delegując do agentów `contract-test-writer`, `implementer`, `e2e-test-writer` i `quality-gate`. Kluczowe zasady:

- Zatrzymaj się, jeśli `plan.md` nie ma `status: approved` (chyba że człowiek wyraźnie zgodził się na implementację w tej rozmowie).
- Na czas pisania testów utwórz `.bykai/test-isolation.json` z sekcji „Izolacja testów” planu (dodaj `"task": "$ARGUMENTS"`) i usuń go po zakończeniu tej fazy — także gdy faza zakończy się błędem.
- Agentowi testów przekazuj tylko: SPEC/AC, sekcje planu Kontrakty/Strategia testów/Izolacja testów, pliki kontraktów, konwencje testów.
- Implementer nie zmienia testów; spory rozstrzygasz według skilla.
- Zadanie kończy się dopiero raportem DoD z `result: passed` (max 3 iteracje poprawek, potem eskalacja).
- Commity zgodnie z `bykai:code-delivery`; push i PR tylko na prośbę człowieka lub przy `autonomy: high`.

Na końcu przedstaw podsumowanie: zrealizowane kroki, testy i pokrycie AC, wynik DoD, odstępstwa od planu, propozycje poza zakresem.
