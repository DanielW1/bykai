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
    bykai_tool.py run-log <run-report.md> --stage S --target T --result R [--model M] [--tokens N] [--duration D]
                          [--notes N] [--time HH:MM]
    bykai_tool.py stats <run-report.md>                tokens and duration per stage and per target
    bykai_tool.py test-run record --result passed|failed --command CMD [--summary TEXT] [--notes FILE] [--note TEXT]
    bykai_tool.py test-run check [--doc-glob GLOB ...]
    bykai_tool.py context-pack TASK-NNN [--for red|full] [--docs DIR] [--out FILE]
    bykai_tool.py deliver TASK-NNN --summary TEXT [--run RUN-ID|FILE] [--status done|review] [--docs DIR]
    bykai_tool.py resolve-finding <implementation-notes.md> --text-match TEXT --by COMMIT [--note TEXT]
    bykai_tool.py full-run [--side NAME[,NAME]|all] [--notes FILE] [--base REF]
    bykai_tool.py lf-check [--staged] [--fix] [PATH ...]
    bykai_tool.py plan-drift TASK-NNN [--since REF] [--docs DIR]

Exit codes: 0 — success (`test-run check`: the last full run can be reused; `full-run`: passed;
`lf-check`: no CRLF left; `plan-drift`: no drift), 1 — operation not possible or a negative result
(`test-run check`: a new full run is needed; `full-run`: failed; `lf-check`: CRLF found; `plan-drift`:
drift found), 2 — usage error.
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
from validate_docs import (DEFAULT_SCHEMAS, extract_sections, normalize_heading,  # noqa: E402
                           split_frontmatter, validate_text)

ISOLATION = Path(".bykai") / "test-isolation.json"
LAST_RUN = Path(".bykai") / "last-full-run.json"
RUN_LOGS = Path(".bykai") / "runs"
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


STAGE_HEADER = ["#", "Time", "Stage", "Target", "Model (tier)", "Tokens", "Duration", "Result", "Notes"]


def parse_tokens(value: str) -> int:
    """'72205', '72,205', '72.2k', '1.1M' → int."""
    v = str(value).strip().lower().replace(",", "").replace("_", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([km]?)", v)
    if not m:
        raise ToolError(f"invalid token count: {value}")
    return int(round(float(m.group(1)) * {"": 1, "k": 1_000, "m": 1_000_000}[m.group(2)]))


def parse_duration(value: str) -> int:
    """Seconds from '35570' (ms), '35570ms', '35s', '2m 10s', '1h 2m', '2:10' or '1:02:10'."""
    v = str(value).strip().lower()
    if re.fullmatch(r"\d+", v):
        return round(int(v) / 1000)
    if re.fullmatch(r"\d+(?::\d{1,2}){1,2}", v):
        secs = 0
        for part in v.split(":"):
            secs = secs * 60 + int(part)
        return secs
    parts = re.findall(r"(\d+(?:\.\d+)?)\s*(ms|h|m|s)", v)
    if not parts or re.sub(r"[\d.\s]|ms|h|m|s", "", v):
        raise ToolError(f"invalid duration: {value}")
    factor = {"ms": 0.001, "s": 1, "m": 60, "h": 3600}
    return round(sum(float(n) * factor[u] for n, u in parts))


def fmt_duration(seconds: int) -> str:
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return (f"{h}h " if h else "") + (f"{m}m " if h or m else "") + f"{s}s"


def cmd_stats(args) -> int:
    lines, _ = read_doc(Path(args.report))
    start = h2_index(lines, "Stage log")
    end = section_end(lines, start)
    rows = [ln for ln in lines[start + 1:end] if ln.lstrip().startswith("|")]
    if len(rows) < 2:
        print("no stages logged")
        return 0
    header = [h.lower() for h in split_row(rows[0])]
    if "tokens" not in header and "duration" not in header:
        raise ToolError("the Stage log has no Tokens/Duration columns — log with run-log --tokens/--duration")
    by_stage: dict[str, list[int]] = {}
    by_target: dict[str, list[int]] = {}
    total = [0, 0, 0]
    for ln in rows[2:]:
        r = dict(zip(header, split_row(ln)))
        try:
            tok = parse_tokens(r["tokens"]) if r.get("tokens") else 0
        except ToolError:
            tok = 0
        try:
            dur = parse_duration(r["duration"]) if r.get("duration") else 0
        except ToolError:
            dur = 0
        for key, bucket in ((r.get("stage", "?"), by_stage), (r.get("target", "?"), by_target)):
            acc = bucket.setdefault(key, [0, 0, 0])
            acc[0] += 1; acc[1] += tok; acc[2] += dur
        total[0] += 1; total[1] += tok; total[2] += dur
    for title, bucket in (("Stage", by_stage), ("Target", by_target)):
        print(f"| {title} | Calls | Tokens | Duration |")
        print("|---|---|---|---|")
        for key, (n, tok, dur) in sorted(bucket.items(), key=lambda kv: -kv[1][1]):
            print(f"| {key} | {n} | {tok} | {fmt_duration(dur)} |")
        print()
    print(f"Total: {total[0]} stage(s), {total[1]} tokens, {fmt_duration(total[2])}")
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
              "model": args.model or "", "result": args.result, "notes": args.notes or "",
              "tokens": str(parse_tokens(args.tokens)) if args.tokens else "",
              "duration": fmt_duration(parse_duration(args.duration)) if args.duration else ""}
    lines = append_table_row(lines, "Stage log", values, STAGE_HEADER)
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


