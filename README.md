# bykai — uprząż agentowa do budowania projektów od podstaw

**bykai** to wtyczka Claude Code: zestaw skilli, agentów, komend i hooków, które prowadzą projekt od pierwszego pomysłu do przetestowanego, dostarczonego kodu. Proces opiera się na specyfikacji. Testy powstają z kontraktów, nie z kodu. TDD stosujemy tam, gdzie ma sens, a każde zadanie kończy bramka Definition of Done.

```
pomysł ─► burza mózgów ─► PRD ─► stos ─► README/AGENTS.md ─► plan bazy ─► schemat
                                                                            │
wymagania biznesowe ─► SPEC (FR + AC Given/When/Then) ─► zadania (TASK) ◄───┘
                                                              │
               ┌──────────────── dla każdego zadania ─────────┘
               ▼
          analiza ─► plan (kontrakty, AC→test, DoD) ─► RED: testy z kontraktów (izolowany agent)
                                                    ─► GREEN/REFACTOR: implementacja
                                                    ─► e2e (kluczowe funkcje)
                                                    ─► quality-gate: raport DoD ─► PR
```

## Instalacja

W Claude Code:

```
/plugin marketplace add DanielW1/bykai
/plugin install bykai@bykai
```

Lokalnie, podczas rozwijania wtyczki:

```bash
claude --plugin-dir /ścieżka/do/bykai
```

Wymagania: Claude Code oraz Python 3.9+ (walidator dokumentów i hook izolacji testów; tylko biblioteka standardowa).

## Komendy

| Komenda | Co robi | Wynik |
|---------|---------|-------|
| `/bykai:status` | stan projektu w procesie, walidacja artefaktów, następny krok | — |
| `/bykai:brainstorm <temat>` | ustrukturyzowana burza mózgów | `docs/brainstorm/BRAIN-*.md` |
| `/bykai:prd` | dokument wymagań produktowych | `docs/prd.md` |
| `/bykai:stack` | analiza i rekomendacja stosu technologicznego | `docs/tech-stack.md`, `docs/adr/` |
| `/bykai:docs-init` | README i AGENTS.md dla nowego projektu | `README.md`, `AGENTS.md`, `CLAUDE.md` |
| `/bykai:standards [obszar]` | architektura i konwencje per technologia, definiowane w projekcie | `docs/architecture.md`, `docs/standards/*.md` |
| `/bykai:analyze-codebase` | analiza istniejącego projektu + README/AGENTS.md | `docs/codebase/analysis.md`, `README.md`, `AGENTS.md` |
| `/bykai:db-plan` | asystent planowania bazy danych | `docs/database/db-plan.md` |
| `/bykai:db-schema` | schemat bazy i migracje | migracje, `docs/database/schema.md` |
| `/bykai:spec <źródła>` | wymagania biznesowe → specyfikacja funkcjonalna | `docs/specs/SPEC-NNN-*.md` |
| `/bykai:tasks SPEC-NNN` | podział specyfikacji na zadania | `docs/tasks/TASK-NNN-*/task.md` |
| `/bykai:analyze-task TASK-NNN` | pogłębiona analiza zadania | `analysis.md` |
| `/bykai:plan-task TASK-NNN` | plan implementacji z kontraktami i DoD | `plan.md` |
| `/bykai:implement TASK-NNN` | implementacja: RED → GREEN → REFACTOR → e2e → DoD | kod, testy, `dod-report.md` |
| `/bykai:dod TASK-NNN` | weryfikacja Definition of Done | `dod-report.md` |
| `/bykai:review-doc <artefakt>` | niezależna recenzja PRD/SPEC/planu | — |

## Skille

