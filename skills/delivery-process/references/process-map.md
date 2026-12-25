# bykai process map (for orchestrators and commands)

The orchestrator's view of the process: phases, artifacts and their schemas, statuses and gates, the flow of a single task. The rules every agent follows are in the skill itself (`../SKILL.md`); this file is read by the main thread that drives commands and pipelines, not preloaded into agents.

## 1. Phases and artifacts

```
PHASE 0 — DISCOVERY (new project)
  /bykai:brainstorm  → docs/brainstorm/BRAIN-<YYYYMMDD>-<slug>.md
  /bykai:prd         → docs/prd.md
  /bykai:stack       → docs/tech-stack.md (+ docs/adr/ADR-NNN-*.md)
  /bykai:docs-init   → README.md, AGENTS.md, CLAUDE.md
  /bykai:standards-init   → docs/architecture.md, docs/standards/*.md (+ index in AGENTS.md)
  /bykai:db-plan     → docs/database/db-plan.md (data model from PRD/specs, traced to requirements)
  /bykai:db-schema   → docs/database/schema.md + schema/migration files in the code

PHASE 0' — EXISTING PROJECT
  /bykai:analyze-codebase → docs/codebase/analysis.md, README.md, AGENTS.md, docs/architecture.md, docs/standards/*.md

PHASE 1 — SPECIFICATION
  docs/requirements/* (business input, any format)
  /bykai:spec        → docs/specs/SPEC-NNN-<slug>.md            [gate: status approved]
  /bykai:db-plan update SPEC-NNN → db-plan.md covers the SPEC   [gate: when Data impact is new/changed]

PHASE 2 — DECOMPOSITION
  /bykai:tasks       → docs/tasks/TASK-NNN-<slug>/task.md (many) + docs/tasks/README.md (index)

PHASE 3 — TASK EXECUTION (loop per TASK)
  /bykai:analyze-task → docs/tasks/TASK-NNN-<slug>/analysis.md
  /bykai:plan-task    → docs/tasks/TASK-NNN-<slug>/plan.md      [gate: status approved]
  /bykai:implement    → code + tests + review-code.md + review-security.md
                        + implementation-notes.md + dod-report.md   (in docs/tasks/TASK-NNN-<slug>/)
  /bykai:review       → code + security review loop on its own (max 3 fix rounds)

ANY TIME
  /bykai:investigate "<issue>" → docs/analyses/YYYY-MM-DD-<slug>.md (findings + recommendation; no code changes)

PIPELINES (run the phases above in sequence; skill delivery-pipeline)
  /bykai:deliver TASK-NNN               → phase 3 for one task
  /bykai:deliver-spec SPEC-NNN          → data model update + phase 2 + phase 3 loop
  /bykai:deliver-requirements <docs>    → phase 1 + data model + phase 2 + phase 3 loop
  --mode step | gated | auto            → docs/runs/RUN-<YYYYMMDD-HHMM>-<slug>.md (run report)
```

`/bykai:status` shows which stage the project is at and what the next step is.

Full map of artifacts, naming and identifiers: [references/artifacts.md](artifacts.md).

## 2. Document schemas

Every process artifact has YAML frontmatter with a `type` field and a mandatory set of `##` sections. The schemas (templates to copy) are in `schemas/`:

| type | File | Template |
|------|------|----------|
| `brainstorm` | `docs/brainstorm/BRAIN-*.md` | [schemas/brainstorm.md](schemas/brainstorm.md) |
| `prd` | `docs/prd.md` | [schemas/prd.md](schemas/prd.md) |
| `tech-stack` | `docs/tech-stack.md` | [schemas/tech-stack.md](schemas/tech-stack.md) |
| `architecture` | `docs/architecture.md` | [schemas/architecture.md](schemas/architecture.md) |
| `standard` | `docs/standards/*.md` | [schemas/standard.md](schemas/standard.md) |
| `db-plan` | `docs/database/db-plan.md` | [schemas/db-plan.md](schemas/db-plan.md) |
| `spec` | `docs/specs/SPEC-*.md` | [schemas/spec.md](schemas/spec.md) |
| `task` | `docs/tasks/TASK-*/task.md` | [schemas/task.md](schemas/task.md) |
| `analysis` | `docs/tasks/TASK-*/analysis.md` | [schemas/analysis.md](schemas/analysis.md) |
| `plan` | `docs/tasks/TASK-*/plan.md` | [schemas/plan.md](schemas/plan.md) |
| `review` | `docs/tasks/TASK-*/review-code.md`, `review-security.md` | [schemas/review.md](schemas/review.md) |
| `implementation-notes` | `docs/tasks/TASK-*/implementation-notes.md` | [schemas/implementation-notes.md](schemas/implementation-notes.md) |
| `dod-report` | `docs/tasks/TASK-*/dod-report.md` | [schemas/dod-report.md](schemas/dod-report.md) |
| `investigation` | `docs/analyses/YYYY-MM-DD-<slug>.md` | [schemas/investigation.md](schemas/investigation.md) |

