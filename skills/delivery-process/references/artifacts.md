# Mapa artefaktów, identyfikatorów i konfiguracji

## Struktura katalogów projektu docelowego

```
README.md                      # opis projektu dla ludzi
AGENTS.md                      # instrukcje dla agentów (źródło prawdy)
CLAUDE.md                      # zawiera tylko: @AGENTS.md
docs/
  brainstorm/BRAIN-RRRRMMDD-<slug>.md
  prd.md
  tech-stack.md
  adr/ADR-NNN-<slug>.md        # decyzje architektoniczne
  architecture.md              # architektura wybrana w projekcie
  standards/<slug>.md          # konwencje per technologia/obszar (z zakresem scope)
  database/
    db-plan.md                 # plan bazy (encje, relacje, decyzje)
    schema.md                  # opis wygenerowanego schematu + diagram
  codebase/analysis.md         # analiza istniejącego projektu
  requirements/                # wejściowe dokumenty biznesowe (dowolny format)
  specs/SPEC-NNN-<slug>.md
  tasks/
    README.md                  # indeks zadań, kolejność, zależności
    TASK-NNN-<slug>/
      task.md
      analysis.md
      plan.md
      dod-report.md
.bykai/                        # stan roboczy uprzęży (gitignore)
  test-isolation.json          # aktywna blokada izolacji testów
```

## Identyfikatory

| Prefiks | Znaczenie | Format | Gdzie definiowany |
|---------|-----------|--------|-------------------|
| `REQ` | wymaganie biznesowe ze źródła | `REQ-001` | SPEC → Źródła (nadawane przy ekstrakcji) |
| `G` | cel produktu | `G-01` | PRD |
| `US` | historyjka użytkownika | `US-001` | PRD |
| `SPEC` | specyfikacja funkcjonalna | `SPEC-001` | `docs/specs/` |
| `FR` | wymaganie funkcjonalne | `FR-001` | SPEC (unikalne w obrębie SPEC; globalnie `SPEC-001/FR-001`) |
| `AC` | kryterium akceptacji | `AC-001.1` (FR-001, kryterium 1) | SPEC, pod FR |
| `NFR` | wymaganie niefunkcjonalne | `NFR-001` | SPEC |
| `BR` | reguła biznesowa | `BR-001` | SPEC |
| `TASK` | zadanie | `TASK-001` | `docs/tasks/` (numeracja globalna w projekcie) |
| `ADR` | decyzja architektoniczna | `ADR-001` | `docs/adr/` |

Numeracja jest ciągła i nigdy nie jest używana ponownie (usunięte ID oznaczamy jako `~~FR-004~~ (usunięte w v1.2)`).

## Konwencja odwołań w testach

Każdy test (lub `describe`/klasa testowa) wskazuje kryterium, które weryfikuje — w nazwie albo w komentarzu/tagu:

```ts
// covers: SPEC-001/AC-002.1
it('odrzuca logowanie po 5 nieudanych próbach [AC-002.1]', ...)
```

```python
@pytest.mark.covers("SPEC-001/AC-002.1")
def test_blokuje_konto_po_pieciu_nieudanych_probach(): ...
```

Dzięki temu `quality-gate` może zbudować macierz AC → test (grep po `AC-`).

## Konfiguracja domyślna

Sekcja `## Konfiguracja bykai` w AGENTS.md projektu może nadpisać poniższe wartości (format: lista `klucz: wartość`).

```yaml
docs_dir: docs
autonomy: normal            # low | normal | high
test_command: <z AGENTS.md> # np. npm test / pytest
e2e_command: <z AGENTS.md>  # np. npx playwright test
lint_command: <z AGENTS.md>
typecheck_command: <z AGENTS.md>
coverage_threshold: 80      # % pokrycia linii dla zmienionego kodu domenowego
branch_prefix: feat|fix|chore|docs|refactor
commit_convention: conventional-commits
language: pl                # język dokumentów
```

- `autonomy: low` — agent pyta o akceptację po każdym artefakcie i przed każdym commitem.
- `autonomy: normal` — akceptacja człowieka na bramkach (PRD, SPEC, plan).
- `autonomy: high` — agent może sam zatwierdzić plan zadania rozmiaru S i otworzyć PR; SPEC i PRD zawsze zatwierdza człowiek.
