# Changelog

All notable changes to the bykai plugin. Versions follow SemVer; before 1.0 a backward-incompatible change to the document schemas bumps the minor version.

## 0.14.0

### Added
- `/bykai:investigate "<issue>"` — investigates an issue described in words (agent `task-analyst` in investigation mode: code context, impact, options, risks, open questions) and saves `docs/analyses/YYYY-MM-DD-<slug>.md` with a recommendation (`no-action`, `task`, `spec`, `brainstorm`, `blocked`). Changes no code or project documentation. New document schema `investigation`.

## 0.13.0

### Added — measurement
- Run report Stage log gains `Tokens` and `Duration` columns; `bykai_tool.py run-log --tokens N --duration D` records the agent's usage after every delegation, `bykai_tool.py stats <report>` sums calls, tokens and duration per stage and per task. Baseline for further optimisation.

### Changed — one source per rule, leaner context
- `tdd-implementation` is the canonical flow of a task (about 40% shorter); special cases (disputed test, failures outside the task, failed DoD, resuming) moved to `references/special-cases.md`. `deliver`, `implement`, `review`, the process map and the pipeline refer to it instead of restating it.
- Agents no longer restate skill rules (test-run policy, RED rules); reviewers read the context pack and **never run the full suite** (the code reviewer used to run it every round).
- Restated criteria of the combined analysis + plan replaced by pointers to the process map.
- New budget tests: agent body + preloaded skills under 34000 chars; `tdd-implementation` and `delivery-pipeline` size limits.

### Removed
- `/bykai:dod` — the DoD is the last step of `/bykai:implement` and `/bykai:deliver`; `/bykai:implement` resumes at the DoD (e.g. after the human accepted findings).

## 0.12.0

### Changed — task breakdown by business outcome
- A task is one functionality or business effect, delivered through every layer it needs: the SQL part (schema, migrations, queries) and the server part are one task. Tasks are never cut by layer or technical step; no separate "migrate schema" tasks (only project foundations and the contract step of a multi-release breaking change may stand alone).
- Tasks are split only along independent business outcomes. A large cohesive outcome stays one task (size L allowed) and its **plan** splits it into increments: new optional plan section `## Increments` with `### INC-n` blocks (each a vertical part with its ACs, contracts and files), mandatory for size L (validator cross-check). Implementation runs skeleton → RED → GREEN → REFACTOR per increment; review, the single full run and the DoD stay once per task.
- `task-analysis` recommends `split` only for a task mixing independent outcomes; PRs carry one task, built increment by increment.

## 0.11.0

### Added — orchestrator automation (`bykai_tool.py`)
- `deliver TASK-NNN --summary … [--run RUN-…] [--status done|review]` — closes a task after a passed DoD in one step: task status, implementation notes `final` (template placeholders removed, empty sections "None"), status in `docs/tasks/README.md`, the run report's Tasks row and Stage log row; validates the documents, refuses without `dod-report.md` `result: passed` or with CRLF in changed files, and prints the files to commit.
- `resolve-finding <notes> --text-match … --by <commit>` — moves an entry from "Unresolved findings" to "Decisions" with the fix commit.
- `full-run [--side NAME|all] [--notes …]` — runs the full-run chain from the configuration (`test_commands.full_<side>`, default `test_command` + lint + typecheck), logs to `.bykai/runs/`, applies the machine-load rule (timeouts only in files the task did not change → `test_commands.rerun`, both results recorded) and records the run.
- `lf-check [--staged] [--fix]` — byte-level CRLF check of changed or staged files, respecting `.gitattributes`; run before every commit and by `deliver`.
- `plan-drift TASK-NNN [--since REF]` — compares a prepared plan's "Files to change", Contracts symbols and Test setup paths with the changes since its `base_commit` (new optional plan field); the pipeline runs it before approving a prefetched plan.

### Changed
- A delivered task ends `done` (`review` only while a PR awaits merge).

## 0.10.0

### Changed (breaking for existing plans)
- Test isolation guards the **implementation under test**, not the whole code base. `deny` = every production file the task creates or changes ("Files to change"), `allow` = the pure contract files among them and the test support; the rest of the code base is readable to the test agents as surroundings (how to build the system under test, existing fakes, entities, migrations).
- `plan` schema: new mandatory subsection `### Test setup` in "Contracts" (unless `tdd: not-applicable`) — system under test, dependencies and fakes, data, context, reference test — written by the planner so the test agent never needs the implementation. New validator warning `isolation_covers_changed_files`: a changed production file that is neither denied nor allowed.
- The skeleton step also adds the test support named in Test setup (fakes of new ports, builder fields, test wiring). `contract-test-writer` and `e2e-test-writer` read Test setup first and report a gap instead of inferring behaviour from code.

