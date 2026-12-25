# bykai — an agent harness for building projects from scratch

**bykai** is a Claude Code plugin: a set of skills, agents, commands and hooks that take a project from the first idea to tested, delivered code. The process is specification-driven. Tests are written from contracts, not from code. We use TDD where it makes sense, and every task ends with a Definition of Done gate.

```
idea ─► brainstorm ─► PRD ─► stack ─► README/AGENTS.md ─► db plan ─► schema
                                                                           │
business requirements ─► SPEC (FR + AC Given/When/Then) ─► tasks (TASK) ◄──┘
                                                              │
               ┌──────────────── for each task ───────────────┘
               ▼
          analysis ─► plan (contracts, AC→test, DoD) ─► RED: tests from contracts (isolated agent)
                                                     ─► GREEN/REFACTOR: implementation
                                                     ─► e2e (key features)
                                                     ─► code review ∥ security review (≤ 3 fix rounds)
                                                     ─► quality-gate: DoD report ─► PR
```

## Installation

In Claude Code:

```
/plugin marketplace add DanielW1/bykai
/plugin install bykai@bykai
```

Locally, while developing the plugin:

```bash
claude --plugin-dir /path/to/bykai
```

Requirements: Claude Code and Python 3.9+ (document validator and test isolation hook; standard library only).

The hook finds the interpreter by itself (`python3`, then `python`, then the Windows launcher `py -3`), so it also works on Windows, where the python.org installer provides `python` and `py` but no `python3`. If no Python 3.9+ is found, the hook lets calls through, except for the isolated test agents during the RED phase, which are refused. On Windows, run the validator with `python` or `py -3` instead of `python3`, and turn off the `python.exe` / `python3.exe` App execution aliases if they open the Microsoft Store.

## Commands

| Command | What it does | Output |
|---------|--------------|--------|
| `/bykai:status` | project state in the process, artifact validation, next step | — |
| `/bykai:brainstorm <topic>` | structured brainstorming | `docs/brainstorm/BRAIN-*.md` |
| `/bykai:prd` | product requirements document | `docs/prd.md` |
| `/bykai:stack` | technology stack analysis and recommendation | `docs/tech-stack.md`, `docs/adr/` |
| `/bykai:docs-init` | README and AGENTS.md for a new project | `README.md`, `AGENTS.md`, `CLAUDE.md` |
| `/bykai:standards-init [area]` | architecture and per-technology conventions, defined in the project | `docs/architecture.md`, `docs/standards/*.md` |
| `/bykai:analyze-codebase` | analysis of an existing project + README/AGENTS.md | `docs/codebase/analysis.md`, `README.md`, `AGENTS.md` |
| `/bykai:db-plan [update SPEC-NNN]` | data model assistant: derives the model from the PRD/specs (relational or NoSQL), traced to requirements; `update` brings it in line with new/changed specs | `docs/database/db-plan.md` |
| `/bykai:db-schema` | database schema and migrations | migrations, `docs/database/schema.md` |
| `/bykai:spec <sources>` | business requirements → functional specification | `docs/specs/SPEC-NNN-*.md` |
| `/bykai:tasks SPEC-NNN` | breaking a specification down into tasks | `docs/tasks/TASK-NNN-*/task.md` |
| `/bykai:investigate "<issue>"` | investigation of an issue described in words: code context, impact, options, risks, recommendation; no code changes | `docs/analyses/YYYY-MM-DD-<slug>.md` |
| `/bykai:analyze-task TASK-NNN` | in-depth task analysis | `analysis.md` |
| `/bykai:plan-task TASK-NNN` | implementation plan with contracts and DoD | `plan.md` |
| `/bykai:implement TASK-NNN` | implementation: RED → GREEN → REFACTOR → e2e → review → DoD | code, tests, review reports, `implementation-notes.md`, `dod-report.md` |
| `/bykai:review TASK-NNN` | code review + security review loop (HIGH/MEDIUM fixed, LOW noted, max 3 rounds) | `review-code.md`, `review-security.md`, `implementation-notes.md` |
| `/bykai:review-doc <artifact>` | independent review of a PRD/SPEC/db-plan on request (task analyses and plans are not reviewed in the normal flow) | — |

### Pipelines — the whole process in one command

