---
description: Analiza istniejącego projektu i utworzenie/aktualizacja docs/codebase/analysis.md, README.md oraz AGENTS.md
argument-hint: "[obszar/katalog do skupienia — domyślnie całe repo]"
---

Przeanalizuj istniejący projekt i przygotuj dokumentację. Zakres (puste = całe repozytorium): $ARGUMENTS

1. Wczytaj skill `bykai:codebase-analysis`.
2. Szybka inwentaryzacja (manifesty, struktura, wielkość). Jeśli repozytorium jest duże (wiele modułów/aplikacji) — uruchom równolegle kilku agentów `codebase-analyst` w trybie `area` (po jednym na główny obszar), a następnie jednego w trybie `full`, przekazując mu raporty cząstkowe do syntezy. Dla mniejszego repo — jeden agent w trybie `full`.
3. Przedstaw człowiekowi najważniejsze ustalenia i otwarte pytania; uzupełnij raport o odpowiedzi.
4. Deleguj do agenta `docs-writer` w trybie `existing` (README.md, AGENTS.md, CLAUDE.md). Jeśli pliki istnieją — pokaż proponowane zmiany przed nadpisaniem istotnej treści.
5. Zaproponuj `/bykai:standards` dla obszarów bez standardów (opis faktycznych konwencji per technologia), a następnie:  uzupełnienie `docs/tech-stack.md`/ADR z istniejących decyzji, `/bykai:spec` dla nowych prac, zadania dla krytycznego długu technicznego.
