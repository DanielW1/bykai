---
type: architecture
title: Architecture <project>
version: 0.1.0
status: draft            # draft | approved
scope: ["**"]
---

# Architecture <project>

## Architecture style
<e.g. modular monolith with hexagonal architecture inside modules; rationale and ADR.>

## Modules and boundaries
| Module | Responsibility | Location | Public API |
|--------|----------------|----------|------------|

## Layers and dependency rules
<Layers, allowed import directions, how this is enforced (e.g. linter rules, architecture tests).>

## Flows and integrations
<Key flows (mermaid diagram), communication between modules (calls, events), external services.>

## Data
<Where and how modules store data, data ownership, reference to docs/database/.>

## Cross-cutting concerns
<Authentication and authorization, configuration, logging, error handling, transactions, cache.>

## Deviations from bykai defaults
<Where the project deliberately departs from engineering-principles and why. "None" if there are none.>

## Decisions
| ADR | Decision | Status |
|-----|----------|--------|