| Command | What it does |
|---------|--------------|
| `/bykai:deliver TASK-NNN` | one task end-to-end: analysis → plan → implementation (TDD) → code + security review → DoD |
| `/bykai:deliver-spec SPEC-NNN` | a whole specification: data model update → task breakdown → every task in turn |
| `/bykai:deliver-requirements <docs>` | from a requirements document: specification(s) → data model → tasks → every task in turn |

Options: `--mode step|gated|auto`, `--max-tasks N`, `--pr`, `--resume RUN-…`, `--profile balanced|economy|quality|inherit` (also accepted by every command that delegates to agents). Modes:

- `step` — pause after every stage and wait for the human,
- `gated` (default) — pause only at the approval gates (SPEC, data model, breakdown, plan) and on escalations,
- `auto` — no human involvement: artifacts are approved by `artifact-reviewer` (`approved_by: auto (RUN-…)`), open questions become recorded assumptions or deferred requirements, and the run stops safely on repeated failures or a red test suite.

Every run writes a report to `docs/runs/RUN-*.md` (stages, tasks, auto-decisions, assumptions, unresolved findings, next steps) and can be resumed.

## Skills

| Skill | Role |
|-------|------|
| `delivery-process` | **rules of the whole process**: principles, project context, artifacts and validation, change rules, configuration; process map (phases, statuses and gates, schemas, task flow) in `references/process-map.md` |
| `standards-init` | architecture and technology conventions defined **in the project** (scopes, precedence, discovery by agents) |
| `engineering-principles` | default, technology-agnostic implementation and architecture principles |
| `testing-strategy` | when to use TDD, tests from the specification and contracts, test agent isolation, when to use e2e |
| `code-delivery` | branches, commits, PRs, code review, Definition of Done |
| `brainstorming`, `prd-authoring`, `tech-stack-analysis`, `project-docs`, `codebase-analysis`, `database-design` | discovery phase |
| `spec-authoring`, `task-breakdown` | specification and decomposition into tasks by business outcome (SQL and server in one task; large tasks split into increments in the plan) |
| `implementation-review` | post-implementation code + security review loop, severity HIGH/MEDIUM/LOW, max 3 fix rounds |
| `task-analysis`, `implementation-planning`, `tdd-implementation` | task delivery |
| `model-routing` | tool-agnostic model selection: role → tier (`deep`/`standard`/`light`), profiles, escalation, tier → model adapter per tool |
| `delivery-pipeline` | running the phases in sequence for a task, a SPEC or a requirements document; modes step/gated/auto, run report, resume |

## Agents

| Agent | Responsibility |
|-------|----------------|
| `brainstorm-facilitator` | generating and evaluating options, writing up the session |
| `product-manager` | PRD |
| `tech-stack-analyst` | technology stack, ADRs |
| `codebase-analyst` | analysis of existing code |
| `docs-writer` | README.md, AGENTS.md |
| `database-architect` | data model (create/update, any paradigm), schema, migrations |
| `spec-writer` | functional specifications |
| `task-planner` | task breakdown |
| `task-analyst` | task analysis |
| `implementation-planner` | implementation plan and contracts |
| `contract-test-writer` | unit/integration tests **only from contracts and the specification** |
| `e2e-test-writer` | black-box e2e tests from specification scenarios |
| `implementer` | production code (does not modify tests) |
| `code-reviewer` | code review: SPEC/contract conformance, test integrity, architecture, standards, quality |
| `security-reviewer` | security review: threat model, OWASP-oriented checks, dependency audit |
| `quality-gate` | independent DoD verification with evidence |
| `artifact-reviewer` | critical review of artifacts |

## Project configuration

bykai reads its settings from a `## bykai configuration` section in the **project's** `AGENTS.md` (a `key: value` list). Every key is optional; missing keys use the defaults below. `/bykai:docs-init` and `/bykai:analyze-codebase` create the section for you.

```markdown
## bykai configuration

- docs_dir: docs
- autonomy: normal
- run_mode: gated
- model_profile: balanced
- model_tool: claude-code
- model_map: deep=opus, standard=sonnet, light=haiku
- model_overrides: implementer=deep
- test_command: npm test
- test_commands.targeted: npx vitest run {files}
- test_commands.perf: npx vitest run --project perf --no-file-parallelism
- test_commands.full_app: npm test && npm run lint && npx tsc --noEmit
- test_commands.rerun: npx vitest run --maxWorkers=1 {files}
- e2e_command: npx playwright test
- lint_command: npm run lint
- typecheck_command: npx tsc --noEmit
- coverage_threshold: 80
- communication_language: pl
- document_language: en
```

