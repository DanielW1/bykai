---
name: task-analysis
description: In-depth analysis of one TASK before planning — requirements, code context, patterns, impact, edge cases, risks, gaps, go/split/blocked. Use before planning or when a task is unclear or risky.
---

# In-depth task analysis

Goal: remove uncertainty **before** planning. The analysis does not design the solution (the plan does that) — it gathers facts and points out risks and questions.

## Workflow

1. **Requirements** — read `task.md`, the full text of the referenced ACs/BRs/NFRs in the SPEC, related FRs (context), the glossary, E2E scenarios. Write down your understanding in your own words; if you cannot — that is a gap.
2. **Code context** — find the places the task touches: modules, public APIs, models, migrations, tests, configuration. Use Grep/Glob for glossary terms and names from the SPEC. For each place: its role, whether it will change. (New project without code: describe where the code should go according to AGENTS.md/architecture.)
3. **Patterns and standards** — read the `## Project standards` index in AGENTS.md, `docs/architecture.md` and the standards whose scope matches the task's areas; list them with their most important rules. Then find 1–2 analogous, already implemented features; describe their structure and tests as a pattern to follow.
4. **Dependencies and impact** — who calls the code being changed; changes to public contracts (backward compatibility!); data migrations; impact on other tasks (`docs/tasks/README.md`) and other SPECs; configuration and permissions.
5. **Edge cases** — systematically (empty/boundary values, concurrency, dependency failures, permissions, idempotency, time zones, large volumes). For each: the behavior per the SPEC or a **question**.
6. **Risks** — technical, performance, security, data; with mitigation.
7. **Gaps and questions** — contradictions, missing ACs, unspecified errors. Mark whether they are blocking. Do not settle business questions yourself.
8. **Recommendation**:
   - `go` — ready for the plan,
   - `go-with-conditions` — can be planned under the stated assumptions,
   - `split` — the task mixes **independent business outcomes**; propose new TASKs, each one outcome with all its layers. A task that is only large stays whole (`go`, note "size L — increments in the plan"); never propose a split by layer,
   - `blocked` — blocking questions; set `status: blocked` in task.md.
9. **Save**: `docs/tasks/TASK-NNN-<slug>/analysis.md` according to the [analysis](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/analysis.md) schema; validate; `task.md` → `status: analyzed` (or `blocked`).

## Rules
- Facts with a file + symbol reference (`src/auth/login.ts` → `login()`), not line numbers (`delivery-process` §4). Hypotheses marked as such.
- Do not change code. Running tests and safe diagnostic commands is allowed.
- Be concise: the analysis should be useful to the planner, not exhaustive for its own sake.
