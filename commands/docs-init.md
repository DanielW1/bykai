---
description: Wygenerowanie README.md, AGENTS.md i CLAUDE.md dla nowego projektu na podstawie PRD i stosu technologicznego
argument-hint: "[dodatkowe uwagi]"
---

Wygeneruj dokumentację startową nowego projektu. Uwagi: $ARGUMENTS

1. Wczytaj skill `bykai:project-docs`. Sprawdź dostępność `docs/prd.md` i `docs/tech-stack.md` (wymagane), `docs/adr/*`, `docs/database/*` (opcjonalne). Jeśli w repo jest już istotny kod — zaproponuj zamiast tego `/bykai:analyze-codebase`.
2. Deleguj do agenta `docs-writer` w trybie `new`.
3. Pokaż człowiekowi listę plików, komendy oznaczone jako planowane i sekcję `Konfiguracja bykai` do potwierdzenia (szczególnie `autonomy` i komendy testów).
4. Jeśli brak `docs/architecture.md` / `docs/standards/` — zaproponuj `/bykai:standards`.
5. Jeśli projekt nie ma jeszcze kodu — zaproponuj utworzenie zadania scaffoldingu (np. przez `/bykai:spec` dla obszaru „Fundamenty projektu” albo bezpośrednio zadanie `infra`).
