---
description: Structured brainstorming on an idea — problem framing, generating and evaluating options, decision, saved in docs/brainstorm/
argument-hint: "<topic or idea> [--profile balanced|economy|quality|inherit]"
---

Run a brainstorming session on: **$ARGUMENTS**

1. Load the `bykai:brainstorming` and `bykai:delivery-process` skills. Review `docs/` for existing context (earlier BRAIN, PRD).
2. If the topic is empty, ask what the session should be about.
3. **Problem framing** — ask the human 2–4 questions (for whom, what problem, what success looks like, constraints). Wait for the answers.
4. **Divergence** — pass the gathered context to the `brainstorm-facilitator` agent (`diverge` mode); present the options to the human concisely and ask which ones to explore further (or whether to add their own).
5. **Convergence** — the `brainstorm-facilitator` agent (`converge` mode) for the selected options; present the table and the recommendation. The human makes the decision.
6. **Write-up** — the `brainstorm-facilitator` agent (`write` mode) with the full course of the session: decision, rejected options, questions.
7. Summarize and propose the next step: `/bykai:prd`.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
