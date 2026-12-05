---
name: task-breakdown
description: Podział zatwierdzonej specyfikacji SPEC na zadania implementacyjne TASK-NNN — pionowe wycinki dostarczające wartość, rozmiar S/M, zależności, kolejność, wstępna decyzja TDD/e2e, indeks zadań i uzupełnienie macierzy śledzenia. Używaj po zatwierdzeniu specyfikacji, przy planowaniu iteracji lub ponownym podziale zbyt dużego zadania.
---

# Podział specyfikacji na zadania

## Warunki wstępne
- SPEC w statusie `approved` (inaczej: zatrzymaj się i poinformuj człowieka).
- Przeczytaj AGENTS.md, `docs/tech-stack.md`, `docs/tasks/README.md` (numeracja jest globalna — kontynuuj od najwyższego istniejącego `TASK-NNN`).

## Zasady podziału

1. **Pionowe wycinki** — zadanie dostarcza obserwowalne zachowanie end-to-end (np. „rejestracja z walidacją e-maila: API + logika + zapis”), a nie warstwę („zrób wszystkie encje”). Wyjątki: zadania fundamentowe (`infra`/`chore`: scaffolding, CI, schemat bazy), gdy są potrzebne przez wiele wycinków.
2. **Rozmiar** S (< 0,5 dnia) lub M (0,5–2 dni). L jest niedozwolone — dziel dalej (po AC, po regułach, po ścieżce pozytywnej/błędach, po wariantach).
3. **Kompletność** — każde AC ze SPEC jest przypisane do dokładnie jednego zadania. Każde NFR i BR do co najmniej jednego. Sprawdź to na końcu tabelą.
4. **Niezależność** — minimalizuj zależności; wskaż je jawnie w `depends_on`. Brak cykli.
5. **Kolejność** — fundamenty → ścieżka krytyczna (najważniejsze ścieżki użytkownika, MVP Must) → Should → Could. Zadania ryzykowne technicznie wcześnie (lub poprzedzone `spike`).
6. **Testy** — wstępne `tdd` według tabeli z `testing-strategy` §3; `e2e: required` dla zadania, które domyka scenariusz `E2E-n` ze SPEC (zazwyczaj ostatnie zadanie ścieżki), albo osobne zadanie testów e2e po zbudowaniu ścieżki.
7. **Tytuł** — czasownik + rezultat obserwowalny („Zablokuj konto po 5 nieudanych logowaniach”).

## Przebieg

1. Wypisz wszystkie AC/BR/NFR ze SPEC.
2. Zaproponuj podział (tabela: ID, tytuł, AC, rozmiar, zależności, tdd, e2e) i **pokaż go człowiekowi przed zapisem**, jeśli `autonomy` ≠ `high`.
3. Utwórz `docs/tasks/TASK-NNN-<slug>/task.md` według schematu [task](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/task.md), status `todo`.
4. Zaktualizuj `docs/tasks/README.md` — indeks: tabela zadań (ID, tytuł, SPEC, status, rozmiar, zależności) i graf zależności (mermaid `graph TD`).
5. Uzupełnij kolumnę TASK w „Macierzy śledzenia” SPEC.
6. Walidacja wszystkich nowych `task.md`. Sprawdź pokrycie: lista AC bez zadania musi być pusta.
7. Następny krok: `/bykai:analyze-task TASK-NNN` dla pierwszego zadania bez niezałatwionych zależności.
