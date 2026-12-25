---
description: Investigate an issue described in words — code context, impact, options, risks — and save the findings with a recommendation in docs/analyses/
argument-hint: "<description of the issue> [--profile balanced|economy|quality|inherit]"
disable-model-invocation: true
---

Investigate: $ARGUMENTS

1. No description → ask the human for one and stop. Restate the question in one sentence; if it is ambiguous, ask up to 3 clarifying questions before delegating.
2. File: `docs/analyses/<YYYY-MM-DD>-<slug>.md` (`docs_dir` from the bykai configuration if set) — today's date, `<slug>` = 2–6 words of the question in lowercase ASCII kebab-case (e.g. `2026-03-14-slow-nightly-import.md`); if the file exists, add `-2`, `-3`, …
3. Delegate to agent `task-analyst` in **investigation mode** with the restated question, the file path and the human's original words.
4. Present the findings briefly, the recommendation and the open questions. Record the human's answers in the file; when nothing is open, set `status: final`.
5. Propose the next step from the recommendation: `/bykai:brainstorm`, `/bykai:spec`, a task in an existing SPEC (`/bykai:tasks`), or nothing. Do not start it without the human's consent.

The investigation writes only its own file: no code, no other project documentation.

Delegate to agents with the model resolved by skill `bykai:model-routing` (tier → model for the configured tool). A `--profile balanced|economy|quality|inherit` argument overrides `model_profile` for this invocation; strip it from the arguments before interpreting the rest.

Communicate with the user in the project's `communication_language` (bykai configuration in AGENTS.md; default: Polish).