def record_full_run(root: Path, result: str, command: str, summary: str = "", notes: str | None = None,
                    note: str = "", doc_globs: list[str] | None = None) -> tuple[str, bool]:
    sha = git(root, "rev-parse", "HEAD").strip()
    dirty = [p for p in changed_paths(root, None) if not is_doc(p, doc_globs or DEFAULT_DOC_GLOBS)]
    record = {"sha": sha, "result": result, "command": command, "summary": summary,
              "code_dirty": bool(dirty), "at": dt.datetime.now().isoformat(timespec="seconds")}
    write_doc(root / LAST_RUN, json.dumps(record, indent=2).split("\n") + [""])
    if notes:
        path = Path(notes)
        lines, eol = read_doc(path)
        if dirty:
            note = (note + "; " if note else "") + "uncommitted code changes — not reusable"
        lines = append_table_row(lines, "Test runs", {
            "date": record["at"].replace("T", " ")[:16], "commit": sha[:12], "scope": "full",
            "command": command, "result": result + (f" ({summary})" if summary else ""),
            "notes": note}, ["Date", "Commit", "Scope", "Command", "Result", "Notes"])
        write_doc(path, lines, eol)
    return sha, bool(dirty)


def cmd_test_run_record(args) -> int:
    sha, dirty = record_full_run(Path(args.root), args.result, args.command, args.summary or "",
                                 args.notes, args.note or "", args.doc_glob)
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


# --------------------------------------------------------------------------- section helpers

PLACEHOLDER = re.compile(r"^\s*<[^>]*>\s*$")
NONE_LINE = re.compile(r"^\s*(?:-\s*)?none\.?\s*$", re.I)


def section_body(lines: list[str], name: str) -> tuple[int, int]:
    """(first body line, end) of an H2 section."""
    start = h2_index(lines, name)
    return start + 1, section_end(lines, start)


def set_section(lines: list[str], name: str, body: list[str]) -> list[str]:
    first, end = section_body(lines, name)
    return lines[:first] + [""] + body + [""] + lines[end:]


def content_lines(lines: list[str], name: str) -> list[str]:
    """Meaningful lines of a section: no blanks, template placeholders or a lone 'None'."""
    first, end = section_body(lines, name)
    return [ln for ln in lines[first:end] if ln.strip() and not PLACEHOLDER.match(ln) and not NONE_LINE.match(ln)]