| Key | Default | Meaning |
|-----|---------|---------|
| `docs_dir` | `docs` | where process artifacts live |
| `autonomy` | `normal` | `low` (ask after every artifact and commit), `normal` (human approves PRD, SPEC, plan), `high` (agent may approve the plan of a size S task and open a PR) |
| `run_mode` | `gated` | default `--mode` of the pipeline commands: `step`, `gated`, `auto` |
| `model_profile` | `balanced` | model profile, see below |
| `model_tool` | `claude-code` | tool that runs the harness; selects the tier → model adapter |
| `model_map` | adapter default | tier → model, e.g. `deep=opus, standard=sonnet, light=haiku` |
| `model_overrides` | none | per-role tier, e.g. `implementer=deep, docs-writer=standard` |
| `test_command`, `e2e_command`, `lint_command`, `typecheck_command` | from AGENTS.md | commands used by the agents and the DoD (`test_command` = the full suite) |
| `test_commands.targeted` | derived from `test_command` | runs selected test files (`{files}` = paths); used while working instead of the full suite |
| `test_commands.perf` | none | timing tests for NFRs, run sequentially in their own run |
| `test_commands.full_<side>` | `test_command` + lint + typecheck | the full-run chain of one side (`full_app`, `full_sql`, …) for `bykai_tool.py full-run` |
| `test_commands.rerun` | none | rerun of timed-out unchanged test files with fewer workers (`{files}` = paths) |
| `coverage_threshold` | `80` | % line coverage required for changed domain code |
| `communication_language` | `pl` | language for talking to the human |
| `document_language` | `en` | language of document prose (headings, IDs and code are always English) |

Full list: `skills/delivery-process/references/artifacts.md` (section "Default configuration").

### Model selection

Each agent role has a capability tier — `deep` (spec, analysis, plan, data model, stack, security review), `standard` (implementation, tests, code and artifact review, breakdown, DoD) or `light` (docs). The profile adjusts the tiers:

| Profile | Effect |
|---------|--------|
| `balanced` | tiers as defined per role (default) |
| `economy` | every role one tier lower, never below its floor (spec, plan, data model and security never drop to `light`) |
| `quality` | every role on `deep` |
| `inherit` | no routing — every agent runs on the session's model |

Precedence: `--profile` on the command line > `model_profile` > `balanced`; `model_overrides` set single roles. Security-sensitive tasks (authentication, permissions, personal data, secrets, cryptography), the third review round and retries after a failure are escalated one tier automatically; task size alone never is.

**Changing the models.** For Claude Code the default map is `deep=opus, standard=sonnet, light=haiku` (aliases that always point to the newest model, so nothing needs updating on new releases); use these aliases in `model_map`. For another tool or model family set `model_tool` to its name and `model_map` to the identifiers that tool accepts — map by capability, never give a higher tier a weaker model, and use `inherit` if the tool cannot pick a model per agent. Details: skill `model-routing`.

## Key principles

