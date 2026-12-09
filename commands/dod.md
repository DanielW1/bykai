---
description: Verify a task's Definition of Done and write dod-report.md
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
---

Verify the Definition of Done for task **$ARGUMENTS**.

1. Find `docs/tasks/$ARGUMENTS-*/` (`plan.md` required). If `review-code.md` or `review-security.md` is missing, tell the human and propose `/bykai:review $ARGUMENTS` first (the DoD would fail on the review items).
2. Delegate to the `quality-gate` agent.
3. Present the result: `result`, the command table, AC without tests, review status, open HIGH/MEDIUM findings (from the reviews and from quality-gate) and the "Required actions" list. For unresolved review findings ask the human whether to accept them (status `accepted` with a reason in `implementation-notes.md`) or to fix them.
4. On `passed`, propose: updating the task status to `review`, and a PR according to `bykai:code-delivery`. On `failed`, propose going back to `/bykai:implement $ARGUMENTS` with the list of actions.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