def set_frontmatter(lines: list[str], key: str, value: str) -> None:
    _, end = frontmatter_bounds(lines)
    for i in range(1, end):
        m = re.match(rf"^({re.escape(key)}\s*:\s*)([^#]*?)(\s*#.*)?$", lines[i])
        if m:
            lines[i] = f"{m.group(1)}{value}" + (f"   {m.group(3).strip()}" if m.group(3) else "")
            return
    lines.insert(end, f"{key}: {value}")


def frontmatter_of(path: Path) -> dict:
    return split_frontmatter(path.read_text(encoding="utf-8"))[0] or {}


def tidy_sections(lines: list[str]) -> list[str]:
    """Removes template placeholders; an emptied section gets 'None'. Tables keep their header."""
    heads = [j for j, ln in enumerate(lines) if re.match(r"^##\s", ln)]
    if not heads:
        return lines
    out = lines[:heads[0]]
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else len(lines)
        body = [ln for ln in lines[h + 1:end] if not PLACEHOLDER.match(ln)]
        rows = [ln for ln in body if ln.lstrip().startswith("|")]
        meaningful = [ln for ln in body if ln.strip() and not ln.lstrip().startswith("|")]
        has_rows = len(rows) > 2
        if not meaningful and not has_rows:
            body = ["", "None", ""]
        elif rows and not has_rows:  # empty table next to real text: drop the empty table
            body = [ln for ln in body if not ln.lstrip().startswith("|")]
        if has_rows:
            body = [ln for ln in body if not NONE_LINE.match(ln)]
        while len(body) > 1 and not body[-1].strip() and not body[-2].strip():
            body.pop()
        out += [lines[h]] + body
    return out


def validate_or_raise(path: Path, text: str, schemas: dict) -> None:
    res = validate_text(text, path, schemas, require_type=False)
    if res is not None and res.errors:
        raise ToolError(f"{path}: invalid after the edit — " + "; ".join(res.errors))


def upsert_row(lines: list[str], section_name: str, key: str, values: dict[str, str],
               default_header: list[str]) -> list[str]:
    """Updates the cells of the row whose first cell is `key`, or appends a new row."""
    start = h2_index(lines, section_name)
    end = section_end(lines, start)
    for i in range(start + 1, end):
        if lines[i].lstrip().startswith("|"):
            header = split_row(lines[i])
            for j in range(i + 2, end):
                if not lines[j].lstrip().startswith("|"):
                    break
                row = split_row(lines[j])
                if row and row[0].strip("`[]") == key or (row and row[0].startswith(f"[{key}]")):
                    cells = row + [""] * (len(header) - len(row))
                    for c, h in enumerate(header):
                        if h.lower() in values and values[h.lower()] != "":
                            cells[c] = cell(values[h.lower()])
                    lines[j] = "| " + " | ".join(cells[:len(header)]) + " |"
                    return lines
            break
    return append_table_row(lines, section_name, values, default_header)


# --------------------------------------------------------------------------- deliver

def resolve_run_report(root: Path, docs: Path, run: str) -> Path:
    p = Path(run)
    if p.suffix == ".md":
        return p if p.is_absolute() else root / p
    return find_one(f"runs/{run}*.md", docs)


def review_cell(task_dir: Path, kind: str) -> str:
    path = task_dir / f"review-{kind}.md"
    if not path.exists():
        return "n/a"
    fm = frontmatter_of(path)
    return f"{fm.get('verdict', '?')} (r{fm.get('round', '?')})"


