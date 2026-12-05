---
name: standards-init
description: The project standards layer — the architecture chosen for the project (docs/architecture.md) and per-technology/area conventions (docs/standards/*.md) with a scope of application (path globs), the index in AGENTS.md, the order of precedence relative to bykai defaults and how agents find the right standards for the files they change. Use when creating or updating standards, when setting up a project, when analyzing existing code, and always before planning, writing tests and implementing, to establish the conventions in force.
---

# Project standards

bykai is technology-agnostic. The `engineering-principles` and `testing-strategy` skills contain the **defaults**. The concrete architecture and conventions for a given technology (e.g. React + TypeScript, FastAPI, Spring, Flutter) are a **project decision** and go into documents in the project's repository.

## Documents

| Document | Contents | Schema |
|----------|----------|--------|
| `docs/architecture.md` | chosen architecture style, modules and their boundaries, layers and dependency rules, flows, decisions (link to ADRs), deviations from the defaults | [architecture](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/architecture.md) |
| `docs/standards/<slug>.md` | conventions of one technology or area: directory structure, naming, patterns with code examples, error handling, tests (framework, fixtures, patterns), tools, don'ts | [standard](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/standard.md) |
| `docs/adr/ADR-NNN-*.md` | individual decisions with rationale | `tech-stack-analysis/references/adr-template.md` |

Typical standards: `typescript-react.md`, `python-fastapi.md`, `api-rest.md`, `database-postgres.md`, `testing-backend.md`, `testing-e2e-playwright.md`. The split is up to you, but every standard has a **scope** (`scope`): the path globs it applies to, e.g. `["apps/web/**", "packages/ui/**"]`.

## Order of precedence

From most important:

1. an explicit instruction from the human in the current conversation,
2. the approved SPEC and task plan (within the scope of that task),
3. ADRs with status `accepted`,
4. `docs/architecture.md`,
5. `docs/standards/*.md` whose scope matches the changed files,
6. AGENTS.md (commands, prohibitions),
7. bykai defaults (`engineering-principles`, `testing-strategy`, `code-delivery`).

If the project has no standard for a given area, the defaults and the patterns visible in existing code apply. The agent then reports the gap as a suggestion: "no standard for `apps/mobile/**` — worth creating one (`/bykai:standards-init`)".

## How agents discover standards (mandatory)

The project's AGENTS.md contains a `## Project standards` section: an index of all documents with their scope. It is the **entry point**, but a link alone is not enough. That is why the process enforces reading them at specific points:

1. **Task analysis** (`task-analyst`) determines which areas the task touches and lists the matching standards in the "Existing patterns and conventions" section.
2. **The plan** (`implementation-planner`) has a mandatory **"Project standards"** section listing the documents that apply to this task (path + scope + most important rules). The validator checks that it is present.
3. **The orchestrator** passes this list in the brief to every executing agent. The test agent gets the test standards, the implementer gets all of them.
4. **Agents** read AGENTS.md and the documents on this list before starting work. When working outside a plan, they select standards by the scope of the files they change.
5. **`quality-gate`** verifies that the changes comply with the standards from the plan. A standards violation is a finding of severity at least `MEDIUM`.

Selection algorithm: for every file the task creates or changes, pick the standards whose `scope` matches the path. Plus, always, `docs/architecture.md` and standards with `scope: ["**"]`.

## Creating and updating standards (`/bykai:standards-init`)

- **New project:** after `docs/tech-stack.md` is approved, create `docs/architecture.md` and one standard per technology or stack layer. The content follows from the chosen frameworks, their official recommendations and the bykai defaults. Mark conventions not yet confirmed by code as `status: draft`.
- **Existing project:** extract conventions from the code (the `codebase-analysis` output) and describe what **is**, not what would be ideal. Record discrepancies and proposed changes separately, in the "Deviations and migration plan" section.
- **During work:** a new pattern adopted in a task that is meant to apply from then on requires updating the standard in the same PR (a DoD item).
- **Standard content:**
  - concrete rules and **short code examples** (✅ do / ❌ don't), no platitudes like "write clean code",
  - references to exemplary files in the repo (`src/orders/` as the reference module),
  - do not rewrite the framework documentation, only the project's decisions,
  - length: one standard is 50–300 lines; split anything larger.
- After saving, update the `## Project standards` index in AGENTS.md and run the validator.

## Index format in AGENTS.md

```markdown
## Project standards

Before planning, testing and implementing, read the documents that match the paths you change.

| Document | Scope | Covers |
|----------|-------|--------|
| [Architecture](docs/architecture.md) | `**` | modules, layers, dependencies |
| [TypeScript + React](docs/standards/typescript-react.md) | `apps/web/**` | components, state, styles |
| [Python + FastAPI](docs/standards/python-fastapi.md) | `services/api/**` | endpoints, services, repositories |
| [E2E tests](docs/standards/testing-e2e.md) | `tests/e2e/**` | Playwright, test data |
```
