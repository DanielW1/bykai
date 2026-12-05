---
description: Niezależna recenzja artefaktu procesu (PRD, SPEC, plan, db-plan, tech-stack) z listą problemów i werdyktem
argument-hint: "<ścieżka dokumentu lub ID, np. SPEC-002 / TASK-004>"
---

Zrecenzuj artefakt: **$ARGUMENTS**

1. Ustal ścieżkę: dla `SPEC-NNN` → `docs/specs/SPEC-NNN-*.md`; dla `TASK-NNN` → `docs/tasks/TASK-NNN-*/plan.md` (a jeśli brak planu — `task.md`); w innym wypadku traktuj argument jako ścieżkę.
2. Deleguj do agenta `artifact-reviewer`.
3. Przedstaw tabelę problemów i werdykt. Zaproponuj, który agent/komenda naniesie poprawki — nie poprawiaj sam bez zgody.
