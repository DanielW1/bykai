---
name: delivery-process
description: Zasady całego procesu wytwórczego bykai — od pomysłu, przez PRD, specyfikację funkcjonalną, podział na zadania, analizę i plan implementacji, po implementację z testami (TDD), weryfikację DoD i dostarczenie kodu. Używaj zawsze, gdy pracujesz w dowolnej fazie procesu, tworzysz lub czytasz artefakty z katalogu docs/ (PRD, SPEC, TASK, plan), musisz ustalić, co jest następnym krokiem, albo walidujesz dokument względem schematu.
---

# Proces dostarczania bykai

Ten skill jest „konstytucją” uprzęży. Pozostałe skille opisują poszczególne kroki; tutaj są reguły, które obowiązują zawsze.

## 1. Zasady nadrzędne

1. **Specyfikacja jest źródłem prawdy.** Kod i testy wynikają ze specyfikacji, nigdy odwrotnie. Jeśli kod i specyfikacja się rozjeżdżają — najpierw poprawiamy specyfikację (z decyzją człowieka), potem kod.
2. **Śledzalność end-to-end.** Każdy element ma identyfikator i wskazuje źródło: `REQ → FR/NFR/BR → AC → TASK → test`. Test, który nie wskazuje AC (albo NFR/BR), jest podejrzany. AC bez testu to luka.
3. **Testy z kontraktów, nie z kodu.** Testy pisze osobny agent, który zna wyłącznie specyfikację i kontrakty (sygnatury, typy, schematy API, semantykę błędów). Nie widzi implementacji. Szczegóły: skill `testing-strategy`.
4. **TDD tam, gdzie ma sens.** Logika biznesowa, reguły domenowe, publiczne API, transformacje danych, poprawki błędów → TDD. Dokumentacja, konfiguracja, drobne zmiany kosmetyczne, scaffolding, spike → bez TDD (z uzasadnieniem w planie).
5. **Bramki jakości.** Nie przechodzimy dalej, dopóki poprzedni artefakt nie ma właściwego statusu (patrz §4). Implementacja kończy się dopiero po pozytywnym raporcie DoD.
6. **Małe kroki.** Jedno zadanie = jedna gałąź = jeden PR. Zadanie rozmiaru L dzielimy, zanim zaczniemy planować.
7. **Pytaj zamiast zgadywać.** Niejasności zapisujemy w sekcji „Otwarte pytania” i eskalujemy do człowieka. Nie wymyślamy wymagań biznesowych.
8. **Dokumenty są zwięzłe i sprawdzalne.** Każde wymaganie musi być weryfikowalne (mierzalne, testowalne). Unikamy słów „szybko”, „intuicyjnie”, „itp.” bez kryterium.

## 1a. Kontekst projektu (obowiązuje każdego agenta)

bykai jest niezależna od technologii. Architektura i konwencje technologiczne są definiowane **na poziomie projektu** (skill `project-standards`):
`docs/architecture.md`, `docs/standards/*.md` (każdy z zakresem `scope`), ADR oraz indeks `## Standardy projektu` w AGENTS.md.

Przed pracą nad kodem lub planem każdy agent: (1) czyta AGENTS.md, (2) ustala zmieniane ścieżki, (3) czyta `docs/architecture.md` i standardy, których `scope` pasuje do tych ścieżek. W fazie realizacji zadania obowiązującą listę standardów określa sekcja „Standardy projektu” w `plan.md`, a orkiestrator przekazuje ją w briefie. Pierwszeństwo: polecenie człowieka > SPEC/plan > ADR > architecture.md > standardy > AGENTS.md > zasady domyślne bykai.

## 2. Fazy i artefakty

```
FAZA 0 — ODKRYWANIE (nowy projekt)
  /bykai:brainstorm  → docs/brainstorm/BRAIN-<RRRRMMDD>-<slug>.md
  /bykai:prd         → docs/prd.md
  /bykai:stack       → docs/tech-stack.md (+ docs/adr/ADR-NNN-*.md)
  /bykai:docs-init   → README.md, AGENTS.md, CLAUDE.md
  /bykai:standards   → docs/architecture.md, docs/standards/*.md (+ indeks w AGENTS.md)
  /bykai:db-plan     → docs/database/db-plan.md
  /bykai:db-schema   → docs/database/schema.md + pliki schematu/migracji w kodzie

FAZA 0' — ISTNIEJĄCY PROJEKT
  /bykai:analyze-codebase → docs/codebase/analysis.md, README.md, AGENTS.md, docs/architecture.md, docs/standards/*.md

FAZA 1 — SPECYFIKACJA
  docs/requirements/* (wejście biznesowe, dowolny format)
  /bykai:spec        → docs/specs/SPEC-NNN-<slug>.md            [bramka: status approved]

FAZA 2 — DEKOMPOZYCJA
  /bykai:tasks       → docs/tasks/TASK-NNN-<slug>/task.md (wiele) + docs/tasks/README.md (indeks)

FAZA 3 — REALIZACJA ZADANIA (pętla per TASK)
  /bykai:analyze-task → docs/tasks/TASK-NNN-<slug>/analysis.md
  /bykai:plan-task    → docs/tasks/TASK-NNN-<slug>/plan.md      [bramka: status approved]
  /bykai:implement    → kod + testy + docs/tasks/TASK-NNN-<slug>/dod-report.md
  /bykai:dod          → ponowna weryfikacja DoD (dowolnie często)
```

