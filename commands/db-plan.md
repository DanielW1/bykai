---
description: Asystent planowania bazy danych — dialog o danych i wzorcach dostępu, zapis docs/database/db-plan.md z ERD
argument-hint: "[obszar lub uwagi]"
---

Zaplanuj bazę danych. Uwagi: $ARGUMENTS

1. Wczytaj skill `bykai:database-design` (Etap 1). Przeczytaj `docs/prd.md`, `docs/tech-stack.md`, `docs/specs/*`, istniejące modele/migracje.
2. Przedstaw człowiekowi wstępny model pojęciowy (lista encji i relacji, 5–15 linii) i zadaj pytania partiami po 2–4: wolumeny, najczęstsze zapytania, spójność i współbieżność, usuwanie i retencja, dane osobowe, multi-tenancy, audyt.
3. Deleguj do agenta `database-architect` w trybie `plan` z całym zebranym materiałem. Pytania zwrócone przez agenta zadaj człowiekowi i powtórz.
4. Przedstaw diagram ERD, kluczowe decyzje i otwarte pytania. Poproś o akceptację (`status: approved`).
5. Następny krok: `/bykai:db-schema`.
