---
name: implementation-review
description: The bykai post-implementation review loop — code review and security review run after implementation and before the Definition of Done, findings graded HIGH/MEDIUM/LOW, HIGH and MEDIUM fixed in at most 3 rounds, LOW recorded in implementation notes, unresolved findings escalated to the human. Use when reviewing an implemented task, fixing review findings, or deciding whether a task may proceed to the DoD.
---

# Implementation review (code + security)

The review runs **after implementation** (GREEN, REFACTOR and e2e done; targeted and dependent-module tests, lint and typecheck green — the full suite runs once, after the review loop, `testing-strategy` §7) and **before the DoD**:

```
implementation ─► round 1: code review ∥ security review
                     │ open HIGH/MEDIUM? ── no ──► DoD
                     yes
                     ▼
                  fixes (implementer / contract-test-writer) ─► tests green ─► round 2 ─► … ─► round 3
                                                                                           │
                                        still open HIGH/MEDIUM after round 3 ─► escalated ─► DoD + report to the human
```

## Artifacts

In `docs/tasks/TASK-NNN-<slug>/`:
- `review-code.md` and `review-security.md` — schema [review](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/review.md); one file per review kind, updated every round (findings keep their IDs, the round history grows),
- `implementation-notes.md` — schema [implementation-notes](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/implementation-notes.md); LOW findings, deviations, decisions, unresolved findings.

## Report content

Every review report contains:
1. **Overall assessment** — a short narrative and a rating (GOOD / ACCEPTABLE / POOR).
2. **Findings** — table `ID | Severity | Location | Issue | Recommendation | Status`; IDs `CR-NN` (code) / `SR-NN` (security), never reused.
3. **Verdict** in the frontmatter: `approved` (no open HIGH/MEDIUM), `changes-requested`, or `escalated` (round 3 ended with open HIGH/MEDIUM).

## Severity

| Severity | Meaning | Handling |
|----------|---------|----------|
| **HIGH** | Wrong behaviour against SPEC/AC/contract; exploitable vulnerability (injection, broken authz/authn, secret leak, unsafe deserialization…); data loss or corruption; weakened, skipped or "adjusted" tests; broken build in some configuration | **must be fixed** |
| **MEDIUM** | Violation of project standards / architecture rules / `engineering-principles`; unhandled edge case or error path from the SPEC; missing tests for an important path; defence-in-depth gap (missing validation, overly broad permissions, sensitive data in logs, vulnerable dependency without a known exploit path); performance problem against an NFR; maintainability problem likely to cause defects | **must be fixed** |
| **LOW** | Naming, readability, minor duplication, optional refactoring, minor hardening, documentation nits | **recorded** in `implementation-notes.md` (status `noted`), not fixed in this task |

When in doubt between two levels, pick the higher one and explain why. Severity is about impact, not effort.

## The loop (max 3 rounds)

1. **Round r** (r = 1..3): run `code-reviewer` and `security-reviewer` **in parallel**. The brief contains: task ID, round number, base commit (start of the task), SPEC/AC, `plan.md`, the project standards listed in the plan, and in rounds 2–3 the existing report to update.
2. If both reports are `approved` → close the loop and go to the DoD.
3. Otherwise:
   - record every new LOW finding in `implementation-notes.md` (`bykai_tool.py add-low`) → status `noted`,
   - hand the open HIGH/MEDIUM findings to `implementer` (code) — or to `contract-test-writer` when the finding concerns the tests (under test isolation, as in the RED phase); the implementer still must not weaken tests,
   - while fixing: targeted tests only; after the fixes: lint and typecheck green, commit `fix(<scope>): address review findings (round r) [TASK-NNN]` (no full run — it comes once, after the loop),
   - in the next round the reviewers verify each fix (status `fixed` only after verification) and review the new diff.
4. **After round 3** with HIGH/MEDIUM still open: the reviewer sets `verdict: escalated`; the orchestrator copies the findings into `implementation-notes.md` → "Unresolved findings", proceeds to the DoD and **reports them to the human in the final summary**. The human may accept a finding (status `accepted`, with the reason in the notes) or ask for more work.

A finding the implementer disagrees with: the implementer answers with an argument referencing the SPEC/contract/standard; the reviewer decides in the next round (keep, downgrade with justification, or close). Disputes still open after round 3 are escalated like any other finding.

## Scope rules

- Reviews cover the task's diff (`git diff <base>...HEAD`) plus the code it directly touches; problems found outside the scope are listed as follow-up proposals, not findings.
- Docs-only or config-only tasks still get both reviews; a reviewer may conclude "no applicable code changes" with `verdict: approved`.
- Reviewers do not modify code; they only report.
