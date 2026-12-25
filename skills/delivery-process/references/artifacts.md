# Map of artifacts, identifiers and configuration

## Target project directory structure

```
README.md                      # project description for humans
AGENTS.md                      # instructions for agents (source of truth)
CLAUDE.md                      # contains only: @AGENTS.md
docs/
  brainstorm/BRAIN-YYYYMMDD-<slug>.md
  prd.md
  tech-stack.md
  adr/ADR-NNN-<slug>.md        # architecture decisions
  architecture.md              # architecture chosen for the project
  standards/<slug>.md          # conventions per technology/area (with a scope)
  database/
    db-plan.md                 # database plan (entities, relationships, decisions)
    schema.md                  # description of the generated schema + diagram
  codebase/analysis.md         # analysis of an existing project
  requirements/                # input business documents (any format)
  specs/SPEC-NNN-<slug>.md
  runs/RUN-YYYYMMDD-HHMM-<slug>.md  # pipeline run reports (/bykai:deliver*)
  tasks/
    README.md                  # task index, order, dependencies
    TASK-NNN-<slug>/
      task.md
      analysis.md
      plan.md
      review-code.md           # code review report (updated every round)
      review-security.md       # security review report
      implementation-notes.md  # deviations, decisions, LOW findings, unresolved findings
      dod-report.md
.ai/
  analyses/YYYY-MM-DD-<slug>.md  # investigations of issues described in words (/bykai:investigate), committed
.bykai/                        # harness working state (gitignore)
  test-isolation.json          # active test isolation lock
  last-full-run.json           # last recorded full test run (commit SHA, result) — bykai_tool.py test-run
  context/TASK-NNN-{full,red}.md  # per-task context packs — bykai_tool.py context-pack
```

## Identifiers

| Prefix | Meaning | Format | Where defined |
|--------|---------|--------|---------------|
| `REQ` | business requirement from a source | `REQ-001` | SPEC → Sources (assigned during extraction) |
| `G` | product goal | `G-01` | PRD |
| `US` | user story | `US-001` | PRD |
| `SPEC` | functional specification | `SPEC-001` | `docs/specs/` |
| `FR` | functional requirement | `FR-001` | SPEC (unique within the SPEC; globally `SPEC-001/FR-001`) |
| `AC` | acceptance criterion | `AC-001.1` (FR-001, criterion 1) | SPEC, under the FR |
| `NFR` | non-functional requirement | `NFR-001` | SPEC |
| `BR` | business rule | `BR-001` | SPEC |
| `TASK` | task | `TASK-001` | `docs/tasks/` (global numbering in the project) |
| `CR` / `SR` | code / security review finding | `CR-01` | review-code.md / review-security.md |
| `RUN` | pipeline run | `RUN-20260101-0900-spec-001` | `docs/runs/` |
| `ADR` | architecture decision | `ADR-001` | `docs/adr/` |

Numbering is continuous and IDs are never reused (removed IDs are marked as `~~FR-004~~ (removed in v1.2)`).

## Test reference convention

Every test (or `describe`/test class) points to the criterion it verifies — in its name or in a comment/tag:

```ts
// covers: SPEC-001/AC-002.1
it('rejects login after 5 failed attempts [AC-002.1]', ...)
```

```python
@pytest.mark.covers("SPEC-001/AC-002.1")
def test_locks_account_after_five_failed_attempts(): ...
```

This lets `quality-gate` build the AC → test matrix (grep for `AC-`).

## Default configuration

The `## bykai configuration` section in the project's AGENTS.md may override the values below (format: a `key: value` list).

```yaml
docs_dir: docs
autonomy: normal            # low | normal | high
run_mode: gated             # default pipeline mode: step | gated | auto
model_profile: balanced     # balanced | economy | quality | inherit (skill model-routing)
model_tool: claude-code     # tool that runs the harness; selects the tier→model adapter
model_map: <adapter default> # e.g. deep=opus, standard=sonnet, light=haiku
model_overrides: <none>     # e.g. implementer=deep, docs-writer=standard
test_command: <from AGENTS.md> # full suite, e.g. npm test / pytest
test_commands.targeted: <derived> # selected files; {files} = paths, e.g. npx vitest run {files} / pytest {files}
test_commands.perf: <none>  # timing tests, run sequentially, e.g. npx vitest run --project perf --no-file-parallelism
test_commands.full_<side>: <none> # full-run chain of one side, steps joined with &&, e.g. full_app: npm test && npm run lint && npx tsc --noEmit
test_commands.rerun: <none> # machine-load rerun of timed-out unchanged files, {files} = paths, e.g. npx vitest run --maxWorkers=1 {files}
e2e_command: <from AGENTS.md>  # e.g. npx playwright test
lint_command: <from AGENTS.md>
typecheck_command: <from AGENTS.md>
coverage_threshold: 80      # % line coverage for changed domain code
branch_prefix: feat|fix|chore|docs|refactor
commit_convention: conventional-commits
communication_language: pl  # language for talking to the human
document_language: en       # language of document prose
```

Headings, frontmatter, identifiers, code and commit messages are always in English, regardless of `document_language`.

- `autonomy: low` — the agent asks for approval after every artifact and before every commit.
- `autonomy: normal` — human approval at the gates (PRD, SPEC, plan).
- `autonomy: high` — the agent may approve the plan of a size S task by itself and open a PR; SPEC and PRD are always approved by a human.
- `test_command` / `test_commands.targeted` / `test_commands.perf` — the test run policy (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`, `${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/timing-tests.md`): targeted runs while working, the full suite once per task after the review loop; timing tests in their own sequential run. `test_commands.full_<side>` (e.g. `full_app`, `full_sql`) defines what `bykai_tool.py full-run --side <side>|all` runs; without them it runs `test_command`, `lint_command` and `typecheck_command`.
- `run_mode` — default `--mode` of `/bykai:deliver`, `/bykai:deliver-spec`, `/bykai:deliver-requirements`. `auto` as a default is allowed but discouraged; an explicit `--mode auto` on the command line is the usual way to run without the human.