def cmd_deliver(args) -> int:
    root = Path(args.root)
    docs = root / args.docs
    task_md = find_one(f"tasks/{args.task}-*/task.md", docs)
    task_dir = task_md.parent
    dod = task_dir / "dod-report.md"
    if not dod.exists() or frontmatter_of(dod).get("result") != "passed":
        raise ToolError(f"{dod.relative_to(root)}: missing or result is not 'passed' — the task cannot be delivered")
    crlf = [p for p in candidate_paths(root, staged=False) if has_crlf(root / p)]
    if crlf:
        raise ToolError("CRLF line endings in changed files: " + ", ".join(crlf) + " — run `lf-check --fix` first")
    schemas = json.loads(DEFAULT_SCHEMAS.read_text(encoding="utf-8"))
    task_fm = frontmatter_of(task_md)
    edits: dict[Path, tuple[list[str], str]] = {}

    lines, eol = read_doc(task_md)
    set_frontmatter(lines, "status", args.status)
    edits[task_md] = (lines, eol)

    notes = task_dir / "implementation-notes.md"
    if not notes.exists():
        raise ToolError(f"{notes.relative_to(root)} does not exist")
    lines, eol = read_doc(notes)
    set_frontmatter(lines, "status", "final")
    if not content_lines(lines, "Summary"):
        lines = set_section(lines, "Summary", [args.summary])
    unresolved = content_lines(lines, "Unresolved findings")
    open_left = [ln for ln in unresolved if not re.search(r"\baccepted\b|\bresolved\b", ln, re.I)]
    lines = tidy_sections(lines)
    edits[notes] = (lines, eol)

    index = docs / "tasks" / "README.md"
    if index.exists():
        lines, eol = read_doc(index)
        found = False
        for i, ln in enumerate(lines):
            if ln.lstrip().startswith("|"):
                row = split_row(ln)
                if row and re.search(rf"\b{re.escape(args.task)}\b", row[0]):
                    header_i = i
                    while header_i > 0 and lines[header_i - 1].lstrip().startswith("|"):
                        header_i -= 1
                    header = [h.lower() for h in split_row(lines[header_i])]
                    if "status" in header:
                        cells = row + [""] * (len(header) - len(row))
                        cells[header.index("status")] = args.status
                        lines[i] = "| " + " | ".join(cells[:len(header)]) + " |"
                        found = True
        if not found:
            print(f"warning: {index.relative_to(root)} has no row with a Status column for {args.task}")
        else:
            edits[index] = (lines, eol)

    if args.run:
        report = resolve_run_report(root, docs, args.run)
        lines, eol = read_doc(report)
        lines = upsert_row(lines, "Tasks", args.task, {
            "task": args.task, "title": str(task_fm.get("title", "")), "status": args.status,
            "review (code / security)": f"{review_cell(task_dir, 'code')} / {review_cell(task_dir, 'security')}",
            "dod": "passed", "notes": args.summary},
            ["Task", "Title", "Status", "Review (code / security)", "DoD", "Notes"])
        start = h2_index(lines, "Stage log")
        end = section_end(lines, start)
        nums = [int(r[0]) for r in (split_row(ln) for ln in lines[start:end] if ln.lstrip().startswith("|"))
                if r and r[0].isdigit()]
        lines = append_table_row(lines, "Stage log", {
            "#": str(max(nums, default=0) + 1), "time": dt.datetime.now().strftime("%H:%M"),
            "stage": "delivery", "target": args.task, "result": args.status, "notes": args.summary},
            STAGE_HEADER)
        edits[report] = (lines, eol)

    for path, (lines, _) in edits.items():
        validate_or_raise(path, "\n".join(lines), schemas)
    for path, (lines, eol) in edits.items():
        write_doc(path, lines, eol)

    to_commit = sorted({str(p.relative_to(root)).replace("\\", "/") for p in edits}
                       | {p for p in changed_paths(root, None)
                          if p.startswith(str(task_dir.relative_to(root)).replace("\\", "/") + "/")})
    print(f"{args.task} delivered: task {args.status}, implementation notes final"
          + (f", run report {Path(args.run).name if args.run.endswith('.md') else args.run}" if args.run else ""))
    if open_left:
        print("warning: 'Unresolved findings' lists entries not marked accepted/resolved — report them to the human:")
        for ln in open_left:
            print(f"  {ln.strip()}")
    print("files to commit:")
    for p in to_commit:
        print(f"  {p}")
    return 0


