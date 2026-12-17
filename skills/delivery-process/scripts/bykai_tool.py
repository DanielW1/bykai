#!/usr/bin/env python3
"""Helper commands for the bykai orchestrator — replaces hand-made awk/sed/python edits.

Every edit keeps the file's existing line endings (a file is never switched to CRLF)
and new files are written with LF.

Usage (run from the project root):
    bykai_tool.py isolation-on  <plan.md>              plan "Test isolation" JSON → .bykai/test-isolation.json
    bykai_tool.py isolation-off                        remove .bykai/test-isolation.json
    bykai_tool.py approve <doc.md> --by WHO            status: approved + approved_by: WHO
    bykai_tool.py add-low <implementation-notes.md> --id CR-03 --source code-review
                          --location "a.ts:fn" --issue TEXT [--followup TEXT]
    bykai_tool.py run-log <run-report.md> --stage S --target T --result R [--model M] [--notes N] [--time HH:MM]
    bykai_tool.py test-run record --result passed|failed --command CMD [--summary TEXT] [--notes FILE] [--note TEXT]
    bykai_tool.py test-run check [--doc-glob GLOB ...]
    bykai_tool.py context-pack TASK-NNN [--for red|full] [--docs DIR] [--out FILE]

Exit codes: 0 — success (for `test-run check`: the last full run can be reused),
1 — operation not possible (for `test-run check`: a new full run is needed), 2 — usage error.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_docs import extract_sections, normalize_heading, split_frontmatter  # noqa: E402

ISOLATION = Path(".bykai") / "test-isolation.json"
LAST_RUN = Path(".bykai") / "last-full-run.json"
DEFAULT_DOC_GLOBS = ["docs/**", "*.md", "**/*.md", "*.rst", "**/*.rst", "LICENSE*", ".bykai/**"]


class ToolError(Exception):
    pass


# --------------------------------------------------------------------------- text helpers

def read_doc(path: Path) -> tuple[list[str], str]:
    """Lines without line endings + the file's line ending."""
    raw = path.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n").split("\n"), eol


