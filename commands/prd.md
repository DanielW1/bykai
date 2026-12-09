---
description: Prepare or update the product requirements document docs/prd.md
argument-hint: "[source paths, e.g. docs/brainstorm/BRAIN-...md] [--profile balanced|economy|quality|inherit]"
---

Prepare the PRD. Sources indicated by the user: $ARGUMENTS

1. Load the `bykai:prd-authoring` and `bykai:delivery-process` skills.
2. Gather the sources: the indicated files, `docs/brainstorm/*`, an existing `docs/prd.md` (update).
3. Determine what is missing (question bank in the skill). Ask the human questions in batches of 2–4, with suggested answers, until there is enough information to write the PRD. Do not exceed 3 rounds — record the rest as assumptions/open questions.
4. Pass the sources and all answers to the `product-manager` agent. If the agent returns questions, ask the human and repeat.
5. Optionally (recommended): the `artifact-reviewer` agent reviews `docs/prd.md`; apply HIGH/MEDIUM fixes through `product-manager`.
6. Present the PRD summary, assumptions and open questions. Ask for approval — once agreed, set `status: approved`.
7. Next steps: `/bykai:stack`, `/bykai:docs-init`, `/bykai:db-plan`, `/bykai:spec`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
