---
description: Run the post-implementation review loop for a task — code review and security review, up to 3 fix rounds, LOW findings recorded in implementation notes
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Run the review loop for task **$ARGUMENTS**.

1. Find `docs/tasks/$ARGUMENTS-*/` (requires `plan.md`). Determine the base commit (the commit before the task's first commit; ask the human if unclear).
2. Run step 5 of skill `bykai:tdd-implementation` (rules: skill `bykai:implementation-review`), continuing from the current round of existing reports and never past round 3. Commit fixes only if the human allowed commits.
3. Summarise: verdicts and ratings, fixed findings per round, LOW findings noted and **every unresolved HIGH/MEDIUM finding** with its location. Next step: `/bykai:implement $ARGUMENTS` (continues with the full run and the DoD).

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
