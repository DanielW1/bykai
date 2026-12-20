---
name: model-routing
description: Tool-agnostic model selection — role tiers (deep/standard/light), profiles, escalation, tier→model adapter per tool. Use whenever delegating to an agent or configuring model cost and quality.
---

# Model routing

Goal: pay for strong models only where reasoning quality multiplies downstream (requirements, contracts, data model, security), and use cheaper models for work that follows an approved plan or a template. The policy is expressed in **tiers**, never in model names, so it survives a change of tool or model family; only the **adapter** (tier → model) is tool-specific.

## 1. Tiers

| Tier | Meaning | Typical work |
|------|---------|--------------|
| `deep` | strongest reasoning available | ambiguity, decisions that are expensive to undo, adversarial thinking |
| `standard` | strong general model | executing an approved plan, writing tests from contracts, structured reviews |
| `light` | fast, cheap model | template-driven, mechanical or summarising work |

## 2. Role → tier (single source of truth)

`deep` — roles whose mistakes propagate to everything downstream (requirements, task analysis, contracts and plan, data model, stack, security review); `standard` — work against an approved plan, contract or checklist (implementation, tests, code and artifact review, breakdown, DoD); `light` — template work (docs). The `implementation-planner` also runs the combined analysis + plan stage.

| Agent | Tier | Floor |
|-------|------|-------|
| `spec-writer` | deep | standard |
| `task-analyst` | deep | standard |
| `implementation-planner` | deep | standard |
| `database-architect` | deep | standard |
| `tech-stack-analyst` | deep | standard |
| `security-reviewer` | deep | standard |
| `implementer` | standard | standard |
| `contract-test-writer` | standard | standard |
| `e2e-test-writer` | standard | standard |
| `code-reviewer` | standard | standard |
| `artifact-reviewer` | standard | standard |
| `task-planner` | standard | light |
| `product-manager` | standard | light |
| `brainstorm-facilitator` | standard | light |
| `codebase-analyst` | standard | light |
| `quality-gate` | standard | light |
| `docs-writer` | light | light |

**Floor** is the lowest tier the role may run on under any profile; it protects quality-critical roles from the `economy` profile.

## 3. Profiles

Configured by `model_profile` in the project's bykai configuration:

- `balanced` (default) — tiers as in the table.
- `economy` — every role one tier lower, never below its floor.
- `quality` — every role on `deep`.
- `inherit` — no routing: every agent runs on the session's model (the behaviour of the agent definitions, `model: inherit`). Use it when the tool cannot select a model per agent or the human wants one model everywhere.

**Per invocation:** `--profile <name>` in the arguments of any bykai command overrides `model_profile` for that command — for a pipeline, for the whole run (recorded in the run report's `profile` field and kept on `--resume` unless a new `--profile` is given). Precedence: `--profile` > `model_profile` > `balanced`.

`model_overrides` sets a role's tier directly (`implementer=deep, docs-writer=standard`) and wins over the profile (but not over the floor unless the human set it explicitly). With the `inherit` profile, overrides are ignored — routing is off.

## 4. Escalation (per invocation)

Start from the profile tier and raise it by one level (max `deep`) when:

1. the task is **security-sensitive** — its plan/analysis flags authentication, authorization/permissions, personal data, secrets or cryptography — for `implementer`, `contract-test-writer` and `code-reviewer`. Size (M or L), money or data migration alone do **not** escalate: these roles stay on `standard`;
2. a review fix round starts with HIGH/MEDIUM findings still open after round 2 — the `implementer` in round 3;
3. the same agent failed the same step once (tests still red after GREEN, invalid artifact after a fix round) — the retry;
4. `artifact-reviewer` reported a HIGH issue in an artifact — the author's fix round.

Do not raise a tier for any other reason (size, complexity, length of the plan).

Lower it by one level (not below the floor) for size **S** tasks with `tdd: not-applicable` — `implementer` and `code-reviewer` only.

**Combined analysis + plan** (small, low-risk tasks — the process map §4 (`delivery-process/references/process-map.md`)): one `implementation-planner` call at its tier replaces the `task-analyst` + `implementation-planner` pair. Size L or security/data-sensitive tasks keep both stages and both `deep` calls; never combine to save cost on those.

Escalation never lowers a tier the human set explicitly. Record every non-default choice (escalation, override) in the run report's Stage log (`Model` column) or, outside a pipeline, in `implementation-notes.md` → Decisions.

## 5. Adapter: tier → concrete model

The project declares which tool runs the harness and how tiers map to that tool's models:

```yaml
model_tool: claude-code              # claude-code | <other tool name>
model_map: deep=opus, standard=sonnet, light=haiku
```

Built-in adapter for `claude-code` (used when `model_map` is absent): `deep=opus`, `standard=sonnet`, `light=haiku`. The aliases always point to the newest model of each family, so the mapping does not need updating when models are released. Pass the resolved value as the `model` parameter of the agent invocation; it takes precedence over the agent's `model: inherit`.

**Another tool or model family.** Only the adapter changes: set `model_tool` and a `model_map` with the identifiers that tool accepts. Map by **capability** (`deep` = the strongest reasoning model, `light` = the cheapest that still follows structured instructions reliably); tiers may collapse (`deep=standard=X`), but a higher tier never gets a weaker model than a lower one. If the tool cannot pick a model per delegated agent, use `model_profile: inherit` and tell the human routing is off. After switching, run one task in `step` mode before using `auto`.

If `model_map` refers to a tier with no value, fall back to the next higher tier that has one; if none, `inherit`.

## 6. Orchestrator procedure

Before every agent delegation:

1. Take the profile from `--profile` if given, else `model_profile`; read `model_overrides`, `model_tool`, `model_map` from the bykai configuration (defaults: `balanced`, none, `claude-code`, built-in adapter).
2. Tier = override, else role tier adjusted by the profile, clamped to the floor.
3. Apply escalation (§4).
4. Resolve the model via the adapter (§5) and pass it with the delegation. With `inherit`, pass nothing.

Agents themselves never choose or change their model.