- **The specification is the source of truth.** Traceability `REQ → FR → AC → TASK → test`; every test names the AC it verifies (`[AC-001.2]`).
- **Tests from contracts.** The task plan defines contracts: signatures, types, error semantics and API schemas. The plan also says how a test enters the system (Test setup: system under test, fakes, data, context, a reference test). The test agent never sees the implementation under test, meaning the files the task creates or changes; the rest of the code base stays readable as surroundings. Tests are written before the implementation. The `test_isolation_guard.py` hook blocks reads of the denied files while `.bykai/test-isolation.json` exists.
- **TDD when justified.** Mandatory for business logic, public APIs and bug fixes. Skipped for documentation, configuration and minor changes, always with a rationale in the plan.
- **E2E for large and important features.** Required for critical paths, cross-module flows, and areas involving money, permissions and data.
- **Requirements-driven data model.** Every SPEC declares its data impact (`none | new | changed`); the data model plan traces each entity, rule and index to US/FR/BR/NFR and lists the specs it covers. A spec that changes data cannot be broken into tasks until the model is updated — the validator and `/bykai:status` flag the gap.
- **Review before the DoD.** Every task gets a code review and a security review. Each report has an overall assessment and findings graded HIGH/MEDIUM/LOW. HIGH and MEDIUM must be fixed; LOW is recorded in `implementation-notes.md`. At most 3 fix rounds — anything still open is escalated and listed in the final summary to the human.
- **DoD = general DoD + task DoD.** A task requires passing tests (unit, e2e), lint, typecheck and build, coverage of all AC, and fulfilment of the key implementation requirements from the plan. The report is produced by `quality-gate`.
- **Project-level standards.** bykai does not impose technologies. The architecture (`docs/architecture.md`) and per-technology conventions (`docs/standards/*.md`, each with a path scope) live in the project and take precedence over the default principles. AGENTS.md indexes them, the task plan names the applicable standards, agents receive them in their brief, and `quality-gate` checks compliance.
- **Cost-aware, tool-agnostic model routing.** Each agent role has a capability tier (`deep` for specs, plans, data model and security; `standard` for implementation, tests and reviews; `light` for docs). The project maps tiers to the models of the tool it uses (`model_tool`, `model_map`; built-in Claude Code adapter: opus/sonnet/haiku), picks a profile (`balanced`, `economy`, `quality`, `inherit`) and the orchestrator escalates the tier for security-sensitive or failing work. Switching tool or model family means changing the mapping, not the process.
- **Fast feedback, one proof.** Agents run only the affected tests while working. At the end of GREEN they add the tests of dependent modules and a project-wide lint + typecheck. The full suite runs once per task, after the review loop, recorded with its commit SHA; the DoD reuses that run. Analysis and plan of small, low-risk tasks are one stage; the next task can be analysed and planned while the current one is implemented; agents read a per-task context pack instead of whole documents.
- **Human-in-the-loop gates.** The PRD, SPEC and plan are approved by a human. The autonomy level and the default pipeline mode (`run_mode`) are set in the project's AGENTS.md; an explicit `--mode auto` lets a pipeline run without the human, with every automatic decision recorded in the run report.
- **Language.** Communication with the human follows `communication_language` from the project's bykai configuration (default: `pl`, Polish); document prose follows `document_language` (default: `en`); headings, frontmatter, identifiers, code and commit messages are always English.

## Document schemas

All artifacts have frontmatter with a `type` field and mandatory sections. Templates: `skills/delivery-process/references/schemas/`, a filled-in example: `skills/delivery-process/references/examples/`. Validation:

```bash
python3 skills/delivery-process/scripts/validate_docs.py docs/ [--strict]
```

## Orchestrator helper

`skills/delivery-process/scripts/bykai_tool.py` (Python 3.9+, standard library) does the mechanical edits the orchestrator used to do with awk/sed — keeping each file's line endings (no CRLF slips in):

| Command | What it does |
|---------|--------------|
| `isolation-on <plan.md>` / `isolation-off` | test isolation lock `.bykai/test-isolation.json` from the plan's "Test isolation" JSON |
| `approve <doc> --by WHO` | `status: approved` + `approved_by` |
| `add-low <implementation-notes.md> --id … --source … --location … --issue …` | LOW finding row |
| `run-log <run-report.md> --stage … --target … --result … [--tokens N --duration D]` | numbered Stage log row, with the agent's tokens and duration |
| `stats <run-report.md>` | calls, tokens and duration per stage and per task |
| `test-run record --result … --command … [--notes …]` / `test-run check` | full-run evidence with the commit SHA; exit 0 = reusable (only docs changed) |
| `context-pack TASK-NNN [--for red\|full]` | per-task pack: ACs/BRs/NFRs, relevant db-plan part, plan contracts |
| `deliver TASK-NNN --summary … [--run RUN-…] [--status done\|review]` | closes a task after a passed DoD: task status, final notes (placeholders removed), task index, run report rows; validates and prints the files to commit |
| `resolve-finding <notes> --text-match … --by <commit>` | moves an unresolved finding to Decisions with the fix commit |
| `full-run [--side NAME\|all] [--notes …]` | runs `test_commands.full_<side>`, logs to `.bykai/runs/`, reruns timeouts in unchanged files (`test_commands.rerun`), records the run |
| `lf-check [--staged] [--fix] [PATH …]` | finds and fixes CRLF in changed or staged files (respects `.gitattributes`) |
| `plan-drift TASK-NNN [--since REF]` | compares a prepared plan's files, contract symbols and Test setup paths with the changes since `base_commit`; exit 1 = drift |

## Plugin development

See [AGENTS.md](AGENTS.md). Tests:

```bash
python3 -m unittest discover -s tests
claude plugin validate .
```

## License

[MIT](LICENSE)
