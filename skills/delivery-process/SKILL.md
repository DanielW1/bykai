---
name: delivery-process
description: The bykai process constitution — principles, project context, artifact and validation rules, change rules, configuration; process map for orchestrators. Use in any bykai phase or when working on docs/ artifacts.
---

# bykai delivery process

The harness's "constitution": rules that always apply to every agent. The other skills describe individual steps. **Orchestrators and commands** additionally read the process map — phases, schema table, statuses and gates, the flow of a single task: [references/process-map.md](references/process-map.md).

## 1. Overriding principles

1. **The specification is the source of truth.** Code and tests follow from the specification, never the other way round. If code and specification diverge — we fix the specification first (with a human decision), then the code.
2. **End-to-end traceability.** Every element has an identifier and points to its source: `REQ → FR/NFR/BR → AC → TASK → test`. A test that does not point to an AC (or NFR/BR) is suspicious. An AC without a test is a gap.
3. **Tests from contracts, not from code.** Tests are written by a separate agent that knows only the specification and the contracts (signatures, types, API schemas, error semantics). It does not see the implementation. Details: skill `testing-strategy`.
4. **TDD where it makes sense.** Business logic, domain rules, public APIs, data transformations, bug fixes → TDD. Documentation, configuration, minor cosmetic changes, scaffolding, spikes → no TDD (with a rationale in the plan).
5. **Quality gates.** We do not move on until the previous artifact has the right status (process map §3). Implementation ends only after a positive DoD report.
6. **One task = one business outcome** (all its layers, SQL and server included) = one branch = one PR. Tasks are never cut by layer; a large task is split into **increments in its implementation plan**, not into more tasks.
7. **Ask instead of guessing.** Ambiguities go into the "Open questions" section and are escalated to the human. We do not invent business requirements.
8. **Documents are concise and verifiable.** Every requirement must be verifiable (measurable, testable). We avoid words like "fast", "intuitive", "etc." without a criterion.

**Language.** Communication with the human follows `communication_language` from the project's bykai configuration (default: `pl`, Polish); document prose follows `document_language` (default: `en`); headings, frontmatter, identifiers, code and commit messages are always English.

## 2. Project context

bykai is technology-agnostic. Architecture and technology conventions are defined **at the project level** (skill `standards-init`): `docs/architecture.md`, `docs/standards/*.md` (each with a `scope`), ADRs and the `## Project standards` index in AGENTS.md.

Before working on code or a plan, every agent: (1) reads AGENTS.md, (2) determines the paths being changed, (3) reads `docs/architecture.md`, the standards with `scope: ["**"]` and the standards whose `scope` matches those paths. During task execution the applicable standards are listed in the plan's "Project standards" section and passed in the brief. No standard for an area → defaults and the patterns in existing code apply; report the gap as a suggestion (`/bykai:standards-init`). A standards violation is a finding of at least `MEDIUM`.

**Precedence:** human instruction in the conversation > approved SPEC and task plan > ADRs (`accepted`) > `docs/architecture.md` > matching `docs/standards/*.md` > AGENTS.md > bykai defaults (`engineering-principles`, `testing-strategy`, `code-delivery`).

**Model selection** is done by whoever delegates (skill `model-routing`); agents never choose their model.

## 3. Artifacts, validation and approval

- Every artifact has YAML frontmatter with a `type` and the mandatory `##` sections of its schema. Templates: `references/schemas/<type>.md`; directory map, IDs and default configuration: [references/artifacts.md](references/artifacts.md); a filled-in example: `references/examples/`.
- **After saving any artifact, validate it** — a validation error means the artifact is not ready:
  ```bash
  python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/validate_docs.py <file-or-directory>
  ```
- Mechanical edits of artifacts (approval with `approved_by`, LOW finding rows, run report rows, test isolation lock, full-run evidence, context packs) go through `python3 ${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/scripts/bykai_tool.py <command>` (`--help` lists them); it keeps line endings. On Windows use `python` or `py -3` instead of `python3`.
- **Approval:** an agent sets at most `review` and asks; `approved` is set by a human or by the orchestrator under the rules of the process map §3.

## 4. Rules for changes along the way

- Discovering during implementation that the specification is wrong/incomplete → stop, add a question to `Open questions` in the SPEC, set the task to `blocked`, report to the human.
- **References in long-lived documents** (SPEC, db-plan, contract documents, architecture, standards, codebase analysis): point to code by **file and symbol** (`src/auth/login.ts` → `login()`) and to documents by **section or ID** (`db-plan § Access patterns, AP-02`) — never by line number, which goes stale with the next edit. Line numbers are allowed only in review and DoD reports, which describe one moment in time.
- **One version bump per task.** db-plan, contract documents and standards edited during a task get their `version` bump and "Change history" entry **once, at the task's delivery step** — not after every edit.
- Change to an approved specification → new version (`version` +1 in the minor/major part), an entry in `Change history`, review of the tasks affected by the change.
- A test "fails because it is wrong" → the implementer **does not fix the test on its own**. It reports the discrepancy; the test is fixed by `contract-test-writer` after checking it against the contract/specification.

## 5. Per-project configuration

The project's AGENTS.md may contain a `## bykai configuration` section overriding the default values (paths, test commands, autonomy level, coverage threshold, languages). Always read it before starting work. Default values: [references/artifacts.md](references/artifacts.md#default-configuration).
