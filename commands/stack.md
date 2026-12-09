---
description: Analyze and recommend a technology stack based on the PRD (docs/tech-stack.md + ADR)
argument-hint: "[preferences/constraints, e.g. 'the team knows TypeScript, hosting on AWS'] [--profile balanced|economy|quality|inherit]"
---

Run a technology stack analysis. Additional preferences/constraints: $ARGUMENTS

1. Load the `bykai:tech-stack-analysis` skill. Check `docs/prd.md` (status `approved` recommended; if there is no PRD, warn that the recommendation will be less accurate and gather the requirements in conversation).
2. If key information is missing (team skills, hosting, budget, scale, platforms), ask the human (max 4 questions).
3. Delegate to the `tech-stack-analyst` agent with the PRD, the answers and the preferences.
4. Present the recommendation (stack table, trade-offs, ADRs) and ask for approval or changes.
5. After approval: `status: approved` in `docs/tech-stack.md`, ADR → `accepted`. Next steps: `/bykai:docs-init`, `/bykai:standards-init`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
