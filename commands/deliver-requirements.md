---
description: From a requirements document to working code — specification(s), data model, task breakdown and delivery of every task one by one, in step, gated or auto mode
argument-hint: "<requirements document path(s)> [--mode step|gated|auto] [--max-tasks N] [--pr] [--resume RUN-…] [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Deliver from business requirements. Arguments: $ARGUMENTS

1. Load skill `bykai:delivery-pipeline` and follow it with scope **requirements**. Parse the arguments: document path(s) (default: everything in `docs/requirements/` not yet referenced in any SPEC's `sources`; nothing found → ask the human and stop), `--mode` (default: `run_mode` from the bykai configuration, else `gated`), `--max-tasks`, `--pr`, `--resume`.
2. Prerequisites: `docs/prd.md` and `docs/tech-stack.md` are recommended. If the project has no code yet and no `AGENTS.md`/standards, report it — in `auto` mode continue only if AGENTS.md exists with test commands; otherwise stop and propose `/bykai:stack`, `/bykai:docs-init`, `/bykai:standards-init`.
3. Create or resume the run report in `docs/runs/`.
4. **Specification** — agent `spec-writer` (skill `bykai:spec-authoring`) creates one or more SPECs from the documents; `artifact-reviewer` reviews each (fixes by `spec-writer`, max 2 rounds). Open questions: `step`/`gated` → ask the human (one batch for all SPECs) and wait; `auto` → recorded assumptions or deferred FRs per the skill. Approval per mode.
5. For each approved SPEC in a sensible order (foundations and dependencies first), continue exactly as `/bykai:deliver-spec` describes (`${CLAUDE_PLUGIN_ROOT}/commands/deliver-spec.md` — read it, the command cannot be invoked by the model) from its step 4: data model update, breakdown, task loop — same mode, shared `--max-tasks` budget, one run report.
6. Finish with the run summary across all SPECs: what was delivered, what is blocked and why, assumptions and auto-decisions, unresolved findings, the command to resume.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
