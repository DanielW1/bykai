---
name: spec-authoring
description: Turning business requirements analysis documents (notes, BRDs, e-mails, transcripts, PRDs) into a SPEC-NNN functional specification — extracting REQ requirements, FR functional requirements with Given/When/Then acceptance criteria, business rules, NFRs, edge cases, e2e scenarios and the traceability matrix. Use when creating or updating specifications in docs/specs/.
---

# Writing a functional specification

A specification describes **observable system behavior** — precisely enough that tests can be written from it (without knowing the code). It does not describe implementation.

## Workflow

1. **Input**: documents from `docs/requirements/` or ones pointed to by the user (PDF, DOCX, MD, notes), `docs/prd.md`, the glossary and existing SPECs (to avoid duplication and keep numbering), `docs/database/db-plan.md`.
2. **Requirement extraction** — go through the documents one by one and list every requirement statement (must/should/may, rules, numbers, exceptions) as `REQ-NNN` with its source (file + section/page) and a summary. Skip nothing; mark what is out of scope as out of scope.
3. **Requirement quality analysis** — for each REQ check: unambiguity, completeness, consistency with other REQs and the PRD, testability, feasibility. Problems found → **Open questions** (noting which FRs they block) or **Assumptions** (when a reasonable presumption exists, clearly marked). Contradictions between sources are always a question.
4. **Splitting into specifications** — one SPEC = one coherent functional area (e.g. "Authentication", "Shopping cart"). A large document → several SPECs. An area with < 3 FRs → merge it into a related SPEC.
5. **Functional requirements** `FR-NNN` — each describes **one behavior**, in the form "The system MUST/SHOULD ...", with its source (REQ) and MoSCoW priority.
6. **Acceptance criteria** `AC-NNN.k` (FR number + sequence) in Given/When/Then format:
   - at least one AC for the happy path and one for an error/edge case for every Must FR,
   - concrete data in examples (boundary values from rules: "5 failed attempts", "amount 0.00"),
   - Then describes an **observable** result (a response, state visible through the API/UI, an event), not internal state.
7. **Business rules** `BR-NNN` — formulas, limits, conditions; name the FRs they apply to.
8. **NFR** `NFR-NNN` — measurable, with a verification method.
9. **Edge cases and errors** — a table situation → behavior → AC. Systematically: empty/maximum values, duplicates, concurrency, missing permissions, unavailable dependencies, time zones, idempotency.
10. **Data model (conceptual)** — list the stored data the FRs/BRs need (entities and attributes in glossary terms, each with the FR/BR that needs it), compare with `docs/database/db-plan.md` and declare `**Data impact:** none | new | changed`. `new`/`changed` → the data model must be updated (`/bykai:db-plan update`) before task breakdown.
11. **End-to-end scenarios** `E2E-n` — key paths spanning multiple FRs; set `e2e: required` in the frontmatter according to the rules in `testing-strategy` §4.
12. **Traceability matrix** REQ → FR → AC (the TASK column is filled in during breakdown). Every in-scope REQ must have an FR.
13. **Save and validate**: `docs/specs/SPEC-NNN-<slug>.md` according to the [spec](${CLAUDE_PLUGIN_ROOT}/skills/delivery-process/references/schemas/spec.md) schema; the validator must pass. Status `review`.
14. **Gate**: present the human with a summary (number of FRs/ACs, data impact, assumptions, **open questions**) and ask for answers/approval. `approved` is possible only with no open `- [ ]` questions (the validator checks this).

## Writing rules

- Glossary language — the same concepts always in the same words; a new concept → into the glossary.
- Words forbidden without a criterion: "fast", "easy", "intuitive", "appropriate", "etc.", "all possible".
- Do not describe the UI pixel by pixel or the technology; describe information and behavior.
- Updating an approved SPEC: new version, an entry in the change history, IDs are never reused, changed FRs are marked in the history.
