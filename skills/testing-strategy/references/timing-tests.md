# Timing tests for NFRs

Part of skill `testing-strategy` (§8). Read when a task has NFRs with a time limit (planner, orchestrator, implementer, quality-gate).

For NFRs with a time limit (latency, throughput, duration):
- **Separate run.** Timing tests are tagged (e.g. `perf`) and excluded from the normal suite; they run **sequentially** (one worker, no parallel load) via `test_commands.perf`, together with the task's full run ([test-run-policy.md](test-run-policy.md)) when the task touches the measured path, and in the DoD.
- **Measure, then assert.** Warm up, take N samples (N in the plan), report **p95** (and min/median/max) in the test output; assert p95 against the **threshold from the SPEC NFR** — never a threshold invented in the test.
- **No retries.** Timing tests are never retried or marked flaky-tolerant; a miss is a result.
- **Budget and STOP rule in the plan.** The plan's test strategy states for each timing test: the threshold (NFR ID), N, the time budget of the perf run, and the STOP rule — e.g. "p95 above the threshold after the GREEN implementation → stop optimising, report the measurement and the suspected cause to the orchestrator (task `blocked` or a follow-up), do not loosen the threshold". Exceeding the run budget is treated the same way.
