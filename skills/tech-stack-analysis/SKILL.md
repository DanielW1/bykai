---
name: tech-stack-analysis
description: Analyses and selects a technology stack based on the PRD — weighted criteria, per-layer comparison of options, a justified recommendation, high-level architecture, quality and testing tooling, decisions recorded as ADRs. Use when choosing technologies for a new project, assessing an existing stack or deciding to add a significant technology.
---

# Technology stack analysis

## Flow

1. **Input**: `docs/prd.md` (goals, NFRs, constraints), any team preferences and skills, hosting/budget constraints. If missing — ask (the team and its experience, hosting, budget, expected traffic, target platforms).
2. **Weighted criteria (1–5)** derived from the PRD, typically: fit with functional requirements, NFRs (performance, scalability, security), team skills, maturity and ecosystem, cost (licences, hosting), testability (unit + e2e), support for AI agents (popularity, good documentation, strong typing), time to MVP, long-term maintenance.
3. **Options per layer** (language/runtime, backend framework, frontend, database, ORM/migrations, authorization, unit/integration/e2e tests, CI/CD, hosting, observability): 2–3 realistic options, a pros/cons table, a weighted score. Do not compare exotic options just for the sake of comparison.
4. **Fact checking**: check versions and support status (LTS, end-of-support date) in current sources if you have network access; otherwise mark them as "to be verified". Do not state versions from memory as certain.
5. **Recommendation**: a coherent stack (the pieces must fit together), a high-level architecture (mermaid diagram) consistent with `engineering-principles`, quality tooling (linter, formatter, typecheck, coverage, dependency scanning).
6. **ADR** for every key decision (language, framework, database, architecture style, hosting): `docs/adr/ADR-NNN-<slug>.md` per [references/adr-template.md](references/adr-template.md).
7. **Write-up**: `docs/tech-stack.md` following the [tech-stack](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/tech-stack.md) schema, validation, request for approval.
8. **Next step**: `/bykai:docs-init` (README + AGENTS.md with the stack's commands), `/bykai:standards-init` (architecture and per-technology conventions), `/bykai:db-plan`.

## Principles

- Prefer "boring", mature technologies unless the PRD justifies otherwise.
- Fewer pieces > more pieces. Every additional stack element must have a reason in the PRD.
- The stack must enable: unit tests with I/O isolation, e2e tests, local startup with a single command, CI.
- For an existing project: do not propose replacing the stack without an explicit request — analyse gaps and risks.
