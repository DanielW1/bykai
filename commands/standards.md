---
description: Utworzenie lub aktualizacja standardów projektu — docs/architecture.md i docs/standards/<technologia>.md z zakresem stosowania oraz indeks w AGENTS.md
argument-hint: "[technologia/obszar, np. 'typescript-react apps/web/**' — puste = wszystkie ze stosu]"
---

Utwórz lub zaktualizuj standardy projektu. Zakres (puste = architektura + wszystkie technologie ze stosu): $ARGUMENTS

1. Wczytaj skill `bykai:project-standards`. Przeczytaj AGENTS.md (sekcja `## Standardy projektu`), `docs/tech-stack.md`, `docs/adr/*`, istniejące `docs/architecture.md` i `docs/standards/*`.
2. Ustal tryb: **nowy projekt** (brak istotnego kodu → standardy z wybranego stosu) albo **istniejący** (konwencje wydobyte z kodu; jeśli brak `docs/codebase/analysis.md`, deleguj najpierw do agenta `codebase-analyst` w trybie `area` dla obszarów z zakresu).
3. Zaproponuj człowiekowi listę dokumentów z zakresami (globy) i zapytaj o preferencje tam, gdzie stos dopuszcza kilka konwencji (max 4 pytania na rundę).
4. Deleguj do agenta `docs-writer` w trybie `standards` z ustaleniami: zapis `docs/architecture.md`, `docs/standards/<slug>.md`, aktualizacja indeksu w AGENTS.md, walidacja.
5. Przedstaw wynik; po akceptacji człowieka ustaw `status: approved` w zaakceptowanych dokumentach.
