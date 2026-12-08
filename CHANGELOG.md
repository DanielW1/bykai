# Changelog

All notable changes to the bykai plugin. Versions follow SemVer; before 1.0 a backward-incompatible change to the document schemas bumps the minor version.

## 0.3.0

### Changed (breaking for existing `db-plan.md` and SPEC documents)
- `db-plan` schema: new frontmatter fields `paradigm` (relational | document | key-value | wide-column | graph | mixed) and `specs` (covered SPECs); new sections "Domain model", "Access patterns", "Traceability", "Change history"; "ERD diagram" renamed to "Data model diagram"; every entity needs a `**Source:**` line with US/FR/BR/NFR references.
- `spec` schema: "Data model (conceptual)" must declare `**Data impact:** none | new | changed`.

### Added
- Data model derived from the PRD and specs with traceability in both directions; non-relational modelling guidance (document, key-value/wide-column, graph).
- `/bykai:db-plan update` mode: brings the model in line with new or changed specs (additive vs breaking changes, expand → migrate → contract).
- Validator: cross-document check (directory mode) reporting specs with data impact that the data model plan does not cover; check that entities have sources.
- Task breakdown and `/bykai:status` enforce/report data model coverage.
- Example `references/examples/database/db-plan.md`.

## 0.2.0

- All harness content in English; the harness talks to the human in `communication_language` (default Polish), document prose follows `document_language`.
- Post-implementation code review and security review loop (`implementation-review`, `code-reviewer`, `security-reviewer`, `/bykai:review`): HIGH/MEDIUM fixed, LOW recorded in `implementation-notes.md`, max 3 rounds, unresolved findings escalated.
- `project-standards` renamed to `standards-init` (skill and command).
- MIT license.

## 0.1.0

- Initial harness: process constitution with document schemas and validator, discovery skills (brainstorming, PRD, tech stack, README/AGENTS.md, codebase analysis, database design), specification, task breakdown, analysis, planning, TDD implementation with a contract-only test writer isolated by a hook, Definition of Done gate, project-level standards.
