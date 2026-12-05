---
description: Utworzenie fizycznego schematu bazy i migracji na podstawie zatwierdzonego planu (docs/database/schema.md)
argument-hint: "[narzędzie migracji, jeśli inne niż w stosie]"
---

Wygeneruj schemat bazy danych i migracje. Uwagi: $ARGUMENTS

1. Wczytaj skill `bykai:database-design` (Etap 2). Sprawdź, czy `docs/database/db-plan.md` ma `status: approved`; jeśli nie — zapytaj człowieka, czy kontynuować mimo to.
2. Ustal narzędzie migracji (istniejące w projekcie > `docs/tech-stack.md` > argument).
3. Deleguj do agenta `database-architect` w trybie `schema`.
4. Przedstaw wynik: pliki migracji, wynik weryfikacji (zastosowanie/wycofanie na czystej bazie), odstępstwa od planu.
5. Zaproponuj commit (`feat(db): initial schema` / `feat(db): ...`) zgodnie z `bykai:code-delivery` — wykonaj go tylko za zgodą człowieka.
