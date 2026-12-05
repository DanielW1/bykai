#!/usr/bin/env python3
"""bykai PreToolUse hook: isolates the test-writing agent from the implementation.

Active only while `.bykai/test-isolation.json` exists in the project directory
(the orchestrator creates it for the RED phase) and only for the agents listed in
`agents` (default: contract-test-writer and e2e-test-writer).

Lock file format:
    {
      "task": "TASK-012",
      "deny":  ["src/**"],
      "allow": ["src/**/contracts/**", "src/**/*.types.ts"],
      "agents": ["contract-test-writer", "e2e-test-writer"]   # optional
    }

A path is blocked when it matches `deny` and does not match `allow`.
Exit code 2 + message on stderr = the tool call is refused.
This is a best-effort guard: it complements the work order (tests before code)
and the agent's instructions; it does not replace them.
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
    """A directory that contains a denied area (e.g. grep over the whole repo)."""
    for pattern in cfg.get("deny", []):
        prefix = static_prefix(pattern)
        if not prefix:
            continue
        if rel == "" or prefix == rel or prefix.startswith(rel + "/"):
            return True
    return False


def decide(data: dict, root: Path, cfg: dict) -> str | None:
    """Return the refusal reason, or None when allowed."""
    agent = (data.get("agent_type") or "").split(":")[-1]
    if agent not in cfg.get("agents", DEFAULT_AGENTS):
        return None

    tool = data.get("tool_name", "")
    tin = data.get("tool_input", {}) or {}
    cwd = Path(data.get("cwd") or os.getcwd())
    task = cfg.get("task", "current task")
    hint = (f"Test isolation ({task}): the test agent knows only the contracts and the specification. "
            "Read the SPEC, the plan sections Contracts/Test strategy, contract files and existing tests. "
            "If a contract is insufficient, report the gap instead of reading the implementation.")

    if tool in ("Read", "NotebookRead"):
        rel = relative(tin.get("file_path") or tin.get("notebook_path") or "", cwd, root)
        if rel is not None and is_denied(rel, cfg):
            return f"Refused to read '{rel}'. {hint}"
    elif tool == "Grep":
        rel = relative(tin.get("path") or ".", cwd, root)
        if rel is not None and (is_denied(rel, cfg) or is_ancestor_of_denied(rel, cfg)):
            shown = rel or "."
            return (f"Refused to search '{shown}' — it contains implementation code. "
                    f"Narrow 'path' to test, documentation or contract directories. {hint}")
    elif tool == "Bash":
        command = tin.get("command", "")
        if GIT_HISTORY_RE.search(command):
            return f"Refused: browsing git history/diffs is not available while writing tests. {hint}"
        try:
            tokens = shlex.split(command, posix=True)
        except ValueError:
            tokens = command.split()
        for tok in tokens:
            if tok.startswith("-") or "/" not in tok and "." not in tok:
                continue
            rel = relative(tok, cwd, root)
            if rel is not None and rel and is_denied(rel, cfg):
                return f"Refused: the command refers to '{rel}'. {hint}"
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
        print(f"bykai: unreadable {MARKER}: {exc}", file=sys.stderr)
        return 0
    reason = decide(data, root, cfg)
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
