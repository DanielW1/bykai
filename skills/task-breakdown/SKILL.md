---
name: task-breakdown
description: Split an approved SPEC into TASK-NNN tasks by business outcome (all layers, SQL included) with dependencies, order, initial TDD/e2e decision and index. Use after a SPEC is approved or to re-split a task.
---

# Breaking a specification down into tasks

## Preconditions
- The SPEC has status `approved` (otherwise: stop and inform the human).
- Data model in sync: if the SPEC declares `**Data impact:** new|changed`, `docs/database/db-plan.md` must list the SPEC in `specs:` (otherwise stop and propose `/bykai:db-plan update SPEC-NNN`).
- Read AGENTS.md, `docs/tech-stack.md`, `docs/database/db-plan.md`, `docs/tasks/README.md` (numbering is global — continue from the highest existing `TASK-NNN`).

## Breakdown rules

1. **One task = one business outcome.** A task delivers a functionality or a business effect a user or the business can observe ("Lock the account after 5 failed logins"), end to end through **every layer it needs — the SQL part (schema, migrations, queries, views, procedures) and the server part are one task**, plus API/UI as far as the outcome requires. Never split by layer or technical step ("create the tables", "add the repository", "expose the endpoint"). Only exceptions: project foundations no single outcome owns (`infra`/`chore`: scaffolding, CI, environments).
2. **Split into tasks only along business outcomes** — separate user stories, independent variants or rules that each bring value on their own (each passes its own ACs and could ship alone). **A large but cohesive outcome stays one task** of size L: its implementation plan splits it into **increments** (skill `implementation-planning`). Size: S (< 0.5 day), M (0.5–2 days), L (> 2 days, increments in the plan).
3. **Completeness** — every AC from the SPEC is assigned to exactly one task. Every NFR and BR to at least one. Check this at the end with a table.
4. **Independence** — minimize dependencies; declare them explicitly in `depends_on`. No cycles.
5. **Ordering** — foundations → critical path (the most important user journeys, MVP Must) → Should → Could. Technically risky tasks early (or preceded by a `spike`).
6. **Data model changes** belong to the task whose outcome needs them: its migration, schema, queries and server code are delivered and tested together. Data used by several outcomes → part of the first task that needs it; later tasks extend it. No separate "migrate schema" task. Only a breaking change whose expand → migrate → contract steps must ship in separate releases may end in a follow-up `chore` task (the contract step), named after its effect.
7. **Tests** — initial `tdd` according to the table in `testing-strategy` §3; `e2e: required` for the task that completes an `E2E-n` scenario from the SPEC (usually the last task of the path), or a separate e2e test task once the path is built.
8. **Title** — verb + observable result ("Lock the account after 5 failed logins").

## Workflow

1. List all ACs/BRs/NFRs from the SPEC.
2. Propose a breakdown (table: ID, title, AC, size, dependencies, tdd, e2e) and **show it to the human before saving** if `autonomy` ≠ `high`.
3. Create `docs/tasks/TASK-NNN-<slug>/task.md` according to the [task](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/task.md) schema, status `todo`.
4. Update `docs/tasks/README.md` — the index: a task table (ID, title, SPEC, status, size, dependencies) and a dependency graph (mermaid `graph TD`).
5. Fill in the TASK column of the SPEC's "Traceability matrix".
6. Validate all new `task.md` files. Check coverage: the list of ACs without a task must be empty. Check the cut: no task is a single layer (only SQL, only server, only API) — merge such a task into the outcome it serves.
7. Next step: `/bykai:analyze-task TASK-NNN` for the first task with no unresolved dependencies.
