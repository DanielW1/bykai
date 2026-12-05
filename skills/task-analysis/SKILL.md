---
name: task-analysis
description: Pogłębiona analiza pojedynczego zadania TASK-NNN przed planowaniem — zrozumienie wymagań (AC/BR/NFR), kontekst w kodzie, istniejące wzorce, zależności i wpływ zmian, przypadki brzegowe, ryzyka, luki w specyfikacji oraz rekomendacja go/split/blocked. Używaj przed planem implementacji zadania lub gdy zadanie jest niejasne lub ryzykowne.
---

# Pogłębiona analiza zadania

Cel: usunąć niepewność **przed** planowaniem. Analiza nie projektuje rozwiązania (to robi plan) — zbiera fakty, wskazuje ryzyka i pytania.

## Przebieg

1. **Wymagania** — przeczytaj `task.md`, pełne brzmienie wskazanych AC/BR/NFR w SPEC, powiązane FR (kontekst), słownik, scenariusze E2E. Zapisz zrozumienie własnymi słowami; jeśli nie potrafisz — to jest luka.
2. **Kontekst w kodzie** — znajdź miejsca, których zadanie dotyczy: moduły, publiczne API, modele, migracje, testy, konfiguracja. Używaj Grep/Glob po pojęciach ze słownika i nazwach z SPEC. Dla każdego miejsca: rola, czy będzie zmieniane. (Nowy projekt bez kodu: opisz, gdzie kod powinien powstać według AGENTS.md/architektury.)
3. **Wzorce i standardy** — przeczytaj indeks `## Standardy projektu` w AGENTS.md, `docs/architecture.md` i standardy pasujące zakresem do obszarów zadania; wypisz je z najważniejszymi regułami. Następnie znajdź 1–2 analogiczne, już zrealizowane funkcjonalności; opisz ich strukturę i testy jako wzorzec do naśladowania.
4. **Zależności i wpływ** — kto wywołuje zmieniany kod; zmiany kontraktów publicznych (kompatybilność wsteczna!); migracje danych; wpływ na inne zadania (`docs/tasks/README.md`) i inne SPEC; konfiguracja i uprawnienia.
5. **Przypadki brzegowe** — systematycznie (puste/graniczne wartości, współbieżność, błędy zależności, uprawnienia, idempotencja, strefy czasowe, duże wolumeny). Dla każdego: zachowanie wg SPEC albo **pytanie**.
6. **Ryzyka** — techniczne, wydajnościowe, bezpieczeństwa, danych; z mitygacją.
7. **Luki i pytania** — sprzeczności, braki w AC, nieokreślone błędy. Oznacz, czy blokują. Nie rozstrzygaj sam kwestii biznesowych.
8. **Rekomendacja**:
   - `go` — gotowe do planu,
   - `go-with-conditions` — można planować przy wskazanych założeniach,
   - `split` — zbyt duże/niespójne; zaproponuj podział (nowe TASK z AC),
   - `blocked` — blokujące pytania; ustaw `status: blocked` w task.md.
9. **Zapis**: `docs/tasks/TASK-NNN-<slug>/analysis.md` według schematu [analysis](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/analysis.md); walidacja; `task.md` → `status: analyzed` (lub `blocked`).

## Zasady
- Fakty z odniesieniem `plik:linia`. Hipotezy oznaczone.
- Nie zmieniaj kodu. Wolno uruchamiać testy i bezpieczne polecenia diagnostyczne.
- Zwięźle: analiza ma być przydatna dla planisty, nie wyczerpująca dla samej siebie.