A filled-in example (SPEC → TASK → plan with contracts and test isolation): `examples/`.

Machine-readable schema definition: `schemas.json`. **After saving any artifact, run the validator:**

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/validate_docs.py docs/specs/SPEC-001-login.md
python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/validate_docs.py docs/            # whole directory
```

The validator checks the frontmatter (required fields, allowed values, ID format), the presence of sections and content rules (e.g. every `FR` has at least one `AC`). A validation error = the artifact is not ready.

**Orchestrator helper** — `python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/bykai_tool.py <command>` replaces hand-made awk/sed/python edits of artifacts (it preserves line endings and never introduces CRLF): `isolation-on <plan>` / `isolation-off` (test isolation lock from the plan), `approve <doc> --by WHO` (status + `approved_by`), `add-low <notes> …` (LOW finding row), `run-log <report> …` (run report stage row), `test-run record|check` (full-run evidence with the commit SHA), `context-pack TASK-NNN [--for red|full]` (per-task context pack), `deliver TASK-NNN --summary … [--run RUN-…]` (close a task after a passed DoD), `resolve-finding <notes> --text-match … --by <commit>`, `full-run [--side …]` (configured full run, machine-load rerun, record), `lf-check [--staged] [--fix]`, `plan-drift TASK-NNN` (prefetched plan vs. changes since `base_commit`). Run it with `--help` for the options. On Windows use `python` or `py -3` instead of `python3`.

## 3. Statuses and gates

| Artifact | Statuses | Gate to the next phase |
|----------|----------|------------------------|
| PRD | `draft → review → approved` | `approved` before the specification |
| SPEC | `draft → review → approved` (`superseded`) | `approved` before `/bykai:tasks` |
| Data model (`db-plan.md`) | `draft → review → approved` | covers (in `specs:`) every SPEC with `**Data impact:** new/changed` before `/bykai:tasks` for that SPEC; `approved` before `/bykai:db-schema` |
| TASK | `todo → analyzed → planned → in-progress → review → done` (`blocked`); `todo → planned` with a combined analysis + plan | `planned` before implementation |
| Plan | `draft → approved` | `approved` before `/bykai:implement` |
| Review (code, security) | `changes-requested → approved` (`escalated` after round 3) | both `approved`, or `escalated` and reported, before the DoD |
| DoD report | `passed` / `failed` | `passed` before PR / `done` |

The `approved` status is set by a **human** (or by an agent on the human's explicit instruction). An agent may set at most `review` and ask for approval. If the project's AGENTS.md defines `autonomy: high`, the agent may approve the plan of a size S task by itself — but never a specification.

**What gets reviewed.** The independent review (`implementation-review`: code + security) applies to **code**. Task analyses and implementation plans are not reviewed by a separate agent — the author's self-check and the validator are enough; their quality is enforced by the code review and the DoD. `/bykai:review-doc` remains available on request for any artifact.

**Exception — pipeline `auto` mode.** A human who starts a pipeline with an explicit `--mode auto` gives standing approval for that run: an artifact may be set to `approved` with `approved_by: auto (RUN-…)` once `artifact-reviewer` reports no HIGH/MEDIUM issues (SPEC, db-plan) or, for a task plan, once it passes the validator and the planner's self-check. This applies only to artifacts created or touched by that run, never weakens the other gates (green tests, review loop, DoD) and is recorded in the run report. Rules: `${CLAUDE_PLUGIN_ROOT}/skills/delivery-pipeline/SKILL.md`.

## 4. Flow of a single task

1. **Analysis** (`task-analyst`, skill `task-analysis`) → `analysis.md`.
2. **Plan** (`implementation-planner`, skill `implementation-planning`) → `plan.md`: contracts with Test setup, test strategy, isolation, steps, task DoD.

   **Combined analysis + plan** — one stage, one agent (`implementation-planner`, analysis as the plan's `## Analysis` section, `analysis: inline`) when **all** hold: size S or M; a known area (an analogous feature/pattern already exists in the code); no permissions, authentication, personal data, money or data migration; the task changes no stored data (no new or changed entity, attribute or migration); no open questions in the SPEC touching the task. Otherwise (size L, security- or data-sensitive, new area) the two stages stay separate. The orchestrator decides and records the decision (run report or the plan).
3. **Implementation to delivery** — skill `tdd-implementation`, the canonical flow: context packs, skeleton, RED (isolated test agent), GREEN, refactor, e2e, review loop (skill `implementation-review`), the single full run, DoD (`quality-gate`), delivery (`bykai_tool.py deliver`, skill `code-delivery`).