| Skill | Rola |
|-------|------|
| `delivery-process` | **zasady całego procesu**: fazy, artefakty, ID i śledzalność, statusy i bramki, schematy dokumentów, walidator |
| `project-standards` | architektura i konwencje technologiczne definiowane **w projekcie** (zakresy, pierwszeństwo, odkrywanie przez agentów) |
| `engineering-principles` | domyślne, niezależne od technologii zasady implementacji i architektury |
| `testing-strategy` | kiedy TDD, testy ze specyfikacji i kontraktów, izolacja agenta testów, kiedy e2e |
| `code-delivery` | gałęzie, commity, PR, przegląd kodu, Definition of Done |
| `brainstorming`, `prd-authoring`, `tech-stack-analysis`, `project-docs`, `codebase-analysis`, `database-design` | faza odkrywania |
| `spec-authoring`, `task-breakdown` | specyfikacja i dekompozycja |
| `task-analysis`, `implementation-planning`, `tdd-implementation` | realizacja zadania |

## Agenci

| Agent | Odpowiedzialność |
|-------|------------------|
| `brainstorm-facilitator` | generowanie i ocena opcji, zapis sesji |
| `product-manager` | PRD |
| `tech-stack-analyst` | stos technologiczny, ADR |
| `codebase-analyst` | analiza istniejącego kodu |
| `docs-writer` | README.md, AGENTS.md |
| `database-architect` | plan bazy, schemat, migracje |
| `spec-writer` | specyfikacje funkcjonalne |
| `task-planner` | podział na zadania |
| `task-analyst` | analiza zadania |
| `implementation-planner` | plan implementacji i kontrakty |
| `contract-test-writer` | testy unit/integration **tylko z kontraktów i specyfikacji** |
| `e2e-test-writer` | czarnoskrzynkowe testy e2e ze scenariuszy specyfikacji |
| `implementer` | kod produkcyjny (nie modyfikuje testów) |
| `quality-gate` | niezależna weryfikacja DoD z dowodami |
| `artifact-reviewer` | krytyczna recenzja artefaktów |

## Kluczowe zasady

- **Specyfikacja jest źródłem prawdy.** Śledzalność `REQ → FR → AC → TASK → test`; każdy test wskazuje AC, które weryfikuje (`[AC-001.2]`).
- **Testy z kontraktów.** Plan zadania definiuje kontrakty: sygnatury, typy, semantykę błędów i schematy API. Agent testów zna tylko kontrakty i specyfikację. Testy powstają przed implementacją. Hook `test_isolation_guard.py` blokuje agentowi testów dostęp do plików implementacji, dopóki istnieje `.bykai/test-isolation.json`.
- **TDD, gdy uzasadnione.** Obowiązkowe dla logiki biznesowej, publicznych API i poprawek błędów. Pomijane dla dokumentacji, konfiguracji i drobnych zmian, zawsze z uzasadnieniem w planie.
- **E2E dla dużych i ważnych funkcji.** Wymagane dla ścieżek krytycznych, przepływów między modułami oraz obszarów pieniędzy, uprawnień i danych.
- **DoD = ogólne DoD + DoD zadania.** Zadanie wymaga przechodzących testów (unit, e2e), lintu, typechecku i buildu, pokrycia wszystkich AC oraz spełnienia kluczowych wymagań implementacyjnych z planu. Raport sporządza `quality-gate`.
- **Standardy na poziomie projektu.** bykai nie narzuca technologii. Architektura (`docs/architecture.md`) i konwencje per technologia (`docs/standards/*.md`, każdy z zakresem ścieżek) żyją w projekcie i mają pierwszeństwo przed zasadami domyślnymi. AGENTS.md je indeksuje, plan zadania wskazuje obowiązujące standardy, agenci dostają je w briefie, a `quality-gate` sprawdza zgodność.
- **Bramki z udziałem człowieka.** PRD, SPEC i plan zatwierdza człowiek. Poziom autonomii ustawia się w AGENTS.md projektu.

## Schematy dokumentów

Wszystkie artefakty mają frontmatter z polem `type` i obowiązkowe sekcje. Szablony: `skills/delivery-process/references/schemas/`, wypełniony przykład: `skills/delivery-process/references/examples/`. Walidacja:

```bash
python3 skills/delivery-process/scripts/validate_docs.py docs/ [--strict]
```

## Rozwój wtyczki

Zobacz [AGENTS.md](AGENTS.md). Testy:

```bash
python3 -m unittest discover -s tests
claude plugin validate .
```
