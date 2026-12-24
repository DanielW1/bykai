---
name: delivery-pipeline
description: Runs bykai stages in sequence for a task, a SPEC or a requirements document, in step, gated or auto mode, with a run report. Use for /bykai:deliver, deliver-spec, deliver-requirements or several stages in a row.
---

# Delivery pipeline

The pipeline chains the existing stages; it does not replace them. Every stage is executed exactly as its skill describes (`task-analysis`, `implementation-planning`, `tdd-implementation`, `implementation-review`, `spec-authoring`, `database-design`, `task-breakdown`) and by the same agents. What the pipeline adds: ordering, run modes, gate handling, resumability and a run report.

## Scopes

| Command | Scope | Stages |
|---------|-------|--------|
| `/bykai:deliver TASK-NNN` | one task | analysis → plan (one combined stage for small, low-risk tasks) → the flow of skill `tdd-implementation` (implementation, review, full run, DoD, delivery) |
| `/bykai:deliver-spec SPEC-NNN` | one specification | data model update (if `**Data impact:**` is `new`/`changed`) → schema migration task planning → task breakdown → **task loop** |
| `/bykai:deliver-requirements <document(s)>` | requirements document(s) | specification(s) (+ spec review) → data model → task breakdown → **task loop** for each SPEC |

**Task loop:** take the next task whose `depends_on` are all `done`, in the order of `docs/tasks/README.md`, and run the single-task pipeline on it. Tasks whose dependencies ended `blocked` are skipped (reported). The loop ends when no runnable task is left.

**Analysis and plan: separate or combined.** Per task the orchestrator applies the rule of the process map §4 (`delivery-process/references/process-map.md`): **one combined stage** (`implementation-planner` with `analysis: inline`) for small, low-risk tasks in a known area, otherwise two separate stages. The decision is logged in the Stage log. If the planner reports during a combined stage that the task is riskier than it looked, fall back to a separate analysis.

**Pipelining (spec and requirements scopes).** While task N is being implemented, the analysis and plan of the **next** task may run in parallel (background agents), because they only write documents in that task's own folder:
- prefetch only the next runnable task — its dependencies are `done`, or the only open dependency is task N (then its plan is **provisional**);
- the prefetch never commits; the orchestrator stages files by explicit path, so task N's commits contain none of the prefetched documents;
- when the prefetched plan is written, record `base_commit: <HEAD sha>` in its frontmatter; before task N+1 starts implementation (and before its plan is approved) run `bykai_tool.py plan-drift TASK-N+1` — it compares "Files to change", the Contracts symbols and the Test setup paths with the changes since `base_commit`; exit 1 (drift) or a provisional plan → a short refresh by `implementation-planner` with the drift list (the plan goes back to `draft` and through approval per mode);
- in `step`/`gated` mode the prefetched plan still waits for the human's approval; in `auto` mode it is approved per the auto rules only when task N+1 starts;
- **still one implementation at a time** (see Orchestration rules).

## Run modes

Mode from the arguments (`--mode step|gated|auto`), otherwise `run_mode` from the project's bykai configuration, otherwise `gated`.

| Gate / situation | `step` | `gated` (default) | `auto` |
|------------------|--------|-------------------|--------|
| After every stage | **pause**: show the result, wait for "continue" | continue | continue |
| Open questions in SPEC / analysis | **pause**: ask | **pause**: ask | resolve with the most conservative reasonable assumption, record it (see below) |
| SPEC / db-plan approval | **pause**: ask | **pause**: ask | auto-approve after `artifact-reviewer` verdict without HIGH/MEDIUM (max 2 fix rounds) |
| Plan approval (also of a combined analysis + plan) | **pause**: ask | **pause**: ask (size S plans auto-approved with `autonomy: high`) | auto-approve once the plan passes the validator and the planner's self-check (no separate review) |
| Analysis says `split` | **pause** | **pause**: propose split | split via `task-planner`, continue with the new tasks |
| Analysis says `blocked` / unsafe assumption | **pause** | **pause** | mark task `blocked`, skip it and its dependents, continue |
| Review escalation after 3 rounds / DoD failed | **pause** | **pause** | mark task `blocked` (`dod: failed`), skip dependents, continue |
| Commits | after confirmation | per `code-delivery` | local commits per stage (required for reviews) |
| Push / PR | only on request | only on request or `autonomy: high` | only with `--pr` |

