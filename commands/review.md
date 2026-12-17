---
description: Run the post-implementation review loop for a task — code review and security review, up to 3 fix rounds, LOW findings recorded in implementation notes
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Run the review loop for task **$ARGUMENTS**.

1. Load skill `bykai:implementation-review`. Find `docs/tasks/$ARGUMENTS-*/` (requires `plan.md`). Determine the base commit (the commit before the task's first commit; ask the human if unclear) and check that the full test suite is green — if not, stop and report.
2. If `review-code.md` / `review-security.md` already exist, continue from their current round; never exceed round 3.
3. Each round: run agents `code-reviewer` and `security-reviewer` in parallel; record LOW findings in `implementation-notes.md`; send open HIGH/MEDIUM findings to agent `implementer` (or `contract-test-writer` for test findings, with test isolation active); rerun tests; commit the fixes per `bykai:code-delivery` only if the human allowed commits.
4. Stop when both verdicts are `approved` or after round 3 (`escalated`).
5. Summarise: verdicts and ratings, fixed findings per round, LOW findings noted, and **every unresolved HIGH/MEDIUM finding** with its location. Next step: `/bykai:dod $ARGUMENTS`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