def write_doc(path: Path, lines: list[str], eol: str = "\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(eol.join(lines).encode("utf-8"))


def frontmatter_bounds(lines: list[str]) -> tuple[int, int]:
    if not lines or lines[0].strip() != "---":
        raise ToolError("no frontmatter")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return 0, i
    raise ToolError("unterminated frontmatter")


def h2_index(lines: list[str], name: str) -> int:
    in_fence = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
        m = None if in_fence else re.match(r"^##\s+(.+?)\s*#*\s*$", line)
        if m and normalize_heading(m.group(1)) == normalize_heading(name):
            return i
    raise ToolError(f"section '## {name}' not found")


def section_end(lines: list[str], start: int) -> int:
    in_fence = False
    for i in range(start + 1, len(lines)):
        if re.match(r"^\s*(```|~~~)", lines[i]):
            in_fence = not in_fence
        if not in_fence and re.match(r"^##\s", lines[i]):
            return i
    return len(lines)


def cell(value: str) -> str:
    return " ".join(str(value).split()).replace("|", "\\|")


def split_row(line: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def append_table_row(lines: list[str], section_name: str, values: dict[str, str],
                     default_header: list[str]) -> list[str]:
    """Appends a row to the first table of a section, mapping values by (lower-case) column name."""
    start = h2_index(lines, section_name)
    end = section_end(lines, start)
    header_i = next((i for i in range(start + 1, end) if lines[i].lstrip().startswith("|")), None)
    if header_i is None:
        header = default_header
        insert_at = end
        while insert_at > start + 1 and not lines[insert_at - 1].strip():
            insert_at -= 1
        block = ["| " + " | ".join(header) + " |", "|" + "|".join("-" * (len(h) + 2) for h in header) + "|"]
        lines[insert_at:insert_at] = block
        header_i = insert_at
    header = split_row(lines[header_i])
    last = header_i + 1
    while last + 1 < len(lines) and lines[last + 1].lstrip().startswith("|"):
        last += 1
    row = "| " + " | ".join(cell(values.get(h.lower(), "")) for h in header) + " |"
    lines.insert(last + 1, row)
    # drop a lone "None" placeholder left in the section
    end = section_end(lines, start)
    return [ln for i, ln in enumerate(lines)
            if not (start < i < end and ln.strip().rstrip(".").lower() == "none")]


# --------------------------------------------------------------------------- commands

def cmd_isolation_on(args) -> int:
    plan = Path(args.plan)
    fm, body = split_frontmatter(plan.read_text(encoding="utf-8"))
    sec = extract_sections(body).get(normalize_heading("Test isolation"), "")
    m = re.search(r"```(?:json)?\s*\n(.*?)\n\s*```", sec, re.S)
    if not m:
        raise ToolError("no JSON block in the plan's 'Test isolation' section")
    cfg = json.loads(m.group(1))
    if not isinstance(cfg.get("deny"), list):
        raise ToolError("the isolation JSON needs a 'deny' list")
    cfg["task"] = (fm or {}).get("task", cfg.get("task", ""))
    root = Path(args.root)
    write_doc(root / ISOLATION, json.dumps(cfg, indent=2).split("\n") + [""])
    gitignore = root / ".gitignore"
    existing = gitignore.read_text(encoding="utf-8") if gitignore.exists() else ""
    if not re.search(r"^/?\.bykai/?\s*$", existing, re.M):
        lines, eol = read_doc(gitignore) if gitignore.exists() else ([""], "\n")
        if lines and lines[-1] == "":
            lines.insert(len(lines) - 1, ".bykai/")
        else:
            lines += [".bykai/", ""]
        write_doc(gitignore, lines, eol)
    print(f"test isolation on: {root / ISOLATION} (task {cfg['task']}, deny {len(cfg['deny'])} glob(s))")
    return 0


def cmd_isolation_off(args) -> int:
    path = Path(args.root) / ISOLATION
    if path.exists():
        path.unlink()
        print(f"test isolation off: removed {path}")
    else:
        print("test isolation was not active")
    return 0


def cmd_approve(args) -> int:
    path = Path(args.doc)
    lines, eol = read_doc(path)
    _, end = frontmatter_bounds(lines)
    status_i = next((i for i in range(1, end) if re.match(r"^status\s*:", lines[i])), None)
    if status_i is None:
        raise ToolError("frontmatter has no 'status' field")
    lines[status_i] = re.sub(r"^(status\s*:\s*)([^#\s]+)", r"\g<1>approved", lines[status_i])
    by_line = f"approved_by: {args.by}"
    by_i = next((i for i in range(1, end) if re.match(r"^approved_by\s*:", lines[i])), None)
    if by_i is None:
        lines.insert(status_i + 1, by_line)
    else:
        lines[by_i] = by_line
    write_doc(path, lines, eol)
    print(f"{path}: status approved, approved_by {args.by}")
    return 0


def cmd_add_low(args) -> int:
    path = Path(args.notes)
    lines, eol = read_doc(path)
    values = {"id": args.id, "source": args.source, "location": args.location,
              "issue": args.issue, "proposed follow-up": args.followup or ""}
    lines = append_table_row(lines, "Low-severity findings", values,
                             ["ID", "Source", "Location", "Issue", "Proposed follow-up"])
    write_doc(path, lines, eol)
    print(f"{path}: LOW finding {args.id} recorded")
    return 0


def cmd_run_log(args) -> int:
    path = Path(args.report)
    lines, eol = read_doc(path)
    start = h2_index(lines, "Stage log")
    end = section_end(lines, start)
    numbers = [int(r[0]) for r in (split_row(ln) for ln in lines[start:end] if ln.lstrip().startswith("|"))
               if r and r[0].isdigit()]
    values = {"#": str(max(numbers, default=0) + 1),
              "time": args.time or dt.datetime.now().strftime("%H:%M"),
              "stage": args.stage, "target": args.target, "model (tier)": args.model or "",
              "model": args.model or "", "result": args.result, "notes": args.notes or ""}
    lines = append_table_row(lines, "Stage log", values,
                             ["#", "Time", "Stage", "Target", "Model (tier)", "Result", "Notes"])
    write_doc(path, lines, eol)
    print(f"{path}: stage {values['#']} logged")
    return 0


def git(root: Path, *argv: str) -> str:
    proc = subprocess.run(["git", *argv], cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        raise ToolError(f"git {' '.join(argv)}: {proc.stderr.strip()}")
    return proc.stdout


def changed_paths(root: Path, since: str | None) -> list[str]:
    paths = set()
    if since:
        paths.update(p for p in git(root, "diff", "--name-only", since, "HEAD").splitlines() if p)
    for line in git(root, "status", "--porcelain", "--untracked-files=all").splitlines():
        entry = line[3:]
        paths.update(p.strip('"') for p in entry.split(" -> "))
    return sorted(paths)


def is_doc(path: str, globs: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in globs)


def cmd_test_run_record(args) -> int:
    root = Path(args.root)
    sha = git(root, "rev-parse", "HEAD").strip()
    dirty = [p for p in changed_paths(root, None) if not is_doc(p, args.doc_glob or DEFAULT_DOC_GLOBS)]
    record = {"sha": sha, "result": args.result, "command": args.command, "summary": args.summary or "",
              "code_dirty": bool(dirty), "at": dt.datetime.now().isoformat(timespec="seconds")}
    write_doc(root / LAST_RUN, json.dumps(record, indent=2).split("\n") + [""])
    if args.notes:
        path = Path(args.notes)
        lines, eol = read_doc(path)
        note = args.note or ""
        if dirty:
            note = (note + "; " if note else "") + "uncommitted code changes — not reusable"
        lines = append_table_row(lines, "Test runs", {
            "date": record["at"].replace("T", " ")[:16], "commit": sha[:12], "scope": "full",
            "command": args.command, "result": args.result + (f" ({args.summary})" if args.summary else ""),
            "notes": note}, ["Date", "Commit", "Scope", "Command", "Result", "Notes"])
        write_doc(path, lines, eol)
    print(f"full run recorded: {args.result} at {sha[:12]}" + (" (uncommitted code changes)" if dirty else ""))
    return 0


def cmd_test_run_check(args) -> int:
    root = Path(args.root)
    globs = args.doc_glob or DEFAULT_DOC_GLOBS
    path = root / LAST_RUN
    if not path.exists():
        print("reusable: no — no recorded full run")
        return 1
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("result") != "passed":
        print(f"reusable: no — last full run {rec.get('result')} at {rec.get('sha', '')[:12]}")
        return 1
    if rec.get("code_dirty"):
        print("reusable: no — the last full run had uncommitted code changes")
        return 1
    sha = rec.get("sha", "")
    if subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"], cwd=root,
                      capture_output=True).returncode != 0:
        print(f"reusable: no — {sha[:12]} is not an ancestor of HEAD")
        return 1
    code = [p for p in changed_paths(root, sha) if not is_doc(p, globs)]
    if code:
        shown = ", ".join(code[:5]) + (" …" if len(code) > 5 else "")
        print(f"reusable: no — code changed since {sha[:12]}: {shown}")
        return 1
    print(f"reusable: yes — passed at {sha[:12]} ({rec.get('summary') or rec.get('command')}); "
          f"only documentation changed since")
    return 0


# --------------------------------------------------------------------------- context pack

ID_RE = re.compile(r"\b(?:SPEC-\d{3}/)?((?:FR|AC|BR|NFR|US)-\d{3}(?:\.\d+)?)\b")


def find_one(pattern: str, root: Path) -> Path:
    found = sorted(root.glob(pattern))
    if not found:
        raise ToolError(f"not found: {root / pattern}")
    return found[0]


def h3_blocks(text: str) -> list[tuple[str, str]]:
    blocks, title, buf = [], None, []
    for line in text.splitlines():
        m = re.match(r"^###\s+(.+?)\s*$", line)
        if m:
            if title is not None:
                blocks.append((title, "\n".join(buf).strip()))
            title, buf = m.group(1), []
        elif title is not None:
            buf.append(line)
    if title is not None:
        blocks.append((title, "\n".join(buf).strip()))
    return blocks


def rows_mentioning(text: str, ids: set[str], words: set[str] = frozenset()) -> list[str]:
    lines = [ln for ln in text.splitlines() if ln.lstrip().startswith("|")]
    if len(lines) < 2:
        return []
    out = lines[:2]
    for ln in lines[2:]:
        if ids & set(ID_RE.findall(ln)) or any(re.search(rf"\b{re.escape(w)}\b", ln, re.I) for w in words):
            out.append(ln)
    return out if len(out) > 2 else []


def cmd_context_pack(args) -> int:
    root = Path(args.root)
    docs = root / args.docs
    task_md = find_one(f"tasks/{args.task}-*/task.md", docs)
    task_fm, task_body = split_frontmatter(task_md.read_text(encoding="utf-8"))
    task_fm = task_fm or {}
    ids = set(ID_RE.findall(" ".join(task_fm.get("requirements", []))))
    ids |= set(ID_RE.findall(extract_sections(task_body).get("acceptance criteria", "")))
    fr_of_ac = {f"FR-{i.split('-')[1].split('.')[0]}" for i in ids if i.startswith("AC-")}
    ids |= fr_of_ac

    spec_path = find_one(f"specs/{task_fm.get('spec', 'SPEC-???')}-*.md", docs)
    spec_fm, spec_body = split_frontmatter(spec_path.read_text(encoding="utf-8"))
    spec = extract_sections(spec_body)
    out = [f"# Context pack {args.task} ({args.purpose})", "",
           f"Generated by bykai_tool.py context-pack from {task_md.relative_to(root)}, "
           f"{spec_path.relative_to(root)} (v{(spec_fm or {}).get('version', '?')})"]

    plan_path = task_md.parent / "plan.md"
    plan_sections = {}
    if plan_path.exists():
        plan_sections = extract_sections(split_frontmatter(plan_path.read_text(encoding="utf-8"))[1])
        out[-1] += f", {plan_path.relative_to(root)}"
    db_path = docs / "database" / "db-plan.md"
    db_sections = {}
    if db_path.exists():
        db_fm, db_body = split_frontmatter(db_path.read_text(encoding="utf-8"))
        db_sections = extract_sections(db_body)
        out[-1] += f", {db_path.relative_to(root)} (v{(db_fm or {}).get('version', '?')})"
    out[-1] += ". Regenerate it when a source changes; open the source only if the pack is not enough."
    out += ["", "## Task", "", f"{task_fm.get('id', args.task)}: {task_fm.get('title', '')} "
            f"(size {task_fm.get('size', '?')}, tdd {task_fm.get('tdd', '?')}, e2e {task_fm.get('e2e', '?')})"]
    scope = extract_sections(task_body).get("scope", "").strip()
    if scope:
        out += ["", scope]

    frs = [f"### {t}\n{b}\n" for t, b in h3_blocks(spec.get("functional requirements", ""))
           if set(ID_RE.findall(t)) & ids]
    out += ["", "## Functional requirements and acceptance criteria", ""] + (frs or ["(none matched)"])
    for name in ("Business rules", "Non-functional requirements", "Edge cases and error handling"):
        rows = rows_mentioning(spec.get(normalize_heading(name), ""), ids)
        if rows:
            out += ["", f"## {name}", ""] + rows
    glossary = spec.get("glossary", "").strip()
    if glossary:
        out += ["", "## Glossary", "", glossary]

    if db_sections:
        entities = [(t, b) for t, b in h3_blocks(db_sections.get("entities", ""))
                    if set(ID_RE.findall(b.split("\n", 1)[0] if b else "")) & ids
                    or set(ID_RE.findall(b)) & ids]
        names = {t.strip() for t, _ in entities}
        if entities:
            out += ["", "## Data model (db-plan)", ""] + [f"### {t}\n{b}\n" for t, b in entities]
            for name in ("Access patterns", "Integrity rules", "Indexes and performance"):
                rows = rows_mentioning(db_sections.get(normalize_heading(name), ""), ids, names)
                if rows:
                    out += ["", f"### {name}", ""] + rows

    wanted = ["Contracts", "Test strategy", "Test isolation"]
    if args.purpose == "full":
        wanted = ["Project standards"] + wanted + ["Definition of Done"]
    for name in wanted:
        text = plan_sections.get(normalize_heading(name), "").strip()
        if text:
            out += ["", f"## Plan — {name}", "", text]
    if args.purpose == "red":
        out += ["", "This pack contains no implementation approach, steps or files by design (test isolation)."]

    target = Path(args.out) if args.out else root / ".bykai" / "context" / f"{args.task}-{args.purpose}.md"
    write_doc(target, "\n".join(out).split("\n") + [""])
    print(f"context pack: {target} ({len(out)} lines)")
    return 0


# --------------------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="bykai orchestrator helpers")
    p.add_argument("--root", default=".", help="project root (default: current directory)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("isolation-on"); s.add_argument("plan"); s.set_defaults(fn=cmd_isolation_on)
    s = sub.add_parser("isolation-off"); s.set_defaults(fn=cmd_isolation_off)
    s = sub.add_parser("approve"); s.add_argument("doc"); s.add_argument("--by", required=True)
    s.set_defaults(fn=cmd_approve)
    s = sub.add_parser("add-low"); s.add_argument("notes")
    for opt in ("--id", "--source", "--location", "--issue"):
        s.add_argument(opt, required=True)
    s.add_argument("--followup"); s.set_defaults(fn=cmd_add_low)
    s = sub.add_parser("run-log"); s.add_argument("report")
    for opt in ("--stage", "--target", "--result"):
        s.add_argument(opt, required=True)
    for opt in ("--model", "--notes", "--time"):
        s.add_argument(opt)
    s.set_defaults(fn=cmd_run_log)

    tr = sub.add_parser("test-run").add_subparsers(dest="action", required=True)
    s = tr.add_parser("record"); s.add_argument("--result", choices=["passed", "failed"], required=True)
    s.add_argument("--command", required=True); s.add_argument("--summary"); s.add_argument("--notes")
    s.add_argument("--note"); s.add_argument("--doc-glob", action="append")
    s.set_defaults(fn=cmd_test_run_record)
    s = tr.add_parser("check"); s.add_argument("--doc-glob", action="append"); s.set_defaults(fn=cmd_test_run_check)

    s = sub.add_parser("context-pack"); s.add_argument("task")
    s.add_argument("--for", dest="purpose", choices=["red", "full"], default="full")
    s.add_argument("--docs", default="docs"); s.add_argument("--out"); s.set_defaults(fn=cmd_context_pack)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (ToolError, json.JSONDecodeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
