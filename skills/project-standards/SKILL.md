---
name: project-standards
description: Warstwa standardów projektu — architektura wybrana w projekcie (docs/architecture.md) oraz konwencje per technologia/obszar (docs/standards/*.md) z zakresem stosowania (globy ścieżek), indeks w AGENTS.md, kolejność pierwszeństwa względem domyślnych zasad bykai i sposób, w jaki agenci odnajdują właściwe standardy dla zmienianych plików. Używaj przy tworzeniu lub aktualizacji standardów, przy zakładaniu projektu, analizie istniejącego kodu oraz zawsze przed planowaniem, pisaniem testów i implementacją, by ustalić obowiązujące konwencje.
---

# Standardy projektu

bykai jest niezależna od technologii. Skille `engineering-principles` i `testing-strategy` zawierają **zasady domyślne**. Konkretna architektura i konwencje dla danej technologii (np. React + TypeScript, FastAPI, Spring, Flutter) są **decyzją projektu** i trafiają do dokumentów w repozytorium projektu.

## Dokumenty

| Dokument | Zawartość | Schemat |
|----------|-----------|---------|
| `docs/architecture.md` | wybrany styl architektury, moduły i ich granice, warstwy i reguły zależności, przepływy, decyzje (link do ADR), odstępstwa od zasad domyślnych | [architecture](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/architecture.md) |
| `docs/standards/<slug>.md` | konwencje jednej technologii lub obszaru: struktura katalogów, nazewnictwo, wzorce z przykładami kodu, obsługa błędów, testy (framework, fixture'y, wzorce), narzędzia, zakazy | [standard](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/standard.md) |
| `docs/adr/ADR-NNN-*.md` | pojedyncze decyzje z uzasadnieniem | `tech-stack-analysis/references/adr-template.md` |

Typowe standardy: `typescript-react.md`, `python-fastapi.md`, `api-rest.md`, `database-postgres.md`, `testing-backend.md`, `testing-e2e-playwright.md`. Podział jest dowolny, ale każdy standard ma **zakres** (`scope`): globy ścieżek, których dotyczy, np. `["apps/web/**", "packages/ui/**"]`.

## Kolejność pierwszeństwa

Od najważniejszego:

1. wyraźne polecenie człowieka w bieżącej rozmowie,
2. zatwierdzona SPEC i plan zadania (w zakresie tego zadania),
3. ADR w statusie `accepted`,
4. `docs/architecture.md`,
5. `docs/standards/*.md` pasujące zakresem do zmienianych plików,
6. AGENTS.md (komendy, zakazy),
7. zasady domyślne bykai (`engineering-principles`, `testing-strategy`, `code-delivery`).

Jeśli projekt nie ma standardu dla danego obszaru, obowiązują zasady domyślne oraz wzorce widoczne w istniejącym kodzie. Agent zgłasza wtedy brak jako propozycję: „brak standardu dla `apps/mobile/**` — warto go utworzyć (`/bykai:standards`)”.

## Odkrywanie standardów przez agentów (obowiązkowe)

AGENTS.md projektu zawiera sekcję `## Standardy projektu`: indeks wszystkich dokumentów z zakresem. To **punkt wejścia**, ale sam link nie wystarczy. Dlatego proces wymusza odczyt w konkretnych miejscach:

1. **Analiza zadania** (`task-analyst`) ustala, których obszarów dotyczy zadanie, i wypisuje pasujące standardy w sekcji „Istniejące wzorce i konwencje”.
2. **Plan** (`implementation-planner`) ma obowiązkową sekcję **„Standardy projektu”** z listą dokumentów obowiązujących w tym zadaniu (ścieżka + zakres + najważniejsze reguły). Walidator sprawdza jej obecność.
3. **Orkiestrator** przekazuje tę listę w briefie każdemu agentowi wykonawczemu. Agent testów dostaje standardy testów, implementer wszystkie.
4. **Agenci** przed rozpoczęciem pracy czytają AGENTS.md i dokumenty z tej listy. Gdy pracują poza planem, dobierają standardy według zakresu zmienianych plików.
5. **`quality-gate`** weryfikuje zgodność zmian ze standardami z planu. Naruszenie standardu to ustalenie o wadze co najmniej `major`.

Algorytm doboru: dla każdego pliku, który zadanie tworzy lub zmienia, wybierz standardy, których `scope` pasuje do ścieżki. Do tego zawsze `docs/architecture.md` i standardy z `scope: ["**"]`.

## Tworzenie i aktualizacja standardów (`/bykai:standards`)

- **Nowy projekt:** po zatwierdzeniu `docs/tech-stack.md` utwórz `docs/architecture.md` i po jednym standardzie na technologię lub warstwę stosu. Treść wynika z wybranych frameworków, ich oficjalnych zaleceń i zasad domyślnych bykai. Konwencje, których jeszcze nie potwierdził kod, oznacz jako `status: draft`.
- **Istniejący projekt:** wydobądź konwencje z kodu (wynik `codebase-analysis`) i opisz to, co **jest**, nie to, co byłoby idealne. Rozbieżności i proponowane zmiany zapisz osobno, w sekcji „Odstępstwa i plan zmian”.
- **W trakcie pracy:** nowy wzorzec przyjęty w zadaniu, który ma obowiązywać dalej, wymaga aktualizacji standardu w tym samym PR (pozycja DoD).
- **Treść standardu:**
  - konkretne reguły i **krótkie przykłady kodu** (✅ tak / ❌ nie), bez ogólników typu „pisz czysty kod”,
  - odwołania do plików wzorcowych w repo (`src/orders/` jako moduł referencyjny),
  - nie przepisuj dokumentacji frameworka, tylko decyzje projektu,
  - długość: jeden standard, czyli 50–300 linii; większy podziel.
- Po zapisie zaktualizuj indeks `## Standardy projektu` w AGENTS.md i uruchom walidator.

## Format indeksu w AGENTS.md

```markdown
## Standardy projektu

Przed planowaniem, testami i implementacją przeczytaj dokumenty pasujące do zmienianych ścieżek.

| Dokument | Zakres | Dotyczy |
|----------|--------|---------|
| [Architektura](docs/architecture.md) | `**` | moduły, warstwy, zależności |
| [TypeScript + React](docs/standards/typescript-react.md) | `apps/web/**` | komponenty, stan, style |
| [Python + FastAPI](docs/standards/python-fastapi.md) | `services/api/**` | endpointy, serwisy, repozytoria |
| [Testy e2e](docs/standards/testing-e2e.md) | `tests/e2e/**` | Playwright, dane testowe |
```
