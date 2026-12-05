---
type: plan
task: TASK-001
spec: SPEC-001
status: draft            # draft | approved
tdd: required            # required | recommended | not-applicable
tdd_rationale: <dlaczego TDD jest / nie jest uzasadnione>
e2e: not-required        # required | not-required
---

# Plan implementacji TASK-001

## Cel i zakres
<Krótko; odwołanie do task.md i analysis.md.>

## Podejście
<Decyzje projektowe i architektoniczne, alternatywy i powód wyboru. Odwołania do ADR i zasad z engineering-principles.>

## Standardy projektu
<Dokumenty standardów obowiązujące w tym zadaniu — dobrane według zakresu (scope) zmienianych plików; przekazywane w briefie agentom testów i implementacji. Jeśli projekt ich nie ma: "Brak standardów — obowiązują zasady domyślne bykai".>
| Dokument | Zakres | Najważniejsze reguły dla zadania |
|----------|--------|----------------------------------|
| docs/architecture.md | `**` | <...> |
| docs/standards/<slug>.md | `<glob>` | <...> |

## Kontrakty
<Jedyne źródło wiedzy dla agenta piszącego testy. Publiczne interfejsy, które powstaną lub zmienią się: sygnatury funkcji/metod, typy wejścia/wyjścia, endpointy (metoda, ścieżka, request, response, kody błędów), zdarzenia, warunki wstępne/końcowe, semantyka błędów, efekty uboczne obserwowalne z zewnątrz. BEZ szczegółów wewnętrznej implementacji.>

### K-1: <nazwa kontraktu>
- **Lokalizacja:** `src/.../plik.ts` (plik kontraktu/szkieletu)
- **Sygnatura:**
  ```
  <sygnatura / schemat>
  ```
- **Warunki wstępne:** <...>
- **Warunki końcowe:** <...>
- **Błędy:** <typ błędu → kiedy>
- **Realizuje:** AC-001.1, BR-001

## Strategia testów
| AC / BR / NFR | Poziom (unit/integration/e2e) | Kontrakt | Opis testu | Plik testu |
|---------------|-------------------------------|----------|------------|------------|
| AC-001.1 | unit | K-1 | | |

## Izolacja testów
<Ścieżki, których agent piszący testy NIE może czytać (implementacja), i wyjątki (pliki kontraktów, helpery testowe).>
```json
{ "deny": ["src/**"], "allow": ["src/**/contracts/**", "src/**/*.types.ts"] }
```

## Kroki implementacji
1. **Szkielety kontraktów** — <pliki>; kompilują się, logika rzuca NotImplemented.
2. **RED** — testy z kontraktów (contract-test-writer).
3. **GREEN** — <krok implementacyjny> — przechodzą testy: <...>
4. **REFACTOR** — <co uporządkować>
5. **E2E** — <jeśli dotyczy>
6. **Dokumentacja** — <README/AGENTS.md/ADR, jeśli dotyczy>

## Pliki do zmiany
| Plik | Zmiana | Krok |
|------|--------|------|

## Migracje i dane
<Migracje, seed, kompatybilność wsteczna, plan wycofania. "Nie dotyczy", jeśli brak.>

## Ryzyka i wycofanie
<Co może pójść źle, jak wycofać (rollback, feature flag).>

## Definition of Done
<Ogólne DoD (skill code-delivery) obowiązuje zawsze. Tu tylko kryteria specyficzne dla zadania — kluczowe wymagania implementacji, które reviewer ma sprawdzić.>
- [ ] Wszystkie AC z sekcji „Strategia testów” mają przechodzące testy
- [ ] <kluczowe wymaganie implementacyjne, np. "hasła haszowane argon2id">
- [ ] <NFR, np. "zapytanie korzysta z indeksu idx_...">
