---
description: Turn business requirements documents into a SPEC-NNN functional specification (FR, AC Given/When/Then, BR, NFR, E2E)
argument-hint: "<requirements document paths or area description> [--profile balanced|economy|quality|inherit]"
---

Create (or update) a functional specification. Sources/area: $ARGUMENTS

1. Load the `bykai:spec-authoring` skill. If no sources were given, use `docs/requirements/` and `docs/prd.md`; if they are missing, ask the human for material.
2. Check the existing `docs/specs/` (numbering, avoiding duplication, update vs. new SPEC).
3. Delegate to the `spec-writer` agent. With several areas, the agent may create several SPECs.
4. Delegate the review of each SPEC to the `artifact-reviewer` agent; pass HIGH/MEDIUM issues to `spec-writer` for fixing (max 2 rounds).
5. Present to the human: the list of SPECs, the number of FR/AC, assumptions and grouped **open questions**. Collect the answers and pass them to `spec-writer` to incorporate.
6. When there are no open questions and the human approves, set `status: approved` and run the validator.
7. Next step: if a SPEC declares `**Data impact:** new` or `changed` → `/bykai:db-plan update SPEC-NNN` first; then `/bykai:tasks SPEC-NNN`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