# --------------------------------------------------------------------------- resolve-finding

def section_entries(lines: list[str], name: str) -> list[tuple[int, int]]:
    """Entries of a section as (start, end) line ranges: table rows or list items with continuations."""
    first, end = section_body(lines, name)
    entries, i = [], first
    while i < end:
        ln = lines[i]
        if ln.lstrip().startswith("|"):
            if i + 1 < end and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                i += 2
                continue
            if not re.match(r"^\s*\|[\s:|-]+\|\s*$", ln):
                entries.append((i, i + 1))
            i += 1
        elif re.match(r"^\s*(?:[-*+]|\d+\.)\s+\S", ln) and not NONE_LINE.match(ln):
            j = i + 1
            while j < end and lines[j].strip() and not re.match(r"^\s*(?:[-*+]|\d+\.)\s+\S", lines[j]) \
                    and lines[j].startswith((" ", "\t")):
                j += 1
            entries.append((i, j))
            i = j
        elif ln.strip() and not PLACEHOLDER.match(ln) and not NONE_LINE.match(ln):
            entries.append((i, i + 1))
            i += 1
        else:
            i += 1
    return entries


def entry_text(lines: list[str], rng: tuple[int, int]) -> str:
    block = lines[rng[0]:rng[1]]
    if block[0].lstrip().startswith("|"):
        return " — ".join(c for c in split_row(block[0]) if c)
    text = " ".join(ln.strip() for ln in block)
    return re.sub(r"^(?:[-*+]|\d+\.)\s+", "", text)


def cmd_resolve_finding(args) -> int:
    root = Path(args.root)
    path = Path(args.notes)
    lines, eol = read_doc(path)
    needle = args.text_match.lower()
    matches = [r for r in section_entries(lines, "Unresolved findings")
               if needle in "\n".join(lines[r[0]:r[1]]).lower()]
    if not matches:
        raise ToolError(f"no entry in 'Unresolved findings' matches '{args.text_match}'")
    if len(matches) > 1:
        shown = "; ".join(entry_text(lines, r)[:80] for r in matches)
        raise ToolError(f"'{args.text_match}' matches {len(matches)} entries — be more specific: {shown}")
    try:
        sha = git(root, "rev-parse", "--short=12", "--verify", f"{args.by}^{{commit}}").strip()
    except ToolError:
        raise ToolError(f"'{args.by}' is not a commit in {root}")
    rng = matches[0]
    text = entry_text(lines, rng)
    del lines[rng[0]:rng[1]]
    if not section_entries(lines, "Unresolved findings"):
        lines = set_section(lines, "Unresolved findings", ["None"])
    decision = f"- Resolved finding: {text} — fixed in `{sha}`" + (f" ({args.note})" if args.note else "") + "."
    keep = content_lines(lines, "Decisions")
    lines = set_section(lines, "Decisions", keep + [decision])
    write_doc(path, lines, eol)
    print(f"{path}: moved to Decisions (fixed in {sha}): {text[:100]}")
    return 0


# --------------------------------------------------------------------------- configuration and full-run

def read_config(root: Path) -> dict[str, str]:
    """The `## bykai configuration` section of AGENTS.md as key → value (`key: value` list, `-` optional)."""
    path = root / "AGENTS.md"
    if not path.exists():
        return {}
    body = split_frontmatter(path.read_text(encoding="utf-8"))[1]
    text = extract_sections(body).get(normalize_heading("bykai configuration"), "")
    cfg = {}
    for line in text.splitlines():
        m = re.match(r"^\s*(?:[-*]\s+)?`?([A-Za-z_][\w.]*)`?\s*:\s*(.+?)\s*$", line)
        if m and not m.group(2).startswith("<"):
            value = re.sub(r"\s+#.*$", "", m.group(2)).strip().strip("`")
            cfg[m.group(1)] = value
    return cfg


