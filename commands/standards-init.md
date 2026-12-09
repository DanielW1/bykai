---
description: Create or update project standards — docs/architecture.md and docs/standards/<technology>.md with scopes of application, plus the index in AGENTS.md
argument-hint: "[technology/area, e.g. 'typescript-react apps/web/**' — empty = all from the stack] [--profile balanced|economy|quality|inherit]"
---

Create or update the project standards. Scope (empty = architecture + all technologies from the stack): $ARGUMENTS

1. Load the `bykai:standards-init` skill. Read AGENTS.md (the `## Project standards` section), `docs/tech-stack.md`, `docs/adr/*`, and existing `docs/architecture.md` and `docs/standards/*`.
2. Determine the mode: **new project** (no substantial code → standards from the chosen stack) or **existing** (conventions extracted from the code; if `docs/codebase/analysis.md` is missing, first delegate to the `codebase-analyst` agent in `area` mode for the areas in scope).
3. Propose to the human a list of documents with scopes (globs) and ask about preferences where the stack allows several conventions (max 4 questions per round).
4. Delegate to the `docs-writer` agent in `standards` mode with the findings: write `docs/architecture.md` and `docs/standards/<slug>.md`, update the index in AGENTS.md, validate.
5. Present the result; after the human approves, set `status: approved` in the accepted documents.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
