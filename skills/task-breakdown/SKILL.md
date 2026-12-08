---
name: task-breakdown
description: Splitting an approved SPEC into TASK-NNN implementation tasks — value-delivering vertical slices, size S/M, dependencies, ordering, an initial TDD/e2e decision, the task index and completing the traceability matrix. Use after a specification is approved, when planning an iteration or when re-splitting a task that is too large.
---

# Breaking a specification down into tasks

## Preconditions
- The SPEC has status `approved` (otherwise: stop and inform the human).
- Data model in sync: if the SPEC declares `**Data impact:** new|changed`, `docs/database/db-plan.md` must list the SPEC in `specs:` (otherwise stop and propose `/bykai:db-plan update SPEC-NNN`).
- Read AGENTS.md, `docs/tech-stack.md`, `docs/database/db-plan.md`, `docs/tasks/README.md` (numbering is global — continue from the highest existing `TASK-NNN`).

## Breakdown rules

1. **Vertical slices** — a task delivers observable end-to-end behavior (e.g. "registration with e-mail validation: API + logic + persistence"), not a layer ("build all the entities"). Exceptions: foundation tasks (`infra`/`chore`: scaffolding, CI, database schema) when many slices need them.
2. **Size** S (< 0.5 day) or M (0.5–2 days). L is not allowed — split further (by AC, by rule, by happy path/errors, by variant).
3. **Completeness** — every AC from the SPEC is assigned to exactly one task. Every NFR and BR to at least one. Check this at the end with a table.
4. **Independence** — minimize dependencies; declare them explicitly in `depends_on`. No cycles.
5. **Ordering** — foundations → critical path (the most important user journeys, MVP Must) → Should → Could. Technically risky tasks early (or preceded by a `spike`).
6. **Data model changes** — when the SPEC changes stored data, plan the schema/migration work explicitly: either inside the first vertical slice that needs it, or as a separate `infra` task ("Migrate schema for SPEC-NNN") that the slices depend on; breaking changes follow the plan's expand → migrate → contract steps, possibly across several tasks.
7. **Tests** — initial `tdd` according to the table in `testing-strategy` §3; `e2e: required` for the task that completes an `E2E-n` scenario from the SPEC (usually the last task of the path), or a separate e2e test task once the path is built.
8. **Title** — verb + observable result ("Lock the account after 5 failed logins").

## Workflow

1. List all ACs/BRs/NFRs from the SPEC.
2. Propose a breakdown (table: ID, title, AC, size, dependencies, tdd, e2e) and **show it to the human before saving** if `autonomy` ≠ `high`.
3. Create `docs/tasks/TASK-NNN-<slug>/task.md` according to the [task](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/task.md) schema, status `todo`.
4. Update `docs/tasks/README.md` — the index: a task table (ID, title, SPEC, status, size, dependencies) and a dependency graph (mermaid `graph TD`).
5. Fill in the TASK column of the SPEC's "Traceability matrix".
6. Validate all new `task.md` files. Check coverage: the list of ACs without a task must be empty.
7. Next step: `/bykai:analyze-task TASK-NNN` for the first task with no unresolved dependencies.
