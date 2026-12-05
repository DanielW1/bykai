---
name: engineering-principles
description: Implementation and architecture principles for bykai projects — module structure, layer boundaries, error handling, security, configuration, logging, dependencies, code style and architecture decisions (ADR). Use when designing a solution, planning an implementation, writing code and reviewing code.
---

# Implementation and architecture principles

These principles are **defaults and technology-agnostic**. A project defines its concrete architecture and technology conventions in `docs/architecture.md` and `docs/standards/*.md` (skill `standards-init`) — those documents, ADRs and AGENTS.md take precedence. Deviating from a principle in new code requires a justification in the plan (section "Approach") or in an ADR.

## Architecture

1. **Modularity by domain, not by technical layer.** Code is grouped into modules matching business areas (`orders/`, `billing/`), and split into layers inside each module. Default style: modular monolith; microservices only with an ADR.
2. **Dependencies point towards the domain** (hexagonal / clean architecture):
   - `domain` — entities, value objects, business rules; zero dependencies on frameworks, I/O or the database.
   - `application` — use cases (orchestration), ports (interfaces) to the outside world.
   - `infrastructure` — adapters: database, HTTP clients, queues, file system.
   - `interface` / `api` — controllers, CLI, UI; DTO ↔ application model mapping.
   An inner layer never imports an outer one.
3. **A module's public API is explicit** (e.g. `index.ts`, `__init__.py`, an `api` package). Other modules do not reach into a module's internals. The contracts in the implementation plan are exactly these public APIs.
4. **Contract before implementation.** Signatures, types and schemas (OpenAPI/JSON Schema/types) first, implementation second. Contracts are stable; changing a contract means changing the plan.
5. **Simple > clever.** YAGNI: we do not build abstractions "just in case". An abstraction is introduced at the second or third repetition, or at an I/O boundary (port) to enable testing.
6. **Architecture decisions are recorded as ADRs** (`docs/adr/ADR-NNN-<slug>.md`: Context, Decision, Consequences, Alternatives, Status). An ADR is required when a decision introduces a significant new technology/dependency, changes module boundaries, or is hard to reverse.

## Implementation

1. **Readability:** names from the domain language (glossary in the SPEC), functions that do one thing, no "magic numbers" (named constants; BR rules as named constants/functions with a `BR-NNN` comment).
2. **Immutability by default**, side effects at the edges (in adapters), pure logic in the domain.
3. **Validation at the system boundary** (API, CLI, data import) — inside, correct types are assumed. Use schemas (zod, pydantic, etc.) instead of hand-written `if`s.
4. **Error handling:**
   - domain errors are explicit and typed (error classes / Result), named in the domain language,
   - we do not swallow exceptions; `catch` only where we can do something or add context,
   - technical errors are mapped to API responses in one place (middleware/handler),
   - user-facing messages carry no technical details; details go to the logs.
5. **Security (always):**
   - no secrets in code or the repository — configuration via environment variables / secret manager, a `.env.example` file without values,
   - parameterized queries (no SQL string concatenation), output escaping in the UI,
   - authorization checked server-side for every resource (deny by default),
   - passwords: argon2id/bcrypt; tokens: short-lived, constant-time comparisons,
   - dependencies from trusted sources, pinned versions (lockfile), no unused packages,
   - personal data minimized and never logged.
6. **Configuration:** 12-factor; validated at startup (fail fast), a single configuration access layer.
7. **Logging and observability:** structured logs (JSON) with levels, a request correlation ID, no sensitive data. Key business operations logged at `info` level, errors with context.
8. **Persistence:** schema changes only via migrations (versioned, in the repo, backward compatible where possible: expand → migrate → contract). Transactions at the use-case boundary.
9. **Performance:** correctness and simplicity first; optimize only with a measurement or an NFR requirement. Avoid N+1, paginate lists, indexes consistent with the db-plan.
10. **External dependencies:** a new library requires justification (maintenance, license, size, security). Wrap it in an adapter if it sits in core logic.
11. **Dead code and TODOs:** no commented-out code. `TODO` only with a task reference (`TODO(TASK-012): ...`).
12. **Comments** explain "why", not "what". Public APIs are documented (docstring/JSDoc) with a reference to the FR/BR if they follow from a business rule.

## Consistency with the project

- Before writing new code, find 1–2 similar places in the project and follow their patterns (naming, structure, error handling, tests).
- The project's formatter and linter override the agent's preferences.
- Do not refactor code outside the task scope "along the way" — report it as a proposal for a new task.

## Architecture review checklist (for the plan and review)

- [ ] Dependency direction consistent with the layers; domain has no infrastructure imports
- [ ] Module public API explicit and consistent with the plan's contracts
- [ ] Input validation at the boundary; domain errors typed
- [ ] No secrets, parameterized SQL, server-side authorization
- [ ] Schema changes via migrations
- [ ] New dependencies justified; significant decisions have an ADR
- [ ] Code consistent with existing project patterns
