---
name: project-docs
description: Generowanie i aktualizacja README.md (dla ludzi) oraz AGENTS.md (instrukcje dla agentów AI, z CLAUDE.md wskazującym na AGENTS.md) — zarówno dla nowego projektu (na podstawie PRD i stosu), jak i dla istniejącego (na podstawie analizy kodu). Używaj, gdy trzeba utworzyć, odświeżyć lub poprawić README albo AGENTS.md.
---

# README.md i AGENTS.md

## Podział odpowiedzialności

| | README.md | AGENTS.md |
|-|-----------|-----------|
| Odbiorca | człowiek (nowy członek zespołu, użytkownik) | agent AI pracujący w repo |
| Cel | zrozumieć, uruchomić, używać | pracować poprawnie bez zgadywania |
| Ton | opisowy, zwięzły | rozkazujący, precyzyjny, sprawdzalny |
| Treść | czym jest projekt, jak uruchomić, jak współtworzyć | dokładne komendy, struktura, konwencje, zakazy, proces |

`CLAUDE.md` zawiera tylko linię `@AGENTS.md` (plus ewentualne uwagi specyficzne dla Claude), żeby uniknąć duplikacji.

## Tryby

### A. Nowy projekt (`/bykai:docs-init`)
Wejście: `docs/prd.md`, `docs/tech-stack.md`, `docs/adr/*`, `docs/database/*` (jeśli są). Komendy (install, dev, test, lint, build) wyprowadź ze stosu; jeśli projekt nie ma jeszcze kodu — oznacz komendy jako planowane (`<!-- do potwierdzenia po scaffoldingu -->`) i zaproponuj zadanie scaffoldingu.

### B. Istniejący projekt (`/bykai:analyze-codebase`)
Wejście: `docs/codebase/analysis.md` (skill `codebase-analysis`). **Każda komenda w AGENTS.md musi być zweryfikowana** — znaleziona w `package.json`/`Makefile`/`pyproject.toml`/CI i, jeśli to bezpieczne, uruchomiona. Nie wymyślaj komend. Jeśli README/AGENTS.md już istnieją — aktualizuj, zachowując wartościową treść autorów; pokaż różnice.

### C. Standardy (`/bykai:standards`)
Tworzenie `docs/architecture.md` i `docs/standards/*.md` według skilla `project-standards`, aktualizacja indeksu w AGENTS.md. W trybach A i B zaproponuj ten krok, jeśli standardów brak.

## Szablony
- README: [references/readme-template.md](references/readme-template.md)
- AGENTS.md: [references/agents-md-template.md](references/agents-md-template.md)

## Zasady pisania AGENTS.md

1. **Komendy na początku**, w blokach kodu, dokładnie takie, jakie należy uruchomić (w tym uruchomienie pojedynczego testu).
2. **Konkret zamiast ogólników**: „Testy w `tests/unit/<moduł>/test_*.py`, fixture'y w `tests/conftest.py`” zamiast „pisz dobre testy”.
3. **Zakazy z powodem**: „Nie edytuj `src/generated/` — generowane przez `make codegen`”.
4. **Odwołania zamiast kopiowania** — linkuj do `docs/`, ADR i skilli bykai zamiast przepisywać ich treść.
5. **Sekcja `## Standardy projektu`** — indeks `docs/architecture.md` i `docs/standards/*` z zakresem (format w skillu `project-standards`). AGENTS.md nie powiela treści standardów — tylko je indeksuje.
6. **Sekcja `## Konfiguracja bykai`** z wartościami dla uprzęży (komendy testów, e2e, lint, typecheck, próg pokrycia, autonomia) — patrz `delivery-process/references/artifacts.md`.
7. Zwięzłość: AGENTS.md czytany jest w każdej sesji — celuj w ≤ 200 linii; szczegóły w `docs/`.
8. Po zapisie: sprawdź, czy wszystkie ścieżki i komendy istnieją (Glob/Bash), i popraw rozbieżności.