## 0.9.1

### Changed
- Model routing: implementation, contract tests and code review are no longer escalated to `deep` for large tasks, money or data migration — only for security-sensitive tasks (authentication, permissions, personal data, secrets, cryptography). The third review round and retries after a failure still escalate one tier.

## 0.9.0

### Changed — leaner context (no rule removed, only where it is read)
- `delivery-process` split into a lean core preloaded by agents (principles, project context with standards precedence and selection, artifact/validation/approval rules, change rules, configuration) and `references/process-map.md` for orchestrators (phases, schema table, statuses and gates, task flow). Section numbers changed: core §1–§5, process map §1–§4.
- `testing-strategy` keeps the core rules; test isolation, the test run policy and timing tests moved to `references/` with pointers.
- Agents preload only what they use: `standards-init` dropped from 7 agents that only read standards (the discovery rule lives in `delivery-process` §2), `implementation-review` dropped from `implementer`.
- Skill and agent descriptions shortened (about half); `disable-model-invocation: true` on `deliver`, `deliver-spec`, `deliver-requirements`, `implement`, `review`, `db-schema`, `tasks` (user-triggered; their descriptions leave the context).
- Duplicates removed (standards precedence/selection, model-routing rationale column and adapter text).
- Estimated effect: agent preload in a typical task about 92k → 55k tokens; always-loaded descriptions about 4k → 2k tokens per turn.
- Tests guard the layout: agents preload the process core, `${CLAUDE_PLUGIN_ROOT}` paths and reference links exist, core skills stay small.

## 0.8.2

### Changed
- One full test run per task, after the review loop (before the DoD, which reuses it). The end of GREEN runs targeted tests, the tests of dependent modules and a project-wide lint + typecheck; review-fix rounds run targeted tests only. A failure in the single full run → fix, short re-review of the fix, full run again.

## 0.8.1

### Changed
- No full test run before a task starts: the full suite runs only at the end of GREEN and after each review-fix round. Failures found at the end of GREEN only in files the task did not change are checked on the task's base commit; pre-existing ones are recorded as follow-ups, reported and keep the DoD from passing unless the human accepts them.

## 0.8.0

### Changed (breaking for existing documents)
- `implementation-notes` schema: new required section "Test runs" (full test runs with the commit SHA).
- `plan` schema: "Test strategy" must contain the closed list `### Passing on skeleton` (unless `tdd: not-applicable`); new optional field `analysis: separate | inline` — `inline` requires a `## Analysis` section ending with `**Recommendation:** go|go-with-conditions`.

### Added
- Test run policy (`testing-strategy` §7): targeted runs while working (`test_commands.targeted`); the full suite only at the baseline (if HEAD changed since the last green run), at the end of GREEN and after review fixes; every full run recorded with its commit; `quality-gate` reuses it when only documentation changed. Machine-load rule: timeouts only in unchanged files → rerun those files with fewer workers and report both results.
- Timing tests for NFRs (`testing-strategy` §8): separate sequential run (`test_commands.perf`), p95 against the SPEC threshold, no retries, budget and STOP rule in the plan.
- RED quality: every new test fails on the skeleton or is on the plan's "Passing on skeleton" list; negative assertions need a positive control in the same test. Skeleton stubs may return a neutral value or throw; the orchestrator writes mechanical skeletons itself; a skeleton never breaks the existing suite.
- Combined analysis + plan for small, low-risk tasks (one `implementation-planner` stage); separate stages stay for size L and security- or data-sensitive tasks.
- Pipelining in `/bykai:deliver-spec` and `/bykai:deliver-requirements`: the next task's analysis and plan run in parallel with the current implementation (still one implementation at a time).
- Per-task context packs (`.bykai/context/TASK-NNN-{full,red}.md`) read by all stages instead of whole documents.
- `bykai_tool.py`: `isolation-on/off`, `approve`, `add-low`, `run-log`, `test-run record|check`, `context-pack`; preserves line endings.
- Long-lived documents refer to code by file + symbol and to documents by section/ID — line numbers only in review and DoD reports; one version bump of db-plan/contract documents/standards per task, at delivery.

