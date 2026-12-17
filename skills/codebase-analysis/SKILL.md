---
name: codebase-analysis
description: Systematically analyses an existing (brownfield) project — stack, structure, architecture, data flows, data model, tests, CI/CD, conventions, technical debt and risks — ending with a docs/codebase/analysis.md report that serves as the basis for generating README and AGENTS.md. Use when entering an unfamiliar repository, before the first task in an existing project, or to refresh its documentation.
---

# Existing project analysis

Principle: **only facts with evidence**. Every statement in the report has a source (file + symbol or section, a command result) — no line numbers, the analysis is long-lived (`delivery-process` §6). Mark hypotheses as hypotheses.

## Flow

1. **Inventory** (a quick pass, without reading everything):
   - manifest files: `package.json`, `pyproject.toml`, `go.mod`, `pom.xml`, `Cargo.toml`, `Gemfile`, `composer.json`, `*.csproj`,
   - configuration: `Dockerfile`, `docker-compose*`, `.env.example`, `Makefile`, `justfile`, CI (`.github/workflows`, `.gitlab-ci.yml`),
   - existing documentation: README, AGENTS.md, CLAUDE.md, `docs/`, ADRs, CONTRIBUTING,
   - statistics: number of files per language, largest directories (`git ls-files | ...`), activity (`git log --since`).
2. **Stack and commands**: languages, frameworks, versions, package manager; scripts (install/dev/test/lint/build/migrate). If safe (no external side effects), run the tests and lint to check their state.
3. **Structure and architecture**: entry points (main, server, router), modules and their boundaries, dependency direction (imports), patterns (layers, DI, CQRS...). Module diagram in mermaid.
4. **Key flows**: trace the 1–3 most important paths (e.g. HTTP request → controller → service → repository → database).
5. **Data model**: ORM/migrations/schemas; entities and relationships; an ERD diagram if possible.
6. **Tests**: framework, location, kinds (unit/integration/e2e), approximate coverage, quality (do they test behaviour?), whether they pass.
7. **Conventions**: naming, error handling, validation, logging, commit style (`git log --oneline -30`), branching strategy.
8. **External integrations** and configuration (environment variables — names, not values).
9. **Technical debt and risks**: outdated dependencies, missing tests in critical places, TODO/FIXME (count), dead code, security issues (secrets in the repo!), inconsistencies.
10. **Report**: `docs/codebase/analysis.md` per [references/analysis-template.md](references/analysis-template.md).
11. **Documentation**: based on the report, the `project-docs` skill (mode B) creates/updates README.md and AGENTS.md, and the `standards-init` skill creates `docs/architecture.md` and `docs/standards/*` describing the actual conventions (per technology/area, with scope).

## Tips

- For large repositories split the work: inventory → parallel analyses of areas (e.g. a `codebase-analyst` agent per module) → synthesis.
- Do not modify code during the analysis. Do not run commands with external side effects (deploys, migrations on a remote database, sending e-mails).
- Secrets found: do not copy their values into the report — point to the file and recommend rotation.
