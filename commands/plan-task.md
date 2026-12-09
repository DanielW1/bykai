---
description: Implementation plan for a task — contracts, AC→test strategy, TDD/e2e, test isolation, steps, task DoD
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
---

Prepare the implementation plan for task **$ARGUMENTS**.

1. Find `docs/tasks/$ARGUMENTS-*/`. An `analysis.md` with a `go`/`go-with-conditions` recommendation is required; if it is missing, first run the process from `/bykai:analyze-task $ARGUMENTS` (ask the human).
2. Delegate to the `implementation-planner` agent. The plan is not reviewed by a separate agent (the independent review applies to code); the planner's self-check and the validator are enough.
3. Present to the human: the approach (2–5 sentences), contracts, the TDD/e2e decision with its rationale, steps, task DoD, risks.
4. After approval, set `status: approved` in `plan.md` (with `autonomy: high` and size S you may approve it yourself — say so).
5. Next step: `/bykai:implement $ARGUMENTS`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
