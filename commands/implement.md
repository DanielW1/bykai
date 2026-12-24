---
description: Implement a task according to the approved plan — contracts, tests from contracts (RED), code (GREEN), refactor, e2e, code and security review, DoD verification
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Implement task **$ARGUMENTS**.

Load skill `bykai:tdd-implementation` and run it as the orchestrator from the first unfinished step (resuming: its special cases). It covers everything up to the DoD and delivery, including re-running the DoD after the human accepted findings. Stop if `plan.md` is not `approved`, unless the human explicitly agreed to implement it in this conversation. Push and PR only at the human's request or with `autonomy: high`.

End with the summary from the skill's step 7, every unresolved HIGH/MEDIUM finding clearly highlighted.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
