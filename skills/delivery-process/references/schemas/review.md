---
type: review
task: TASK-001
kind: code               # code | security
round: 1                 # 1 | 2 | 3 — current fix round
verdict: changes-requested   # approved | changes-requested | escalated (only after round 3)
date: 2026-01-01
---

# Code review TASK-001

## Overall assessment
<3–6 sentences: overall quality, conformance with the SPEC, plan and project standards, main strengths and risks. End with a one-word rating: GOOD / ACCEPTABLE / POOR.>

## Scope of review
<Base and head commit, changed files, what was checked (checklist from the reviewer agent), what was out of scope.>

## Findings
<One row per finding. ID prefix: CR- (code review) or SR- (security review). Severity: HIGH | MEDIUM | LOW.
Status: open | fixed (verified in a later round) | noted (LOW, recorded in implementation-notes.md) | accepted (risk explicitly accepted by the human).
HIGH and MEDIUM must be fixed; LOW is only recorded.>

| ID | Severity | Location | Issue | Recommendation | Status |
|----|----------|----------|-------|----------------|--------|
| CR-01 | MEDIUM | src/orders/service.ts:42 | <issue> | <recommendation> | open |
| CR-02 | LOW | src/orders/api.ts:10 | <issue> | <recommendation> | noted |

## Round history
| Round | Date | Open HIGH | Open MEDIUM | LOW noted | Verdict |
|-------|------|-----------|-------------|-----------|---------|
| 1 | 2026-01-01 | 0 | 1 | 1 | changes-requested |
