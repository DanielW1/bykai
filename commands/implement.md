---
description: Implement a task according to the approved plan — contracts, tests from contracts (RED), code (GREEN), refactor, e2e, code and security review, DoD verification
argument-hint: "<TASK-NNN> [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Implement task **$ARGUMENTS**.

Load the `bykai:tdd-implementation` skill and execute it step by step as the orchestrator, delegating to the `contract-test-writer`, `implementer`, `e2e-test-writer`, `code-reviewer`, `security-reviewer` and `quality-gate` agents. Key rules:

- Stop if `plan.md` does not have `status: approved` (unless the human explicitly agreed to implementation in this conversation).
- For the duration of test writing, create `.bykai/test-isolation.json` from the plan's "Test isolation" section (add `"task": "$ARGUMENTS"`) and delete it when that phase ends — also when the phase ends with an error.
- Pass the test agent only: the SPEC/AC, the plan's Contracts/Test strategy/Test isolation sections, the contract files, and the test conventions.
- The implementer does not change tests; you resolve disputes according to the skill.
- After implementation run the review loop (skill `bykai:implementation-review`): code review ∥ security review, HIGH and MEDIUM fixed, LOW recorded in `implementation-notes.md`, at most 3 rounds; then the DoD.
- The task ends only with a DoD report with `result: passed` (max 3 fix iterations, then escalate).
- Commits according to `bykai:code-delivery`; push and PR only at the human's request or with `autonomy: high`.

At the end, present a summary: steps completed, tests and AC coverage, review results (rounds, ratings, fixed findings), LOW findings recorded, DoD result, deviations from the plan, out-of-scope proposals and — clearly highlighted — every unresolved HIGH/MEDIUM finding.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
