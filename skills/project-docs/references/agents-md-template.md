# AGENTS.md

<Jedno zdanie: czym jest projekt. Odnośnik do README.md po szczegóły.>

## Komendy

```bash
<instalacja zależności>
<uruchomienie dev>
<wszystkie testy jednostkowe>
<pojedynczy test, np. npx vitest run path/to/file.test.ts -t "nazwa">
<testy e2e>
<lint>  
<typecheck>
<build>
<migracje: nowa / zastosuj>
```

## Struktura

```
<katalogi z rolą; gdzie domena, gdzie adaptery, gdzie testy>
```

## Standardy projektu

Przed planowaniem, testami i implementacją przeczytaj dokumenty pasujące zakresem do zmienianych ścieżek. Mają pierwszeństwo przed zasadami domyślnymi bykai.

| Dokument | Zakres | Dotyczy |
|----------|--------|---------|
| [Architektura](docs/architecture.md) | `**` | moduły, warstwy, reguły zależności |
| [<Technologia>](docs/standards/<slug>.md) | `<glob>` | <...> |

Brak standardu dla obszaru → zasady domyślne (`bykai:engineering-principles`, `bykai:testing-strategy`) + wzorce z istniejącego kodu.

## Testy

- Szczegóły w standardach testów (patrz wyżej); tu tylko skrót: <framework, lokalizacja>
- Testy wskazują AC w nazwie/tagu: `[AC-001.2]` — patrz skill `bykai:testing-strategy`
- E2E: <narzędzie, lokalizacja, jak przygotować dane>

## Proces

- Specyfikacje: `docs/specs/`, zadania: `docs/tasks/`, plany: `docs/tasks/TASK-*/plan.md`
- Przed implementacją: zadanie musi mieć zatwierdzony plan (`/bykai:plan-task`)
- Implementacja: `/bykai:implement TASK-NNN` (TDD według planu), weryfikacja: `/bykai:dod TASK-NNN`
- Gałęzie, commity, PR: skill `bykai:code-delivery`

## Nie rób

- <np. nie edytuj plików w src/generated/ — generowane przez `make codegen`>
- <np. nie zmieniaj istniejących migracji — dodaj nową>
- Nie commituj sekretów; konfiguracja w `.env` (wzór: `.env.example`)

## Konfiguracja bykai

- docs_dir: docs
- autonomy: normal
- test_command: <...>
- e2e_command: <...>
- lint_command: <...>
- typecheck_command: <...>
- coverage_threshold: 80
- language: pl