def full_run_sides(cfg: dict[str, str]) -> dict[str, list[str]]:
    sides = {k[len("test_commands.full_"):]: v for k, v in cfg.items() if k.startswith("test_commands.full_")}
    if not sides:
        chain = [cfg[k] for k in ("test_command", "lint_command", "typecheck_command") if cfg.get(k)]
        if chain:
            sides = {"app": " && ".join(chain)}
    return {name: [c.strip() for c in re.split(r"\s+&&\s+", value) if c.strip()] for name, value in sides.items()}


FAIL_FILE = [re.compile(r"^\s*(?:FAIL|✗|×)\s+(\S+\.\w+)", re.M),
             re.compile(r"^FAILED\s+(\S+?\.\w+)::", re.M),
             re.compile(r"^\s*not ok \d+ - (\S+\.\w+)", re.M)]
TIMEOUT = re.compile(r"timed?[ -]?out|timeout", re.I)


def failing_files(output: str) -> list[str]:
    found = []
    for rx in FAIL_FILE:
        for f in rx.findall(output):
            f = f.split("::")[0].split(">")[0].strip()
            if f not in found:
                found.append(f)
    return found


def default_base(root: Path) -> str | None:
    for ref in ("origin/main", "main", "origin/master", "master"):
        try:
            return git(root, "merge-base", "HEAD", ref).strip()
        except ToolError:
            continue
    return None


def run_step(root: Path, command: str, log: Path) -> tuple[int, str]:
    proc = subprocess.run(command, cwd=root, shell=True, capture_output=True, text=True, errors="replace")
    output = proc.stdout + proc.stderr
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(f"$ {command}\n{output}", encoding="utf-8")
    return proc.returncode, output


def cmd_full_run(args) -> int:
    root = Path(args.root)
    cfg = read_config(root)
    sides = full_run_sides(cfg)
    if not sides:
        raise ToolError("no full-run commands: set test_commands.full_<side> (or test_command) in "
                        "the '## bykai configuration' section of AGENTS.md")
    wanted = list(sides) if args.side in ("all", "both") else [s.strip() for s in args.side.split(",")]
    unknown = [s for s in wanted if s not in sides]
    if unknown:
        raise ToolError(f"unknown side(s) {', '.join(unknown)}; configured: {', '.join(sides)}")
    base = args.base or default_base(root)
    changed = set(git(root, "diff", "--name-only", base, "HEAD").split()) if base else set()
    rerun_cmd = cfg.get("test_commands.rerun")
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    results, notes, all_ok = [], [], True
    for side in wanted:
        for n, command in enumerate(sides[side], 1):
            log = root / RUN_LOGS / f"full-{stamp}-{side}-{n}.log"
            code, output = run_step(root, command, log)
            status = "passed" if code == 0 else "failed"
            if code != 0:
                files = failing_files(output)
                timeout_only = bool(files) and bool(TIMEOUT.search(output)) and not (set(files) & changed)
                if timeout_only and rerun_cmd:
                    rlog = root / RUN_LOGS / f"full-{stamp}-{side}-{n}-rerun.log"
                    rcode, _ = run_step(root, rerun_cmd.replace("{files}", " ".join(files)), rlog)
                    notes.append(f"timeout rerun ({side}): {', '.join(files)} — "
                                 f"{'passed' if rcode == 0 else 'failed again'} with `{rerun_cmd}`")
                    status = "passed after timeout rerun" if rcode == 0 else "failed (timeout rerun failed)"
                elif timeout_only:
                    notes.append(f"timeouts only in unchanged files ({side}): {', '.join(files)} — "
                                 "set test_commands.rerun to rerun them sequentially")
                elif files:
                    notes.append(f"failing ({side}): {', '.join(files[:10])}")
            ok = status.startswith("passed")
            all_ok &= ok
            results.append(f"{side}#{n} {status}")
            print(f"[{status}] {side}: {command}  (log: {log.relative_to(root)})")
    result = "passed" if all_ok else "failed"
    command = " ; ".join(c for s in wanted for c in sides[s])
    sha, dirty = record_full_run(root, result, command, ", ".join(results), args.notes, "; ".join(notes))
    for note in notes:
        print(f"note: {note}")
    print(f"full run {result} at {sha[:12]}" + (" (uncommitted code changes — not reusable)" if dirty else "")
          + (" — recorded in " + args.notes if args.notes else ""))
    return 0 if all_ok else 1