`/bykai:status` pokazuje, na jakim etapie jest projekt i co jest następnym krokiem.

Pełna mapa artefaktów, nazewnictwa i identyfikatorów: [references/artifacts.md](references/artifacts.md).

## 3. Schematy dokumentów

Każdy artefakt procesu ma frontmatter YAML z polem `type` i obowiązkowy zestaw sekcji `##`. Schematy (szablony do kopiowania) są w `references/schemas/`:

| type | Plik | Szablon |
|------|------|---------|
| `brainstorm` | `docs/brainstorm/BRAIN-*.md` | [schemas/brainstorm.md](references/schemas/brainstorm.md) |
| `prd` | `docs/prd.md` | [schemas/prd.md](references/schemas/prd.md) |
| `tech-stack` | `docs/tech-stack.md` | [schemas/tech-stack.md](references/schemas/tech-stack.md) |
| `architecture` | `docs/architecture.md` | [schemas/architecture.md](references/schemas/architecture.md) |
| `standard` | `docs/standards/*.md` | [schemas/standard.md](references/schemas/standard.md) |
| `db-plan` | `docs/database/db-plan.md` | [schemas/db-plan.md](references/schemas/db-plan.md) |
| `spec` | `docs/specs/SPEC-*.md` | [schemas/spec.md](references/schemas/spec.md) |
| `task` | `docs/tasks/TASK-*/task.md` | [schemas/task.md](references/schemas/task.md) |
| `analysis` | `docs/tasks/TASK-*/analysis.md` | [schemas/analysis.md](references/schemas/analysis.md) |
| `plan` | `docs/tasks/TASK-*/plan.md` | [schemas/plan.md](references/schemas/plan.md) |
| `dod-report` | `docs/tasks/TASK-*/dod-report.md` | [schemas/dod-report.md](references/schemas/dod-report.md) |

Wypełniony przykład (SPEC → TASK → plan z kontraktami i izolacją testów): `references/examples/`.

Maszynowa definicja schematów: `references/schemas.json`. **Po zapisaniu każdego artefaktu uruchom walidator:**

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/validate_docs.py docs/specs/SPEC-001-logowanie.md
python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/validate_docs.py docs/            # cały katalog
```

Walidator sprawdza frontmatter (wymagane pola, dozwolone wartości, format ID), obecność sekcji i reguły treści (np. każdy `FR` ma co najmniej jedno `AC`). Błąd walidacji = artefakt nie jest gotowy.

## 4. Statusy i bramki

| Artefakt | Statusy | Bramka do następnej fazy |
|----------|---------|--------------------------|
| PRD | `draft → review → approved` | `approved` przed specyfikacją |
| SPEC | `draft → review → approved` (`superseded`) | `approved` przed `/bykai:tasks` |
| TASK | `todo → analyzed → planned → in-progress → review → done` (`blocked`) | `planned` przed implementacją |
| Plan | `draft → approved` | `approved` przed `/bykai:implement` |
| DoD report | `passed` / `failed` | `passed` przed PR / `done` |

Status `approved` nadaje **człowiek** (albo agent na wyraźne polecenie człowieka). Agent może ustawić najwyżej `review` i poprosić o akceptację. Jeśli AGENTS.md projektu definiuje `autonomy: high`, agent może sam zatwierdzić plan zadania rozmiaru S — ale nigdy specyfikacji.

## 5. Przepływ jednego zadania (skrót)

1. **Analiza** (`task-analyst`): rozumienie wymagań, kontekst w kodzie, wpływ, ryzyka, pytania.
2. **Plan** (`implementation-planner`): podejście, **kontrakty**, strategia testów (AC → test), decyzja TDD/e2e, kroki, DoD zadania, reguły izolacji testów.
3. **Implementacja** (skill `tdd-implementation`):
   1. kontrakty → szkielety (sygnatury/typy bez logiki),
   2. `contract-test-writer` pisze testy z AC + kontraktów (izolowany od implementacji) → **RED**,
   3. `implementer` pisze minimalny kod → **GREEN**, potem refaktor; nie modyfikuje testów,
   4. dla funkcji krytycznych `e2e-test-writer` pisze testy e2e z scenariuszy specyfikacji,
   5. `quality-gate` weryfikuje DoD i zapisuje `dod-report.md`.
4. **Dostarczenie** (skill `code-delivery`): commity, PR z checklistą DoD, status `review`/`done`.

## 6. Reguły zmian w trakcie

- Odkrycie w trakcie implementacji, że specyfikacja jest błędna/niekompletna → zatrzymaj się, dopisz pytanie do `Otwarte pytania` w SPEC, ustaw zadanie na `blocked`, zgłoś człowiekowi.
- Zmiana zatwierdzonej specyfikacji → nowa wersja (`version` +1 w części minor/major), wpis w `Historia zmian`, przegląd zadań, których dotyczy zmiana.
- Test „nie przechodzi, bo jest zły” → implementer **nie poprawia testu sam**. Zgłasza rozbieżność; test poprawia `contract-test-writer` po weryfikacji z kontraktem/specyfikacją.

## 7. Konfiguracja per projekt

AGENTS.md projektu może zawierać sekcję `## Konfiguracja bykai` nadpisującą domyślne wartości (ścieżki, komendy testów, poziom autonomii, próg pokrycia). Zawsze ją przeczytaj przed rozpoczęciem pracy. Domyślne wartości: [references/artifacts.md](references/artifacts.md#konfiguracja-domyślna).
