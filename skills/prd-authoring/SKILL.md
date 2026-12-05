---
name: prd-authoring
description: Przygotowanie dokumentu wymagań produktowych (PRD) — problem, cele z metrykami, persony, zakres MVP, historyjki użytkownika, wymagania niefunkcjonalne, ryzyka, kamienie milowe. Używaj, gdy trzeba stworzyć lub zaktualizować docs/prd.md na podstawie burzy mózgów, notatek lub rozmowy z użytkownikiem.
---

# Tworzenie PRD

PRD odpowiada na pytania **co i dlaczego**, nie **jak**. Szczegółowe zachowanie systemu opisują później specyfikacje (SPEC), a technologie — `tech-stack.md`.

## Przebieg

1. **Zbierz źródła**: `docs/brainstorm/*`, materiały wskazane przez użytkownika, istniejące `docs/prd.md` (aktualizacja → podbij `version`).
2. **Wywiad uzupełniający** — tylko o brakujące elementy, partiami po 2–4 pytania. Bank pytań: [references/question-bank.md](references/question-bank.md).
3. **Szkic** według schematu [prd](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/prd.md):
   - cele `G-NN` z **mierzalną** metryką i wartością docelową,
   - historyjki `US-NNN` w formacie „Jako / Chcę / Aby” z priorytetem MoSCoW,
   - zakres MVP vs. poza zakresem — każda pozycja „poza zakresem” z powodem,
   - NFR mierzalne (nie „szybki”, tylko „p95 < 300 ms”),
   - ryzyka z mitygacją.
4. **Przegląd jakości** (sam sprawdź przed oddaniem):
   - każdy cel ma metrykę; każda historyjka wspiera co najmniej jeden cel,
   - MVP jest naprawdę minimalne (czy da się usunąć jeszcze jedną historyjkę Must?),
   - brak rozwiązań technicznych w wymaganiach,
   - założenia oznaczone jako założenia; brak wymyślonych danych.
5. **Zapis i walidacja**: `docs/prd.md`, status `draft` lub `review`, walidator z `delivery-process`.
6. **Bramka**: poproś człowieka o akceptację (status `approved`). Następne kroki: `/bykai:stack`, potem `/bykai:docs-init`, `/bykai:db-plan`, `/bykai:spec`.
