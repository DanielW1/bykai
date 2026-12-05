#!/usr/bin/env python3
"""Hook PreToolUse bykai: izolacja agenta piszącego testy od implementacji.

Działa tylko, gdy istnieje plik `.bykai/test-isolation.json` w katalogu projektu
(tworzy go orkiestrator na czas fazy RED) i tylko dla agentów wymienionych w polu
`agents` (domyślnie contract-test-writer i e2e-test-writer).

Format pliku blokady:
    {
      "task": "TASK-012",
      "deny":  ["src/**"],
      "allow": ["src/**/contracts/**", "src/**/*.types.ts"],
      "agents": ["contract-test-writer", "e2e-test-writer"]   # opcjonalne
    }

Ścieżka jest zablokowana, gdy pasuje do `deny` i nie pasuje do `allow`.
Kod wyjścia 2 + komunikat na stderr = odmowa wykonania narzędzia.
To zabezpieczenie typu "best effort" — uzupełnia kolejność pracy (testy przed kodem)
i instrukcje agenta, nie zastępuje ich.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import sys
from functools import lru_cache
from pathlib import Path

MARKER = Path(".bykai") / "test-isolation.json"
DEFAULT_AGENTS = ["contract-test-writer", "e2e-test-writer"]
GIT_HISTORY_RE = re.compile(r"\bgit\s+(show|log\s+.*-p|log\s+.*--patch|diff|blame)\b")


@lru_cache(maxsize=None)
def glob_to_regex(pattern: str) -> re.Pattern:
    pattern = pattern.strip()
    if pattern.startswith("./"):
        pattern = pattern[2:]
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def static_prefix(pattern: str) -> str:
    parts = []
    for part in pattern.strip("/").split("/"):
        if any(ch in part for ch in "*?["):
            break
        parts.append(part)
    return "/".join(parts)


def matches(rel: str, patterns: list[str]) -> bool:
    return any(glob_to_regex(p).match(rel) for p in patterns)


def find_root(start: Path) -> Path | None:
    env_root = os.environ.get("CLAUDE_PROJECT_DIR")
    candidates = [Path(env_root)] if env_root else []
    candidates += [start, *start.parents]
    for c in candidates:
        if (c / MARKER).is_file():
            return c
    return None


def relative(path_str: str, cwd: Path, root: Path) -> str | None:
    p = Path(path_str)
    if not p.is_absolute():
        p = cwd / p
    try:
        rel = os.path.relpath(os.path.normpath(p), root)
    except ValueError:
        return None
    if rel.startswith(".."):
        return None
    return "" if rel == "." else rel.replace(os.sep, "/")


def is_denied(rel: str, cfg: dict) -> bool:
    return matches(rel, cfg.get("deny", [])) and not matches(rel, cfg.get("allow", []))


def is_ancestor_of_denied(rel: str, cfg: dict) -> bool:
    """Katalog obejmujący zabroniony obszar (np. grep po całym repo)."""
    for pattern in cfg.get("deny", []):
        prefix = static_prefix(pattern)
        if not prefix:
            continue
        if rel == "" or prefix == rel or prefix.startswith(rel + "/"):
            return True
    return False


def decide(data: dict, root: Path, cfg: dict) -> str | None:
    """Zwraca powód odmowy albo None, gdy wolno."""
    agent = (data.get("agent_type") or "").split(":")[-1]
    if agent not in cfg.get("agents", DEFAULT_AGENTS):
        return None

    tool = data.get("tool_name", "")
    tin = data.get("tool_input", {}) or {}
    cwd = Path(data.get("cwd") or os.getcwd())
    task = cfg.get("task", "bieżące zadanie")
    hint = (f"Izolacja testów ({task}): agent testów zna tylko kontrakty i specyfikację. "
            "Czytaj SPEC, sekcje planu Kontrakty/Strategia testów, pliki kontraktów i istniejące testy. "
            "Jeśli kontrakt jest niewystarczający — zgłoś lukę zamiast czytać implementację.")

    if tool in ("Read", "NotebookRead"):
        rel = relative(tin.get("file_path") or tin.get("notebook_path") or "", cwd, root)
        if rel is not None and is_denied(rel, cfg):
            return f"Odmowa odczytu '{rel}'. {hint}"
    elif tool == "Grep":
        rel = relative(tin.get("path") or ".", cwd, root)
        if rel is not None and (is_denied(rel, cfg) or is_ancestor_of_denied(rel, cfg)):
            shown = rel or "."
            return (f"Odmowa przeszukiwania '{shown}' — obejmuje kod implementacji. "
                    f"Zawęź 'path' do katalogów testów, dokumentacji lub plików kontraktów. {hint}")
    elif tool == "Bash":
        command = tin.get("command", "")
        if GIT_HISTORY_RE.search(command):
            return f"Odmowa: przeglądanie historii/różnic git jest niedostępne w fazie pisania testów. {hint}"
        try:
            tokens = shlex.split(command, posix=True)
        except ValueError:
            tokens = command.split()
        for tok in tokens:
            if tok.startswith("-") or "/" not in tok and "." not in tok:
                continue
            rel = relative(tok, cwd, root)
            if rel is not None and rel and is_denied(rel, cfg):
                return f"Odmowa: polecenie odwołuje się do '{rel}'. {hint}"
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    root = find_root(Path(data.get("cwd") or os.getcwd()))
    if root is None:
        return 0
    try:
        cfg = json.loads((root / MARKER).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"bykai: nieczytelny plik {MARKER}: {exc}", file=sys.stderr)
        return 0
    reason = decide(data, root, cfg)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
