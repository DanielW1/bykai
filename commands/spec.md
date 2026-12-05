---
description: Przekształcenie dokumentów wymagań biznesowych w specyfikację funkcjonalną SPEC-NNN (FR, AC Given/When/Then, BR, NFR, E2E)
argument-hint: "<ścieżki dokumentów wymagań lub opis obszaru>"
---

Utwórz (lub zaktualizuj) specyfikację funkcjonalną. Źródła/obszar: $ARGUMENTS

1. Wczytaj skill `bykai:spec-authoring`. Jeśli nie wskazano źródeł — użyj `docs/requirements/` i `docs/prd.md`; jeśli ich brak, zapytaj człowieka o materiał.
2. Sprawdź istniejące `docs/specs/` (numeracja, unikanie duplikacji, aktualizacja vs. nowa SPEC).
3. Deleguj do agenta `spec-writer`. Przy wielu obszarach agent może utworzyć kilka SPEC.
4. Deleguj do agenta `artifact-reviewer` recenzję każdej SPEC; problemy blocker/major przekaż `spec-writer` do poprawy (max 2 rundy).
5. Przedstaw człowiekowi: listę SPEC, liczbę FR/AC, założenia i **otwarte pytania** pogrupowane. Zbierz odpowiedzi, przekaż je `spec-writer` do naniesienia.
6. Gdy brak otwartych pytań i człowiek akceptuje — ustaw `status: approved` i uruchom walidator.
7. Następny krok: `/bykai:tasks SPEC-NNN`.
