# AGENTS.md

Repozytorium wtyczki Claude Code **bykai**: uprzęży agentowej do budowania projektów od podstaw. Opis dla ludzi: [README.md](README.md).

## Komendy

```bash
python3 -m unittest discover -s tests                         # wszystkie testy
python3 -m unittest tests.test_validate_docs                   # jeden moduł testów
python3 skills/delivery-process/scripts/validate_docs.py skills/delivery-process/references/ --strict
claude plugin validate .                                       # walidacja manifestów i komponentów
claude --plugin-dir .                                          # uruchomienie Claude Code z lokalną wtyczką
```

## Struktura

```
.claude-plugin/plugin.json        manifest wtyczki (name, version, description)
.claude-plugin/marketplace.json   marketplace z jedną wtyczką (source: ./)
skills/<nazwa>/SKILL.md           skille; materiały pomocnicze w references/, skrypty w scripts/
skills/delivery-process/          konstytucja procesu + schematy (references/schemas/, schemas.json),
                                  przykłady (references/examples/), walidator (scripts/validate_docs.py)
agents/<nazwa>.md                 subagenci (frontmatter: name, description, tools, model, skills)
commands/<nazwa>.md               komendy /bykai:<nazwa> (frontmatter: description, argument-hint)
hooks/hooks.json                  hook PreToolUse izolacji testów
hooks/test_isolation_guard.py     implementacja hooka
tests/                            testy unittest (walidator, hook, spójność wtyczki)
```

## Zasady zmian

- **Język treści: polski.** Identyfikatory, nazwy plików i pola frontmattera po angielsku (`status: approved`).
- **Jedno źródło prawdy.** Reguły procesu są w `delivery-process`, testów w `testing-strategy`, architektury w `engineering-principles`, dostarczania i DoD w `code-delivery`. Pozostałe skille, agenci i komendy odwołują się do nich i nie powtarzają ich treści.
- **Podział ról.** Komendy orkiestrują: prowadzą dialog z człowiekiem i delegują pracę do agentów. Agenci wykonują jedną rolę i nie rozmawiają z człowiekiem; brakujące informacje zwracają jako pytania. Skille opisują metodę.
- **Zmiana schematu dokumentu** wymaga zmiany w trzech miejscach naraz: szablonu w `references/schemas/<typ>.md`, definicji w `references/schemas.json` i, jeśli trzeba, przykładu w `references/examples/`. Testy pilnują spójności szablonów i przykładów ze schematem.
- **Nowy skill, agent lub komenda:**
  - nazwa pliku lub katalogu musi być równa polu `name`,
  - `description` mówi, co komponent robi i kiedy go użyć,
  - agenci deklarują `skills:` wyłącznie z istniejących skilli,
  - komendy odwołują się do istniejących agentów i komend.
  Pilnuje tego `tests/test_plugin_structure.py`.
- **Ścieżki do plików wtyczki** w treści skilli i komend zapisuj jako `${CLAUDE_PLUGIN_ROOT}/...`. Linki względne są dopuszczalne tylko w obrębie katalogu skilla.
- **Skrypty:** Python 3.9+, wyłącznie biblioteka standardowa. Każdy skrypt ma testy w `tests/`.
- **Wersjonowanie:** SemVer w `.claude-plugin/plugin.json`. Zmiana schematu dokumentów niekompatybilna wstecz podbija wersję minor (przed 1.0) i trafia do opisu zmian.

## Proces w tym repozytorium

- Gałęzie, commity (Conventional Commits) i PR według `skills/code-delivery/SKILL.md`.
- Przed commitem: testy, `claude plugin validate .` i walidator na `skills/delivery-process/references/`.
