---
description: Analiza i rekomendacja stosu technologicznego na podstawie PRD (docs/tech-stack.md + ADR)
argument-hint: "[preferencje/ograniczenia, np. 'zespół zna TypeScript, hosting w AWS']"
---

Przeprowadź analizę stosu technologicznego. Dodatkowe preferencje/ograniczenia: $ARGUMENTS

1. Wczytaj skill `bykai:tech-stack-analysis`. Sprawdź `docs/prd.md` (zalecany status `approved`; jeśli brak PRD — uprzedź, że rekomendacja będzie mniej trafna, i zbierz wymagania w rozmowie).
2. Jeśli brak kluczowych informacji (kompetencje zespołu, hosting, budżet, skala, platformy) — zapytaj człowieka (max 4 pytania).
3. Deleguj do agenta `tech-stack-analyst` z PRD, odpowiedziami i preferencjami.
4. Przedstaw rekomendację (tabela stosu, kompromisy, ADR) i poproś o akceptację lub zmiany.
5. Po akceptacji: `status: approved` w `docs/tech-stack.md`, ADR → `accepted`. Następne kroki: `/bykai:docs-init`, `/bykai:standards`.