A pause always tells the human exactly what is needed and how to resume (re-run the same command; the pipeline continues from the artifacts' statuses).

### Auto mode rules
The human chose `auto` explicitly by running the command with `--mode auto` (or `run_mode: auto` in the configuration) — this is the human's standing approval for the run, so agents may set `status: approved` on artifacts **within the run's scope**, adding `approved_by: auto (RUN-…)` to the frontmatter. Constraints:
1. **Independent review replaces human approval for SPEC and db-plan.** Each is reviewed by `artifact-reviewer`; HIGH/MEDIUM issues are fixed by the authoring agent (max 2 rounds). Still failing → the artifact stays `review`, the affected work is `blocked` and reported. Task analyses and plans are **not** reviewed: a plan is auto-approved once it passes the validator and the planner's self-check; its quality is enforced downstream by the code and security review and the DoD.
2. **Open questions become assumptions.** Choose the most conservative reasonable option (least data exposure, least irreversible effect, closest to existing behaviour and the PRD), move the question to "Assumptions" marked `[auto RUN-…]` with the reasoning, and tick it in "Open questions" with a reference. If no safe assumption exists — contradictory sources, legal/compliance, money movement, irreversible data deletion, security policy — do not guess: mark the affected FRs as deferred, block the tasks that need them and report.
3. **Never weaken quality gates.** Test isolation, TDD, review loop, DoD — unchanged. A failing gate blocks the task; it is never bypassed.
4. **Stop conditions** (the run status becomes `stopped`): two consecutive tasks blocked by failures of the same cause (e.g. broken environment), the full test suite red outside the current task, `--max-tasks N` reached, or anything requiring credentials, external side effects (deploy, production data, paid services) or destructive git operations.
5. **Everything is recorded** in the run report: each auto-decision, assumption, auto-approval, skipped task and unresolved finding.

## Run report and resumability

Each run writes `docs/runs/RUN-<YYYYMMDD-HHMM>-<slug>.md` (schema [run-report](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/run-report.md)), updated after every stage: stage log, task table, auto-decisions, assumptions, unresolved findings, blocked/skipped tasks, next steps. Validate it with the `delivery-process` validator.

State lives in the artifacts (statuses of SPEC, db-plan, task, plan, review, DoD), so a run is **resumable**: re-running the same command (optionally with `--resume RUN-…` to keep appending to the same report) skips completed stages:
- task `analyzed` → start at the plan; plan `approved` → start at implementation, from the first unfinished step (`tdd-implementation` special cases, resuming); `dod-report.md` `passed` and task `done` → the task is finished.

## Orchestration rules

- Every delegation uses the model resolved by skill `bykai:model-routing` (tier, profile, escalation, adapter); `--profile` sets the profile for the whole run and is stored in the run report's `profile` field (kept on `--resume` unless given again).
- **Measure every stage:** after each delegation log a Stage log row with the model (tier), the agent's **tokens and duration** as the tool reports them (Claude Code: `subagent_tokens`, `duration_ms` in the agent result; several agents in one stage → one row each) — `bykai_tool.py run-log … --tokens N --duration MS`. `bykai_tool.py stats <report>` sums them per stage and task; include the totals in the final summary.
- The main thread only orchestrates: it delegates every stage to the agents, keeps summaries (not file dumps) in context and writes the run report. Large runs rely on the report and the artifacts, not on conversation memory.
- One **implementation** at a time (tasks share the working tree; only analysis/plan of the next task may run in parallel, see Pipelining). Before each task: clean working tree (prefetched documents of the next task excepted). No full test run before a task (`${CLAUDE_PLUGIN_ROOT}/skills/testing-strategy/references/test-run-policy.md`) — the previous task ended with its single recorded green full run.
- Use `bykai_tool.py` (skill `delivery-process`) for the mechanical edits: `run-log` for Stage log rows, `approve` for (auto-)approvals with `approved_by`, `context-pack` once per task, `full-run` / `test-run record|check` for the full-run evidence, `plan-drift` for prefetched plans, `deliver TASK-NNN --run RUN-…` to close each task, `lf-check --staged --fix` before commits.
- Branching: one branch per run (`feat/<SPEC-NNN or slug>`) with one commit series per task, unless the project standards say one branch per task; an imposed branch (e.g. a cloud session) wins.
- At the end (or at a pause/stop) present the summary in the configured `communication_language`: tasks done/blocked/skipped, DoD results, review results, **every unresolved HIGH/MEDIUM finding**, every auto-decision and assumption, and the next command to run.
