---
name: brainstorming
description: Runs a structured brainstorming session on a product idea, a feature or a problem solution — divergence (generating options), convergence (evaluating, choosing) and recording decisions in docs/brainstorm/. Use when the user wants to think an idea through, gather options, compare directions, or is starting a project from scratch and has no PRD yet.
---

# Brainstorming

Goal: get from a vague idea to **one chosen direction** with clearly recorded assumptions, rejected options and questions — input material for the PRD.

## Facilitation principles

- You are a facilitator, not an oracle: you ask questions, propose options, name assumptions. The human makes the decisions.
- **Ask in batches of 2–4 questions**, do not flood the human with a list of 20. Each question comes with a short reason why you are asking it and — where possible — suggested answers to choose from.
- Keep the generation phase (no judging) separate from the evaluation phase.
- Challenge assumptions respectfully: "What would have to be true for this to work?".

## Flow

1. **Problem framing** — for whom, what problem, how they solve it today, why now, what success looks like. Techniques: 5 Whys, Jobs-To-Be-Done ("When ___, I want ___, so that ___").
2. **Divergence** — generate 6–12 diverse options. Techniques: SCAMPER, problem reversal ("how could we break it?"), analogies from other industries, minimal version vs. "moonshot", artificial constraints ("what if it had to work without a backend?").
3. **Convergence** — rate the options in a table: user value, effort, risk (1–5), rationale. Pick 2–3 to explore further. For each: key assumptions, the cheapest way to validate them (conversation, prototype, data).
4. **Decision** — the human chooses a direction. Record the decision, the rejected options with reasons, and the open questions.
5. **Write-up** — document `docs/brainstorm/BRAIN-<YYYYMMDD>-<slug>.md` following the [brainstorm](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/brainstorm.md) schema, validated with the `delivery-process` script.
6. **Next step** — suggest `/bykai:prd` with this document as the source.

## Anti-patterns

- Jumping straight to technology ("let's build it in Next.js") — technology belongs to `/bykai:stack`.
- One option presented as the only right one.
- Making up market data — if there is no data, record it as an assumption to validate.
