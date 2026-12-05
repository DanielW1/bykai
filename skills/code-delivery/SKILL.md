---
name: code-delivery
description: Metoda dostarczania kodu w bykai — gałęzie, commity (Conventional Commits), cykl TDD w historii git, pull requesty z checklistą, przegląd kodu i Definition of Done (ogólne DoD + DoD zadania). Używaj przy tworzeniu gałęzi, commitowaniu, przygotowaniu PR, weryfikacji DoD i zamykaniu zadania.
---

# Dostarczanie kodu

## Gałęzie

- Model: **trunk-based** z krótko żyjącymi gałęziami (≤ 2 dni). Gałąź główna zawsze zielona i wdrażalna.
- Jedno zadanie = jedna gałąź = jeden PR. Nazwa: `<rodzaj>/TASK-NNN-<slug>`, gdzie rodzaj ∈ `feat|fix|refactor|chore|docs|test|infra` (zgodny z `kind` zadania).
- Jeśli środowisko narzuca nazwę gałęzi (np. sesja agenta w chmurze) — użyj narzuconej, a ID zadania umieść w commitach i tytule PR.
- Przed rozpoczęciem: aktualna gałąź główna; przed PR: rebase/merge gałęzi głównej i ponowne testy.
- Niedokończone funkcje za flagą funkcji, jeśli muszą trafić do głównej gałęzi.

## Commity

Format **Conventional Commits** z odwołaniem do zadania:

```
<typ>(<zakres>): <opis w trybie rozkazującym, ≤ 72 znaki>

<opcjonalnie: dlaczego, co z AC/BR>

Refs: TASK-012, SPEC-003/AC-002.1
```

Typy: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `build`, `ci`, `perf`. Zmiana łamiąca kompatybilność: `!` po typie + stopka `BREAKING CHANGE:`.

Historia odzwierciedla TDD (zalecane przy `tdd: required`):
1. `test(orders): add contract tests for order placement [RED]` — testy nie przechodzą,
2. `feat(orders): place order with stock validation` — testy przechodzą,
3. `refactor(orders): extract pricing policy` — opcjonalnie.

Zasady: commit atomowy (jedna logiczna zmiana, kompiluje się), żadnych sekretów, plików wygenerowanych lokalnie ani zmian niezwiązanych z zadaniem. Nie przepisujemy opublikowanej historii cudzych gałęzi. Commit/push tylko, gdy człowiek o to prosi lub AGENTS.md projektu na to pozwala (`autonomy`).

## Pull request

Tytuł: `<typ>(<zakres>): <opis> [TASK-NNN]`. Opis według szablonu [references/pr-template.md](references/pr-template.md): cel, odwołania (TASK/SPEC/AC), podsumowanie zmian, sposób testowania, wynik DoD, ryzyka, zrzuty ekranu dla UI. Jeśli repozytorium ma własny szablon PR — użyj go, a brakujące elementy dodaj na końcu.

PR jest mały (orientacyjnie < 400 linii zmian bez testów i plików generowanych). Większy → podziel zadanie.

## Przegląd kodu

Kolejność: (1) zgodność ze SPEC i AC, (2) kontrakty i testy (czy testy sprawdzają zachowanie z AC, czy nie zostały „dopasowane”), (3) architektura i bezpieczeństwo (skill `engineering-principles`), (4) czytelność. Uwagi oznaczamy wagą: **blocker** (musi być poprawione), **major** (powinno), **minor/nit** (opcjonalne).

## Definition of Done

DoD zadania = **DoD ogólne** ([references/dod.md](references/dod.md)) **+ DoD zadania** (sekcja „Definition of Done” w `plan.md`: kluczowe wymagania implementacyjne specyficzne dla zadania).

Weryfikację przeprowadza agent `quality-gate` (komenda `/bykai:dod`) i zapisuje `dod-report.md`. Zadanie może przejść na `review`/`done` dopiero przy `result: passed`. Każda pozycja oznaczona `[x]` w raporcie ma dowód: wynik polecenia, ścieżkę testu lub `plik:linia`.
