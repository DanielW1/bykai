---
name: implementation-planning
description: Przygotowanie planu implementacji zadania TASK-NNN — podejście i decyzje architektoniczne, kontrakty (publiczne API, typy, błędy) jako jedyne wejście dla agenta testów, strategia testów AC→test, decyzja TDD/e2e z uzasadnieniem, reguły izolacji testów, kroki RED/GREEN/REFACTOR, pliki do zmiany, migracje, ryzyka i Definition of Done zadania. Używaj po analizie zadania, przed implementacją.
---

# Plan implementacji zadania

## Warunki wstępne
- `task.md` w statusie `analyzed` z rekomendacją `go` / `go-with-conditions` (inaczej najpierw `/bykai:analyze-task`).
- Przeczytaj: `task.md`, `analysis.md`, odpowiednie fragmenty SPEC, AGENTS.md, skille `engineering-principles` i `testing-strategy`.

## Sekcje planu (schemat [plan](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/plan.md))

### Podejście
Decyzje projektowe z alternatywami i uzasadnieniem; zgodność z warstwami i wzorcami wskazanymi w analizie. Decyzja trudna do odwrócenia → dodatkowo ADR.

### Standardy projektu
Tabela dokumentów obowiązujących w zadaniu (skill `project-standards`): `docs/architecture.md` + standardy, których `scope` pasuje do plików z „Pliki do zmiany” i plików testów, z 1–3 najważniejszymi regułami dla tego zadania. Brak standardów → wpisz „Brak standardów — obowiązują zasady domyślne bykai” i zaproponuj `/bykai:standards`.

### Kontrakty — najważniejsza sekcja
Kontrakt to wszystko, co agent testów musi wiedzieć, by napisać testy **bez czytania implementacji**:
- lokalizacja pliku kontraktu/szkieletu (interfejs, typ, sygnatura, schemat OpenAPI/JSON Schema),
- dokładna sygnatura: nazwy, typy wejścia/wyjścia, wartości zwracane,
- warunki wstępne i końcowe, inwarianty,
- **semantyka błędów**: jaki błąd/kod/typ wyjątku w jakiej sytuacji,
- obserwowalne efekty uboczne (zapis widoczny przez inne API, emitowane zdarzenie, wywołanie portu),
- porty (interfejsy zależności), które testy mogą zastąpić fake'iem — z ich kontraktem,
- dla HTTP: metoda, ścieżka, nagłówki, body request/response, kody statusu, format błędu,
- mapowanie: które AC/BR realizuje kontrakt.

Kontrakt **nie zawiera** algorytmu, struktur wewnętrznych ani prywatnych funkcji. Test sprawdzający, czy kontrakt jest wystarczający: „czy na podstawie samego kontraktu i AC da się napisać kompletne testy?”.

### Strategia testów
Tabela AC/BR/NFR → poziom (unit/integration/e2e) → kontrakt → opis → plik testu. Każde AC z `task.md` musi się w niej znaleźć. Decyzja TDD (`tdd` + `tdd_rationale`) i e2e według `testing-strategy` §3–4.

### Izolacja testów
Blok JSON `{"deny": [...], "allow": [...]}` z globami ścieżek względem korzenia repozytorium:
- `deny` — implementacja: zazwyczaj katalogi kodu źródłowego modułów, których dotyczy zadanie (lub cały `src/**`),
- `allow` — wyjątki: pliki kontraktów/szkieletów, typy, schematy API, helpery testowe.
Orkiestrator przepisze ten blok do `.bykai/test-isolation.json` na czas pisania testów.

### Kroki implementacji
Numerowane, małe, każdy z weryfikacją. Typowy układ przy TDD:
1. Szkielety kontraktów (kompilują się, metody rzucają `NotImplemented`).
2. RED — testy z kontraktów (agent testów).
3. GREEN — kolejne kroki implementacji, każdy wskazuje testy, które mają zacząć przechodzić.
4. REFACTOR.
5. E2E (jeśli `e2e: required`).
6. Dokumentacja.

### Pliki do zmiany, Migracje i dane, Ryzyka i wycofanie
Konkretne ścieżki. Migracje: kompatybilność wsteczna, plan wycofania. „Nie dotyczy”, jeśli brak.

### Definition of Done
Lista kontrolna `- [ ]` **specyficzna dla zadania**: kluczowe wymagania implementacyjne (np. „hasło haszowane argon2id”, „endpoint zwraca 409 przy duplikacie”, „zapytanie listy używa indeksu `idx_orders__customer_id`”, „operacja idempotentna po `request_id`”), NFR do zmierzenia, wymagane e2e. Ogólne DoD z `code-delivery` obowiązuje automatycznie — nie kopiuj go.

## Po zapisie
1. Walidacja planu skryptem z `delivery-process`.
2. Samoocena: czy każde AC ma test? czy kontrakty wystarczą do napisania testów? czy kroki są małe? czy plan nie wykracza poza zakres zadania?
3. `task.md` → `status: planned`; plan `status: draft`. Poproś człowieka o akceptację (`approved`), chyba że `autonomy: high` i rozmiar S.