# --------------------------------------------------------------------------- lf-check

def candidate_paths(root: Path, staged: bool) -> list[str]:
    if staged:
        out = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR")
        return [p for p in out.splitlines() if p]
    return [p for p in changed_paths(root, None) if (root / p).is_file()]


def crlf_expected(root: Path, path: str) -> bool:
    try:
        out = git(root, "check-attr", "eol", "text", "--", path)
    except ToolError:
        return False
    return "eol: crlf" in out or "text: unset" in out


def has_crlf(path: Path) -> bool:
    try:
        data = path.read_bytes()
    except OSError:
        return False
    return b"\0" not in data[:8192] and b"\r\n" in data


def cmd_lf_check(args) -> int:
    root = Path(args.root)
    paths = args.paths or candidate_paths(root, args.staged)
    bad = [p for p in paths if has_crlf(root / p) and not crlf_expected(root, p)]
    if not bad:
        print(f"lf-check: {len(paths)} file(s), no CRLF")
        return 0
    if not args.fix:
        print("lf-check: CRLF line endings in: " + ", ".join(bad) + " (run with --fix)")
        return 1
    for p in bad:
        f = root / p
        f.write_bytes(f.read_bytes().replace(b"\r\n", b"\n"))
    if args.staged:
        git(root, "add", "--", *bad)
    print("lf-check: converted to LF: " + ", ".join(bad) + (" (re-staged)" if args.staged else ""))
    return 0


# --------------------------------------------------------------------------- plan-drift

SYMBOL_RE = re.compile(r"\b(?:interface|type|class|enum|function|def|struct|trait|record)\s+([A-Za-z_]\w*)"
                       r"|^\s*(?:export\s+)?(?:async\s+)?([A-Za-z_]\w*)\s*\(", re.M)
PATH_RE = re.compile(r"`([\w./-]+/[\w.-]+\.\w+|[\w-]+\.(?:ts|tsx|js|py|go|rs|java|kt|cs|rb|php|sql|yaml|yml|json))`")


