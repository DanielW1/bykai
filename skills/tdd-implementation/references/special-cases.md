# Special cases of the task flow

Part of skill `tdd-implementation`. Read when one of these situations occurs.

## A test the implementer considers wrong
Assess the implementer's report against the SPEC and the contract:
- the test contradicts the SPEC/contract → `contract-test-writer` fixes it, with test isolation on;
- the test is right but the contract is insufficient or wrong → update the plan's Contracts, then the tests, then the code;
- the SPEC is unclear or wrong → `task.md` `status: blocked`, a question for the human; stop.

## Failures in the single full run outside the task
Failures only in test files the task did not change:
- **timeouts only** → the machine-load rerun (`full-run` does it when `test_commands.rerun` is set; otherwise rerun those files with fewer workers yourself) and report both results;
- **other failures** → run those files on the task's base commit (e.g. a temporary `git worktree add .bykai/base <base-sha>`). Failing there too → pre-existing: record them in the notes' "Follow-up proposals", do not fix them in the task, report them; they keep the DoD from passing unless the human accepts them. Passing there → the task caused them → fix like any task failure.

## Failed DoD
- Because of tests, implementation or documentation → back to the relevant step with the report's "Required actions"; at most 3 DoD iterations. Code changed after the review loop gets a short re-review of that diff by both reviewers (no new round count) and step 5a again.
- Only because of **unresolved review findings** → do not loop: go to delivery's summary and report them. The human may accept a finding (status `accepted` + reason in the notes, then `/bykai:implement TASK-NNN` again, which resumes at the DoD) or ask for more work.
- An unresolved finding fixed later → `TOOL resolve-finding <notes> --text-match "<unique text>" --by <fix commit>`.

## Resuming (`/bykai:implement` on a task already in progress)
Start at the first unfinished step, judged from the artifacts:
- no skeleton/test commits for the task → step 1;
- RED tests committed, implementation incomplete (tests red) → step 3;
- `review-*.md` present → the review loop at the next round (never past round 3);
- the reviews `approved`/`escalated` and no reusable full run (`TOOL test-run check`) → step 5a;
- a reusable full run and no `dod-report.md`, or a `failed` one after the human accepted findings → step 6;
- `dod-report.md` `passed` → step 7.
