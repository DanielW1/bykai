---
name: code-delivery
description: bykai code delivery — branches, Conventional Commits, TDD history, PRs, code review and the Definition of Done. Use when branching, committing, preparing a PR or closing a task.
---

# Code delivery

## Branches

- Model: **trunk-based** with short-lived branches (≤ 2 days). The main branch is always green and deployable.
- One task = one branch = one PR. Name: `<kind>/TASK-NNN-<slug>`, where kind ∈ `feat|fix|refactor|chore|docs|test|infra` (matching the task's `kind`).
- If the environment imposes a branch name (e.g. a cloud agent session), use the imposed one and put the task ID in the commits and the PR title.
- Before starting: an up-to-date main branch; before the PR: rebase/merge the main branch and rerun the tests.
- Unfinished features go behind a feature flag if they must land on the main branch.

## Commits

**Conventional Commits** format with a task reference:

```
<type>(<scope>): <imperative description, ≤ 72 characters>

<optional: why, which AC/BR>

Refs: TASK-012, SPEC-003/AC-002.1
```

Types: `feat`, `fix`, `test`, `refactor`, `docs`, `chore`, `build`, `ci`, `perf`. Breaking change: `!` after the type + a `BREAKING CHANGE:` footer.

History reflects TDD (recommended with `tdd: required`):
1. `test(orders): add contract tests for order placement [RED]` — tests fail,
2. `feat(orders): place order with stock validation` — tests pass,
3. `refactor(orders): extract pricing policy` — optional.

Rules: atomic commits (one logical change, compiles), no secrets, no locally generated files and no changes unrelated to the task. We do not rewrite the published history of other people's branches. Commit/push only when the human asks for it or the project's AGENTS.md allows it (`autonomy`).

## Pull request

Title: `<type>(<scope>): <description> [TASK-NNN]`. Description per the template [references/pr-template.md](references/pr-template.md): goal, references (TASK/SPEC/AC), summary of changes, how it was tested, DoD result, risks, screenshots for UI. If the repository has its own PR template, use it and add the missing elements at the end.

A PR carries one task, i.e. one business outcome. Keep it reviewable: a large task (size L) is built in the plan's increments, one or more commits per increment, so the history reads increment by increment. Do not split a task into layer PRs to make it smaller.

## Code review

Every implemented task goes through **code review and security review** before the DoD — the loop, the report format and the severity definitions are in skill `implementation-review` (agents `code-reviewer`, `security-reviewer`). Summary:
- review order: (1) conformance with the SPEC and AC, (2) contracts and tests (do the tests check AC behaviour, were they not "adjusted"), (3) architecture, project standards and security, (4) readability,
- severity: **HIGH** and **MEDIUM** must be fixed, **LOW** is recorded in `implementation-notes.md`,
- at most **3 fix rounds**; findings still open afterwards are escalated and reported to the human in the final summary,
- the same scale applies to human reviews of the PR.

## Definition of Done

Task DoD = **general DoD** ([references/dod.md](references/dod.md)) **+ task DoD** (the "Definition of Done" section in `plan.md`: key implementation requirements specific to the task).

Verification is performed by the `quality-gate` agent (command `/bykai:dod`), which writes `dod-report.md`. A task may move to `review`/`done` only with `result: passed`. Every item marked `[x]` in the report has evidence: a command result, a test path or `file:line`.
