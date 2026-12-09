---
description: In-depth analysis of a task before planning (analysis.md with a go/split/blocked recommendation)
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
---

Analyze task **$ARGUMENTS**.

1. Find `docs/tasks/$ARGUMENTS-*/task.md`. If it does not exist, show the list of tasks from `docs/tasks/README.md` and stop.
2. Delegate to the `task-analyst` agent.
3. Present the recommendation, risks and questions. Ask the human the blocking questions; record the answers in `analysis.md` (and if they change the requirements, propose a SPEC update).
4. On `split`, propose new tasks and, once accepted, create them through the `task-planner` agent.
5. Next step on `go`: `/bykai:plan-task $ARGUMENTS`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
