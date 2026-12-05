---
name: tdd-implementation
description: Orkiestracja implementacji zadania według zatwierdzonego planu — szkielety kontraktów, testy pisane przez izolowanego agenta znającego tylko kontrakty (RED), implementacja (GREEN), refaktoryzacja, testy e2e dla kluczowych funkcji, weryfikacja Definition of Done przez quality-gate i przygotowanie dostarczenia. Używaj przy realizacji zadania z docs/tasks/ (komenda /bykai:implement).
---

# Implementacja z TDD — orkiestracja

Główny wątek (Ty) jest **orkiestratorem**: nie piszesz sam testów ani logiki, tylko prowadzisz pętlę, delegując do agentów i pilnując bramek. Wyjątek: zadania `tdd: not-applicable` rozmiaru S możesz zrealizować sam, nadal kończąc weryfikacją DoD.

## 0. Warunki wstępne (sprawdź, zatrzymaj się, jeśli niespełnione)
- `plan.md` ma `status: approved` (lub wyraźną zgodę człowieka w tej rozmowie).
- Zależności z `depends_on` mają status `done`.
- Drzewo robocze czyste; gałąź zgodnie z `code-delivery` (utwórz, jeśli trzeba).
- Komendy testów/lint z AGENTS.md (`## Konfiguracja bykai`) działają — uruchom pełny zestaw testów, by znać stan wyjściowy. Czerwone testy na starcie zgłoś przed rozpoczęciem.
- `task.md` → `status: in-progress`.

## 1. Szkielety kontraktów
Utwórz pliki z sekcji „Kontrakty” planu: typy, interfejsy, sygnatury z ciałem rzucającym `NotImplemented` (lub odpowiednikiem), schematy API. Kod się kompiluje/importuje. Commit: `chore(<zakres>): add contract skeletons` (lub połącz z commitem testów).

Przy `tdd: not-applicable` → przejdź do kroku 3 (implementacja) i 5 (DoD).

## 2. RED — testy z kontraktów (agent `contract-test-writer`)
1. Utwórz `.bykai/test-isolation.json` z bloku JSON sekcji „Izolacja testów” planu, dodając pole `"task": "TASK-NNN"`. Upewnij się, że `.bykai/` jest w `.gitignore`.
2. Wywołaj agenta `contract-test-writer` z briefem zawierającym **wyłącznie**:
   - ścieżkę SPEC i listę AC/BR/NFR zadania,
   - ścieżkę `plan.md` z poleceniem czytania tylko sekcji: Kontrakty, Strategia testów, Izolacja testów,
   - ścieżki plików kontraktów/szkieletów,
   - standardy z sekcji „Standardy projektu” planu (zwłaszcza testowe) i lokalizację helperów/fixture'ów,
   - komendę uruchomienia testów.
   **Nie** przekazuj treści implementacji, podejścia ani kroków implementacyjnych.
3. Po zakończeniu: usuń `.bykai/test-isolation.json`.
4. Zweryfikuj RED: uruchom nowe testy — muszą **nie przechodzić z powodu asercji / NotImplemented**, a nie błędów składni/importu. Każde AC ze strategii ma test (grep po `AC-`).
5. Jeśli agent zgłosił luki w kontraktach → uzupełnij plan (sekcja Kontrakty, wpis w planie) i powtórz krok 2 dla brakujących testów.
6. Commit: `test(<zakres>): add contract tests for TASK-NNN [RED]`.

## 3. GREEN — implementacja (agent `implementer`)
1. Wywołaj `implementer` z: ścieżką planu (całość), analizy, SPEC, listą standardów z planu, listą testów do zazielenienia, komendami.
2. Zasady dla implementera (zawarte w jego definicji): minimalny kod do przejścia testów, kroki planu po kolei, **zakaz modyfikacji testów** z fazy RED, zgodność z `engineering-principles`.
3. Jeśli implementer zgłasza, że test jest błędny: oceń zgłoszenie względem SPEC i kontraktu.
   - test niezgodny ze SPEC/kontraktem → `contract-test-writer` poprawia test (znów z izolacją),
   - test zgodny, kontrakt niewystarczający/błędny → aktualizacja planu (Kontrakty), potem testy, potem kod,
   - SPEC niejasna/błędna → `task.md: blocked`, pytanie do człowieka. Stop.
4. Po GREEN: pełny zestaw testów, lint, typecheck. Commit(y): `feat(<zakres>): ... ` z `Refs: TASK-NNN`.

## 4. REFACTOR i E2E
1. Refaktor (implementer) bez zmiany zachowania; testy zielone. Commit `refactor(...)`, jeśli były zmiany.
2. Jeśli `e2e: required`: wywołaj `e2e-test-writer` ze scenariuszami `E2E-n` ze SPEC, AC zadania, opisem publicznych punktów wejścia (URL-e, endpointy, komendy CLI — z kontraktów) i standardami e2e z planu/AGENTS.md. Agent pisze testy czarnoskrzynkowe; uruchom je. Niepowodzenie → diagnoza: błąd implementacji (implementer) vs. błąd testu (e2e-test-writer) vs. środowisko.
3. Commit: `test(<zakres>): add e2e tests for E2E-n`.

## 5. Weryfikacja DoD (agent `quality-gate`)
1. Wywołaj `quality-gate` z ID zadania. Agent uruchamia polecenia, buduje macierz AC→test, przegląda diff względem planu i zasad, ocenia DoD ogólne + DoD zadania i zapisuje `dod-report.md`.
2. `result: failed` → wróć do odpowiedniego kroku (testy/implementacja/dokumentacja) z listą „Wymagane działania”. Maksymalnie 3 iteracje; potem eskalacja do człowieka z raportem.
3. `result: passed` → krok 6.

## 6. Dostarczenie
1. Dokumentacja: README/AGENTS.md/ADR, jeśli plan tego wymaga; uzupełnij macierz śledzenia w SPEC.
2. `task.md` → `status: review`. Zaktualizuj `docs/tasks/README.md`.
3. Push i PR według `code-delivery` (tylko jeśli człowiek o to prosi lub `autonomy: high`). Opis PR z szablonu, z wynikiem DoD.
4. Podsumowanie dla człowieka: co zrobiono, testy (liczba, AC pokryte), wynik DoD, odstępstwa od planu, otwarte kwestie.

## Zasady pętli
- Każde odstępstwo od planu zapisz w `plan.md` (sekcja „Podejście” → „Odstępstwa w trakcie realizacji”) z powodem.
- Nie rozszerzaj zakresu. Znalezione problemy spoza zadania → propozycja nowego TASK.
- Nigdy nie wyłączaj ani nie „poluzowuj” testu, by uzyskać zielony wynik.
