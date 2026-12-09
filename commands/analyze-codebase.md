---
description: Analyze an existing project and create or update docs/codebase/analysis.md, README.md and AGENTS.md
argument-hint: "[area/directory to focus on — default: the whole repo] [--profile balanced|economy|quality|inherit]"
---

Analyze the existing project and prepare documentation. Scope (empty = the whole repository): $ARGUMENTS

1. Load the `bykai:codebase-analysis` skill.
2. Do a quick inventory (manifests, structure, size). If the repository is large (many modules/applications), run several `codebase-analyst` agents in parallel in `area` mode (one per major area), then one in `full` mode, passing it the partial reports for synthesis. For a smaller repo, use one agent in `full` mode.
3. Present the key findings and open questions to the human; add the answers to the report.
4. Delegate to the `docs-writer` agent in `existing` mode (README.md, AGENTS.md, CLAUDE.md). If the files already exist, show the proposed changes before overwriting substantial content.
5. Propose `/bykai:standards-init` for areas without standards (describing the actual conventions per technology), and then: filling in `docs/tech-stack.md`/ADRs from existing decisions, `/bykai:spec` for new work, and tasks for critical technical debt.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
