# AGENTS.md

Repository of the **bykai** Claude Code plugin: an agent harness for building projects from scratch. Description for humans: [README.md](README.md).

## Commands

```bash
python3 -m unittest discover -s tests                         # all tests
python3 -m unittest tests.test_validate_docs                   # a single test module
python3 skills/delivery-process/scripts/validate_docs.py skills/delivery-process/references/ --strict
claude plugin validate .                                       # validate manifests and components
claude --plugin-dir .                                          # run Claude Code with the local plugin
```

## Structure

```
.claude-plugin/plugin.json        plugin manifest (name, version, description)
.claude-plugin/marketplace.json   marketplace with a single plugin (source: ./)
skills/<name>/SKILL.md            skills; supporting material in references/, scripts in scripts/
skills/delivery-process/          process constitution (SKILL.md, preloaded by agents — keep it lean),
                                  process map for orchestrators (references/process-map.md),
                                  schemas (references/schemas/, schemas.json),
                                  examples (references/examples/), validator (scripts/validate_docs.py),
                                  orchestrator helper (scripts/bykai_tool.py)
agents/<name>.md                  subagents (frontmatter: name, description, tools, model, skills)
commands/<name>.md                /bykai:<name> commands (frontmatter: description, argument-hint)
hooks/hooks.json                  PreToolUse test isolation hook
hooks/run_python.sh               hook launcher: finds python3 / python / py -3 (Windows), fails closed for isolated agents without Python
hooks/test_isolation_guard.py     hook implementation
LICENSE                           MIT
CHANGELOG.md                      changes per version
tests/                            unittest tests (validator, hook, plugin consistency)
```

## Change rules

- **Content language: English** for all harness content (skills, agents, commands, templates, scripts). The harness talks to the human in the project's `communication_language` (default Polish).
- **Single source of truth.** Process rules live in `delivery-process`, testing rules in `testing-strategy`, architecture in `engineering-principles`, delivery and DoD in `code-delivery`. Other skills, agents and commands refer to them and do not repeat their content.
- **Separation of roles.** Commands orchestrate: they run the dialogue with the human and delegate work to agents. Agents perform a single role and do not talk to the human; they return missing information as questions. Skills describe the method.
- **Changing a document schema** requires changes in three places at once: the template in `references/schemas/<type>.md`, the definition in `references/schemas.json` and, if needed, the example in `references/examples/`. Tests keep the templates and examples consistent with the schema.
- **New skill, agent or command:**
  - the file or directory name must equal the `name` field,
  - `description` says what the component does and when to use it,
  - agents declare `skills:` only from existing skills,
  - commands refer to existing agents and commands.
  This is enforced by `tests/test_plugin_structure.py`.
- **Context budget.** Skills listed in an agent's `skills:` are loaded on every call of that agent, and every description is loaded in every turn. Keep preloaded skills to the rules the agent needs; move orchestrator-only or situational detail to `references/` with an explicit pointer; keep descriptions short; user-triggered heavy commands use `disable-model-invocation: true`. `tests/test_plugin_structure.py` (ContextBudget) guards this.
- **Paths to plugin files** in the content of skills and commands are written as `${CLAUDE_PLUGIN_ROOT}/...`. Relative links are allowed only within a skill's directory.
- **Scripts:** Python 3.9+, standard library only. Every script has tests in `tests/`. Hooks call Python through `hooks/run_python.sh`, never `python3` directly (Windows has no `python3`).
- **Versioning:** SemVer in `.claude-plugin/plugin.json`. A backward-incompatible change to the document schema bumps the minor version (before 1.0) and goes into the changelog.

## Process in this repository

- Branches, commits (Conventional Commits) and PRs according to `skills/code-delivery/SKILL.md`.
- Before committing: tests, `claude plugin validate .` and the validator on `skills/delivery-process/references/`.