def cmd_plan_drift(args) -> int:
    root = Path(args.root)
    docs = root / args.docs
    plan = find_one(f"tasks/{args.task}-*/plan.md", docs)
    rel_plan = str(plan.relative_to(root)).replace("\\", "/")
    fm, body = split_frontmatter(plan.read_text(encoding="utf-8"))
    since = args.since or (fm or {}).get("base_commit")
    if not since:
        added = git(root, "log", "--diff-filter=A", "--format=%H", "--", rel_plan).split()
        since = added[-1] if added else None
    if not since:
        raise ToolError("no baseline: the plan is not committed and has no 'base_commit' — pass --since")
    since_sha = git(root, "rev-parse", "--verify", f"{since}^{{commit}}").strip()
    changed = [p for p in git(root, "diff", "--name-only", since_sha, "HEAD").splitlines() if p]
    sections = extract_sections(body)
    findings = []

    for line in sections.get(normalize_heading("Files to change"), "").splitlines():
        cells = split_row(line) if line.lstrip().startswith("|") else []
        if len(cells) < 2 or re.match(r"^:?-{3,}", cells[0]) or cells[0].lower() == "file":
            continue
        path, change = cells[0].strip("`"), cells[1].lower()
        exists = (root / path).exists()
        if path in changed:
            findings.append(f"{path}: changed since {since_sha[:12]} — re-check the planned change ({cells[1]})")
        elif change.startswith("new") and exists:
            findings.append(f"{path}: planned as new but already exists")
        elif not change.startswith("new") and not exists:
            findings.append(f"{path}: planned as a change but does not exist")

    contracts = sections.get(normalize_heading("Contracts"), "")
    diff = git(root, "diff", "-U0", since_sha, "HEAD") if changed else ""
    diff_lines = [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    symbols = sorted({a or b for a, b in SYMBOL_RE.findall(contracts)} - {"if", "for", "while", "return"})
    for sym in symbols:
        if any(re.search(rf"\b{re.escape(sym)}\b", ln) for ln in diff_lines):
            findings.append(f"contract symbol `{sym}` appears in changes since {since_sha[:12]}")
    for path in sorted(set(PATH_RE.findall(contracts))):
        if path in changed:
            findings.append(f"{path} (Contracts / Test setup): changed since {since_sha[:12]}")
        elif "/" in path and not (root / path).exists() and not re.search(
                rf"{re.escape(path)}[^\n]*\b(new|added in the skeleton)", contracts, re.I):
            findings.append(f"{path} (Contracts / Test setup): does not exist")

    if not findings:
        print(f"plan-drift {args.task}: none since {since_sha[:12]} ({len(changed)} file(s) changed in between)")
        return 0
    print(f"plan-drift {args.task}: {len(findings)} item(s) since {since_sha[:12]} — refresh the plan before approval:")
    for f in findings:
        print(f"  - {f}")
    return 1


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
    for opt in ("--model", "--notes", "--time", "--tokens", "--duration"):
        s.add_argument(opt)
    s.set_defaults(fn=cmd_run_log)
    s = sub.add_parser("stats", help="tokens and duration per stage and per target from a run report")
    s.add_argument("report"); s.set_defaults(fn=cmd_stats)

    tr = sub.add_parser("test-run").add_subparsers(dest="action", required=True)
    s = tr.add_parser("record"); s.add_argument("--result", choices=["passed", "failed"], required=True)
    s.add_argument("--command", required=True); s.add_argument("--summary"); s.add_argument("--notes")
    s.add_argument("--note"); s.add_argument("--doc-glob", action="append")
    s.set_defaults(fn=cmd_test_run_record)
    s = tr.add_parser("check"); s.add_argument("--doc-glob", action="append"); s.set_defaults(fn=cmd_test_run_check)

    s = sub.add_parser("context-pack"); s.add_argument("task")
    s.add_argument("--for", dest="purpose", choices=["red", "full"], default="full")
    s.add_argument("--docs", default="docs"); s.add_argument("--out"); s.set_defaults(fn=cmd_context_pack)

    s = sub.add_parser("deliver", help="close a task after a passed DoD")
    s.add_argument("task"); s.add_argument("--summary", required=True); s.add_argument("--run")
    s.add_argument("--status", choices=["done", "review"], default="done"); s.add_argument("--docs", default="docs")
    s.set_defaults(fn=cmd_deliver)
    s = sub.add_parser("resolve-finding", help="move an unresolved finding to Decisions with its fix commit")
    s.add_argument("notes"); s.add_argument("--text-match", required=True); s.add_argument("--by", required=True)
    s.add_argument("--note"); s.set_defaults(fn=cmd_resolve_finding)
    s = sub.add_parser("full-run", help="run the configured full-run commands and record the result")
    s.add_argument("--side", default="all"); s.add_argument("--notes"); s.add_argument("--base")
    s.set_defaults(fn=cmd_full_run)
    s = sub.add_parser("lf-check", help="find (and fix) CRLF line endings in changed files")
    s.add_argument("paths", nargs="*"); s.add_argument("--staged", action="store_true")
    s.add_argument("--fix", action="store_true"); s.set_defaults(fn=cmd_lf_check)
    s = sub.add_parser("plan-drift", help="compare a prepared plan with the changes since it was written")
    s.add_argument("task"); s.add_argument("--since"); s.add_argument("--docs", default="docs")
    s.set_defaults(fn=cmd_plan_drift)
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
