---
type: spec
id: SPEC-001
title: <Feature / area name>
version: 0.1.0
status: draft            # draft | review | approved | superseded
prd: docs/prd.md
sources: [docs/requirements/<document>]
e2e: required            # required | not-required — whether the area requires e2e tests
---

# SPEC-001: <Name>

## Context and goal
<Why this feature exists, which PRD goal (G-xx) and user stories (US-xxx) it delivers.>

## Sources
| ID | Source | Excerpt / section | Requirement summary |
|----|--------|-------------------|---------------------|
| REQ-001 | docs/requirements/<file> | §3.2 | <what the document says> |

## Scope
### In scope
- <...>
### Out of scope
- <...>

## Glossary
| Term | Definition |
|------|------------|

## Actors
| Actor | Description | Permissions |
|-------|-------------|-------------|

## Functional requirements

### FR-001: <Requirement name>
- **Source:** REQ-001
- **Priority:** Must | Should | Could
- **Description:** <The system MUST ... — one behavior, unambiguously.>
- **Acceptance criteria:**
  - **AC-001.1** — <scenario name>
    - *Given* <initial state>
    - *When* <action>
    - *Then* <observable result>
  - **AC-001.2** — <error / edge scenario>
    - *Given* ...
    - *When* ...
    - *Then* ...

## Business rules
| ID | Rule | Applies to |
|----|------|------------|
| BR-001 | <rule, e.g. limit, formula, condition> | FR-001 |

## Non-functional requirements
| ID | Category | Requirement (measurable) | Verification method |
|----|----------|--------------------------|---------------------|
| NFR-001 | Performance | p95 response < 300 ms at 50 rps | load test |

## Data model (conceptual)
**Data impact:** new      <!-- none | new | changed — does this spec add or change stored data? -->

<Entities and attributes this specification needs, in glossary terms, with the FR/BR that need them; what is new or changed vs. docs/database/db-plan.md. With `none`: one sentence why.>

## Interfaces and integrations
<Endpoints/commands/events at the behavior level: input, output, errors. No implementation details.>

## Edge cases and error handling
| Situation | Expected behavior | AC |
|-----------|-------------------|----|

## End-to-end scenarios
<Key user paths spanning multiple FRs — the basis for e2e tests.>
- **E2E-1:** <name> — steps: ... — covers: AC-001.1, AC-002.1

## Assumptions
- <assumption made in the absence of information>

## Open questions
- [ ] <question> (blocks: FR-00x)

## Traceability matrix
| REQ | FR | AC | TASK |
|-----|----|----|------|
| REQ-001 | FR-001 | AC-001.1, AC-001.2 | (filled in by /bykai:tasks) |

## Change history
| Version | Date | Change | Author |
|---------|------|--------|--------|
| 0.1.0 | | First version | |