## 0.7.0

### Changed
- Simpler flow: task analyses and implementation plans are no longer reviewed by `artifact-reviewer`. The independent review (code + security) applies to code only. `/bykai:plan-task` and `/bykai:deliver` skip the plan review; in pipeline `auto` mode a plan is auto-approved once it passes the validator and the planner's self-check. `/bykai:review-doc` still works on request.

## 0.6.1

### Fixed
- Windows: the test isolation hook no longer depends on a `python3` command. `hooks/run_python.sh` tries `python3`, `python` and `py -3`, accepting only Python 3.9+ (the Microsoft Store alias and Python 2 are skipped). Without Python the hook allows calls, but refuses the isolated test agents while test isolation is active.

## 0.6.0

### Added
- `--profile balanced|economy|quality|inherit` on every command that delegates to agents: overrides `model_profile` for one invocation or a whole pipeline run; stored in the run report's new optional `profile` field and kept on `--resume`.
- README: "Project configuration" section with all configuration keys, profiles and how to change the model map.

## 0.5.0

### Added
- Skill `model-routing`: every agent role has an abstract capability tier (`deep` / `standard` / `light`) with a floor; profiles `balanced`, `economy`, `quality`, `inherit`; per-invocation escalation for large or risky tasks, late review rounds and retries; a tier → model adapter per tool (built-in for Claude Code: opus / sonnet / haiku), so switching the tool or model family changes only the mapping.
- Configuration keys `model_profile`, `model_tool`, `model_map`, `model_overrides`.
- Commands and pipelines pass the resolved model when delegating; the run report's Stage log records the model and tier of each stage.

## 0.4.0

### Added
- Pipeline commands that run the whole process in sequence: `/bykai:deliver TASK-NNN`, `/bykai:deliver-spec SPEC-NNN`, `/bykai:deliver-requirements <docs>`.
- Run modes `step` (pause after every stage), `gated` (pause at approval gates; default) and `auto` (no human involvement; artifacts approved by `artifact-reviewer` as `approved_by: auto (RUN-…)`, assumptions recorded, safe stop conditions); options `--max-tasks`, `--pr`, `--resume`.
- Skill `delivery-pipeline`; document schema `run-report` (`docs/runs/RUN-*.md`) with validator check `finished_run_has_next_steps`.
- Configuration key `run_mode`; `/bykai:status` lists running and paused runs.

## 0.3.0

### Changed (breaking for existing `db-plan.md` and SPEC documents)
- `db-plan` schema: new frontmatter fields `paradigm` (relational | document | key-value | wide-column | graph | mixed) and `specs` (covered SPECs); new sections "Domain model", "Access patterns", "Traceability", "Change history"; "ERD diagram" renamed to "Data model diagram"; every entity needs a `**Source:**` line with US/FR/BR/NFR references.
- `spec` schema: "Data model (conceptual)" must declare `**Data impact:** none | new | changed`.

### Added
- Data model derived from the PRD and specs with traceability in both directions; non-relational modelling guidance (document, key-value/wide-column, graph).
- `/bykai:db-plan update` mode: brings the model in line with new or changed specs (additive vs breaking changes, expand → migrate → contract).
- Validator: cross-document check (directory mode) reporting specs with data impact that the data model plan does not cover; check that entities have sources.
- Task breakdown and `/bykai:status` enforce/report data model coverage.
- Example `references/examples/database/db-plan.md`.

## 0.2.0

- All harness content in English; the harness talks to the human in `communication_language` (default Polish), document prose follows `document_language`.
- Post-implementation code review and security review loop (`implementation-review`, `code-reviewer`, `security-reviewer`, `/bykai:review`): HIGH/MEDIUM fixed, LOW recorded in `implementation-notes.md`, max 3 rounds, unresolved findings escalated.
- `project-standards` renamed to `standards-init` (skill and command).
- MIT license.

## 0.1.0

- Initial harness: process constitution with document schemas and validator, discovery skills (brainstorming, PRD, tech stack, README/AGENTS.md, codebase analysis, database design), specification, task breakdown, analysis, planning, TDD implementation with a contract-only test writer isolated by a hook, Definition of Done gate, project-level standards.
