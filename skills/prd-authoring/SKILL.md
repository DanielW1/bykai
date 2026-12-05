---
name: prd-authoring
description: Prepares a product requirements document (PRD) — problem, goals with metrics, personas, MVP scope, user stories, non-functional requirements, risks, milestones. Use when docs/prd.md needs to be created or updated from a brainstorm, notes or a conversation with the user.
---

# Writing a PRD

A PRD answers **what and why**, not **how**. Detailed system behaviour is described later by specifications (SPEC), and technologies by `tech-stack.md`.

## Flow

1. **Gather sources**: `docs/brainstorm/*`, materials pointed to by the user, an existing `docs/prd.md` (update → bump `version`).
2. **Follow-up interview** — only about missing elements, in batches of 2–4 questions. Question bank: [references/question-bank.md](references/question-bank.md).
3. **Draft** following the [prd](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/prd.md) schema:
   - goals `G-NN` with a **measurable** metric and target value,
   - stories `US-NNN` in the "As a / I want / So that" format with a MoSCoW priority,
   - MVP scope vs. out of scope — every "out of scope" item with a reason,
   - measurable NFRs (not "fast" but "p95 < 300 ms"),
   - risks with mitigation.
4. **Quality review** (check it yourself before handing over):
   - every goal has a metric; every story supports at least one goal,
   - the MVP is truly minimal (could one more Must story be removed?),
   - no technical solutions in the requirements,
   - assumptions marked as assumptions; no made-up data.
5. **Save and validate**: `docs/prd.md`, status `draft` or `review`, the `delivery-process` validator.
6. **Gate**: ask the human for approval (status `approved`). Next steps: `/bykai:stack`, then `/bykai:docs-init`, `/bykai:db-plan`, `/bykai:spec`.
