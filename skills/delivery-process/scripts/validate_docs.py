#!/usr/bin/env python3
"""Validator for bykai process artifacts.

Checks Markdown documents (PRD, SPEC, TASK, plan, review, ...) against the schemas
in ../references/schemas.json: frontmatter, required sections and content rules.

Usage:
    validate_docs.py <file-or-directory> [...] [--strict] [--schemas PATH]

Exit code: 0 — no errors, 1 — validation errors, 2 — usage error.
Standard library only.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_SCHEMAS = Path(__file__).resolve().parent.parent / "references" / "schemas.json"

H2_RE = re.compile(r"^##\s+(.+?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
NUMBERING_RE = re.compile(r"^\d+(\.\d+)*\.?\s+")
PLACEHOLDER_RE = re.compile(r"<[^<>]+>")
UNCHECKED_RE = re.compile(r"^\s*[-*]\s+\[ \]", re.MULTILINE)


@dataclass
class Result:
    path: Path
    doc_type: str | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    parsed: tuple | None = None


# --------------------------------------------------------------------------- parsing

def split_frontmatter(text: str) -> tuple[dict | None, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return parse_yaml_subset(lines[1:i]), "\n".join(lines[i + 1:])
    return None, text


def _strip_comment(value: str) -> str:
    in_quote: str | None = None
    for i, ch in enumerate(value):
        if ch in "\"'":
            in_quote = None if in_quote == ch else (in_quote or ch)
        elif ch == "#" and in_quote is None and (i == 0 or value[i - 1].isspace()):
            return value[:i].strip()
    return value.strip()


def _scalar(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_yaml_subset(lines: list[str]) -> dict:
    """Minimal YAML subset: `key: value`, flow lists `[a, b]` and block lists `- a`."""
    data: dict = {}
    current_list_key: str | None = None
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        stripped = raw.strip()
        if stripped.startswith("- ") and current_list_key is not None:
            data[current_list_key].append(_scalar(_strip_comment(stripped[2:])))
            continue
        if ":" not in raw:
            continue
        key, _, value = raw.partition(":")
        key = key.strip()
        value = _strip_comment(value)
        if value == "":
            data[key] = []
            current_list_key = key
            continue
        current_list_key = None
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            data[key] = [_scalar(v) for v in inner.split(",")] if inner else []
        else:
            data[key] = _scalar(value)
    return data


def normalize_heading(title: str) -> str:
    return NUMBERING_RE.sub("", title.strip()).strip().lower()


def extract_sections(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    buf: list[str] = []
    in_fence = False
    for line in body.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
        m = None if in_fence else H2_RE.match(line)
        if m:
            if current is not None:
                sections[current] = "\n".join(buf)
            current = normalize_heading(m.group(1))
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf)
    return sections


# --------------------------------------------------------------------------- checks

SEVERITIES = ("HIGH", "MEDIUM", "LOW")
FINDING_STATUSES = ("open", "fixed", "noted", "accepted")
FINDING_ROW_RE = re.compile(r"^\|\s*((?:CR|SR)-\d+)\s*\|(.*)\|\s*$", re.MULTILINE)


def section(sections: dict, name: str) -> str:
    return sections.get(normalize_heading(name), "")


def check_fr_has_ac(fm, sections, res: Result) -> None:
    body = section(sections, "Functional requirements")
    parts = re.split(r"^###\s+FR-(\d{3})\b.*$", body, flags=re.MULTILINE)
    # parts = [before, num1, body1, num2, body2, ...]
    for num, content in zip(parts[1::2], parts[2::2]):
        if not re.search(rf"AC-{num}\.\d+", content):
            res.errors.append(f"FR-{num}: no acceptance criteria AC-{num}.N")
        foreign = {a for a in re.findall(r"AC-(\d{3})\.\d+", content) if a != num}
        if foreign:
            res.warnings.append(
                f"FR-{num}: criteria with a different number ({', '.join(sorted(foreign))}) — an AC should carry its FR's number"
            )


def check_ac_has_gwt(fm, sections, res: Result) -> None:
    body = section(sections, "Functional requirements")
    blocks = re.split(r"(?=\*\*AC-\d{3}\.\d+\*\*|^\s*[-*]\s+AC-\d{3}\.\d+)", body, flags=re.MULTILINE)
    for block in blocks:
        m = re.match(r"\s*(?:[-*]\s+)?\**(AC-\d{3}\.\d+)", block)
        if not m:
            continue
        chunk = re.split(r"^###\s", block, flags=re.MULTILINE)[0].lower()
        # English keywords; Polish ones accepted for document prose in Polish
        has_given = re.search(r"\bgiven\b|zakładając|mając", chunk)
        has_when = re.search(r"\bwhen\b|\bgdy\b|\bkiedy\b", chunk)
        has_then = re.search(r"\bthen\b|\bwtedy\b|\bwówczas\b", chunk)
        if not (has_given and has_when and has_then):
            res.errors.append(f"{m.group(1)}: missing Given/When/Then structure")


def check_approved_without_open_questions(fm, sections, res: Result) -> None:
    if fm.get("status") == "approved" and UNCHECKED_RE.search(section(sections, "Open questions")):
        res.errors.append("Status 'approved' but 'Open questions' still has unresolved '- [ ]' items")


def check_size_l_warning(fm, sections, res: Result) -> None:
    if fm.get("size") == "L":
        res.warnings.append("Size L — keep it one business outcome; its plan must split it into increments (## Increments)")


def check_e2e_has_e2e_tests(fm, sections, res: Result) -> None:
    if fm.get("e2e") == "required":
        # "e2e" as its own table cell (level column), not an E2E-n scenario id
        if not re.search(r"\|\s*e2e\s*\|", section(sections, "Test strategy"), re.IGNORECASE):
            res.errors.append("e2e: required, but 'Test strategy' has no e2e-level tests")


def check_inline_analysis_present(fm, sections, res: Result) -> None:
    """analysis: inline — the plan carries the task analysis (combined analysis + plan for small, low-risk tasks)."""
    if fm.get("analysis") != "inline":
        return
    text = sections.get(normalize_heading("Analysis"))
    if text is None:
        res.errors.append("analysis: inline, but the plan has no '## Analysis' section")
    elif not re.search(r"\*\*Recommendation:\*\*\s*(go|go-with-conditions)\b", text):
        res.errors.append("analysis: inline — the '## Analysis' section must end with "
                          "'**Recommendation:** go' or 'go-with-conditions' (split/blocked → separate analysis)")


_TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|specs|e2e|fixtures)/|[._-](test|spec)\.[^/]+$", re.IGNORECASE)
_NON_CODE = re.compile(r"\.(md|rst|txt)$|^docs/", re.IGNORECASE)


def check_isolation_covers_changed_files(fm, sections, res: Result) -> None:
    """Every production file the task changes must be a conscious isolation decision: denied or allowed."""
    if fm.get("tdd") == "not-applicable":
        return
    m = re.search(r"\{.*\}", section(sections, "Test isolation"), re.DOTALL)
    try:
        cfg = json.loads(m.group(0)) if m else None
    except ValueError:
        cfg = None
    if not isinstance(cfg, dict):
        res.warnings.append("Test isolation: no valid JSON block {\"deny\": [...], \"allow\": [...]}")
        return
    globs = [g for key in ("deny", "allow") for g in cfg.get(key, []) if isinstance(g, str)]
    missing = []
    for line in section(sections, "Files to change").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or not cells or re.fullmatch(r":?-{3,}:?", cells[0] or "-"):
            continue
        path = cells[0].strip("`").strip()
        if not path or path.lower() == "file" or "<" in path or _TEST_PATH.search(path) or _NON_CODE.search(path):
            continue
        if not any(fnmatch.fnmatch(path, g) for g in globs):
            missing.append(path)
    if missing:
        res.warnings.append("Test isolation: files to change neither denied nor allowed (deny the implementation, "
                            "allow only pure contract files): " + ", ".join(missing))



def check_increments_format(fm, sections, res: Result) -> None:
    """## Increments (optional; mandatory for size L via the cross-check): ### INC-n blocks, each with its ACs."""
    text = sections.get(normalize_heading("Increments"))
    if text is None:
        return
    blocks = re.split(r"(?m)^###\s+(?=INC-\d+)", text)[1:]
    if not blocks:
        res.errors.append("'## Increments' must list increments as '### INC-n: <observable result>'")
        return
    for block in blocks:
        name = block.split("\n", 1)[0].strip()
        if not re.search(r"AC-\d{3}\.\d+|BR-\d{3}|NFR-\d{3}", block):
            res.errors.append(f"Increment '{name}' names no AC/BR/NFR")


def check_passed_has_no_unchecked(fm, sections, res: Result) -> None:
    if fm.get("result") != "passed":
        return
    for name in ("General DoD", "Task DoD"):
        if UNCHECKED_RE.search(section(sections, name)):
            res.errors.append(f"result: passed, but '{name}' has unmet '- [ ]' items")
    if "❌" in section(sections, "Command results"):
        res.errors.append("result: passed, but 'Command results' contains a failure ❌")
    if re.search(r"\b(HIGH|MEDIUM)\b[^\n]*\|\s*open\s*\|", section(sections, "Findings")):
        res.errors.append("result: passed, but 'Findings' has open HIGH/MEDIUM items")


def check_scope_not_empty(fm, sections, res: Result) -> None:
    if isinstance(fm.get("scope"), list) and not fm["scope"]:
        res.errors.append("Frontmatter: 'scope' must not be empty — give path globs (e.g. [\"apps/web/**\"])")


def _findings(sections) -> list[tuple[str, str, str]]:
    """Rows of the Findings table: (id, severity, status). Columns: ID | Severity | Location | Issue | Recommendation | Status."""
    rows = []
    for fid, rest in FINDING_ROW_RE.findall(section(sections, "Findings")):
        cells = [c.strip() for c in rest.split("|")]
        rows.append((fid, cells[0] if cells else "", cells[-1] if cells else ""))
    return rows


def check_review_findings_valid(fm, sections, res: Result) -> None:
    for fid, severity, status in _findings(sections):
        if severity not in SEVERITIES:
            res.errors.append(f"{fid}: severity '{severity}' — allowed: {', '.join(SEVERITIES)}")
        if status not in FINDING_STATUSES:
            res.errors.append(f"{fid}: status '{status}' — allowed: {', '.join(FINDING_STATUSES)}")
        if severity == "LOW" and status == "open":
            res.warnings.append(f"{fid}: LOW findings are not fixed in the loop — mark them 'noted' and record them in implementation-notes.md")


def check_approved_without_blocking_findings(fm, sections, res: Result) -> None:
    blocking = [fid for fid, sev, status in _findings(sections) if sev in ("HIGH", "MEDIUM") and status == "open"]
    verdict = fm.get("verdict")
    if verdict == "approved" and blocking:
        res.errors.append(f"verdict: approved, but HIGH/MEDIUM findings are still open: {', '.join(blocking)}")
    if verdict == "changes-requested" and not blocking:
        res.warnings.append("verdict: changes-requested without any open HIGH/MEDIUM finding — should it be approved?")
    if verdict == "escalated" and fm.get("round") != "3":
        res.errors.append("verdict: escalated is allowed only after round 3")


def check_entities_have_source(fm, sections, res: Result) -> None:
    body = section(sections, "Entities")
    parts = re.split(r"^###\s+(.+?)\s*$", body, flags=re.MULTILINE)
    for name, content in zip(parts[1::2], parts[2::2]):
        if PLACEHOLDER_RE.fullmatch(name.strip()):
            continue
        m = re.search(r"\*\*Source:\*\*(.*)", content)
        if not m or not re.search(r"(US|FR|BR|NFR)-\d{3}", m.group(1)):
            res.errors.append(f"Entity '{name}': missing '**Source:**' with the requirements (US/FR/BR/NFR) that need it")


def check_finished_run_has_next_steps(fm, sections, res: Result) -> None:
    if fm.get("status") in ("paused", "stopped") and not section(sections, "Next steps").strip():
        res.errors.append(f"Run {fm.get('status')}: 'Next steps' must tell the human what to do to resume")
    if fm.get("mode") != "auto" and re.search(r"\(auto\)", section(sections, "Stage log")):
        res.warnings.append("Stage log shows auto-approvals, but the run mode is not 'auto'")


CHECKS = {
    "fr_has_ac": check_fr_has_ac,
    "ac_has_gwt": check_ac_has_gwt,
    "approved_without_open_questions": check_approved_without_open_questions,
    "size_l_warning": check_size_l_warning,
    "e2e_has_e2e_tests": check_e2e_has_e2e_tests,
    "passed_has_no_unchecked": check_passed_has_no_unchecked,
    "inline_analysis_present": check_inline_analysis_present,
    "isolation_covers_changed_files": check_isolation_covers_changed_files,
    "increments_format": check_increments_format,
    "scope_not_empty": check_scope_not_empty,
    "review_findings_valid": check_review_findings_valid,
    "approved_without_blocking_findings": check_approved_without_blocking_findings,
    "entities_have_source": check_entities_have_source,
    "finished_run_has_next_steps": check_finished_run_has_next_steps,
}


# --------------------------------------------------------------------------- cross-document checks

def cross_check(docs: list[tuple[Result, dict, dict]]) -> None:
    """Checks that need several documents (directory mode): data model coverage of specs,
    increments in the plan of a size L task."""
    sizes = {res.path.parent: fm.get("size") for res, fm, _ in docs if res.doc_type == "task"}
    for res, fm, sections in docs:
        if res.doc_type == "plan" and sizes.get(res.path.parent) == "L" \
                and normalize_heading("Increments") not in sections:
            res.errors.append("The task is size L — the plan must split it into increments (## Increments with ### INC-n)")
    covered = set()
    plans = []
    for res, fm, _ in docs:
        if res.doc_type == "db-plan":
            plans.append(res)
            covered.update(fm.get("specs") or [])
    for res, fm, sections in docs:
        if res.doc_type != "spec" or fm.get("status") not in ("approved", "review"):
            continue
        m = re.search(r"\*\*Data impact:\*\*\s*(none|new|changed)\b", section(sections, "Data model (conceptual)"))
        if m and m.group(1) != "none" and fm.get("id") not in covered:
            where = plans[0].path if plans else "docs/database/db-plan.md (missing)"
            res.warnings.append(
                f"{fm.get('id')} has data impact '{m.group(1)}' but {where} does not list it in 'specs' — run /bykai:db-plan update"
            )


# --------------------------------------------------------------------------- validation

def _rule_skipped(rule: dict, fm: dict) -> bool:
    for key, values in rule.get("unless", {}).items():
        if fm.get(key) in values:
            return True
    return False


def validate_text(text: str, path: Path, schemas: dict, require_type: bool = True) -> Result | None:
    res = Result(path)
    fm, body = split_frontmatter(text)
    if fm is None or "type" not in fm:
        if require_type:
            res.errors.append("Missing YAML frontmatter with a 'type' field")
            return res
        return None
    doc_type = fm["type"]
    res.doc_type = doc_type
    schema = schemas.get(doc_type)
    if schema is None:
        if require_type:
            res.errors.append(f"Unknown document type '{doc_type}' (known: {', '.join(sorted(k for k in schemas if not k.startswith('$')))})")
            return res
        return None

    for key in schema.get("required_fields", []):
        if key not in fm or fm[key] in ("", None):
            if not (key in fm and isinstance(fm[key], list)):
                res.errors.append(f"Frontmatter: missing required field '{key}'")
    for key, allowed in schema.get("enums", {}).items():
        if key in fm and fm[key] not in allowed:
            res.errors.append(f"Frontmatter: '{key}: {fm[key]}' — allowed: {', '.join(allowed)}")
    for key, pattern in schema.get("patterns", {}).items():
        value = fm.get(key)
        if isinstance(value, str) and value and not re.match(pattern, value):
            res.errors.append(f"Frontmatter: '{key}: {value}' does not match {pattern}")
    for key, pattern in schema.get("list_patterns", {}).items():
        value = fm.get(key)
        if value is None:
            continue
        if not isinstance(value, list):
            res.errors.append(f"Frontmatter: '{key}' must be a list")
            continue
        for item in value:
            if not re.match(pattern, item):
                res.errors.append(f"Frontmatter: item '{item}' in '{key}' does not match {pattern}")
    for key, value in fm.items():
        values = value if isinstance(value, list) else [value]
        if any(isinstance(v, str) and PLACEHOLDER_RE.search(v) for v in values):
            res.warnings.append(f"Frontmatter: field '{key}' contains an unfilled <...> placeholder")

    sections = extract_sections(body)
    for name in schema.get("sections", []):
        if normalize_heading(name) not in sections:
            res.errors.append(f"Missing section '## {name}'")
        elif not sections[normalize_heading(name)].strip():
            res.warnings.append(f"Section '## {name}' is empty (write 'Not applicable' if intended)")

    for rule in schema.get("section_rules", []):
        if _rule_skipped(rule, fm):
            continue
        content = sections.get(normalize_heading(rule["section"]))
        if content is not None and not re.search(rule["must_match"], content):
            res.errors.append(f"Section '{rule['section']}': {rule['message']}")

    for check in schema.get("checks", []):
        CHECKS[check](fm, sections, res)
    res.parsed = (fm, sections)
    return res


def iter_markdown(paths: list[Path]):
    for p in paths:
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*.md") if ".git" not in x.parts)
        else:
            yield p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate bykai process artifacts")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    parser.add_argument("--schemas", type=Path, default=DEFAULT_SCHEMAS)
    args = parser.parse_args(argv)

    try:
        schemas = json.loads(args.schemas.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot load schemas: {exc}", file=sys.stderr)
        return 2

    results: list[Result] = []
    for path in iter_markdown(args.paths):
        if not path.exists():
            print(f"Does not exist: {path}", file=sys.stderr)
            return 2
        explicit = path in args.paths
        res = validate_text(path.read_text(encoding="utf-8"), path, schemas, require_type=explicit)
        if res is not None:
            results.append(res)

    cross_check([(r, *r.parsed) for r in results if r.parsed is not None])

    failed = 0
    for res in results:
        problems = res.errors + (res.warnings if args.strict else [])
        status = "FAIL" if problems else ("WARN" if res.warnings else "OK")
        print(f"[{status}] {res.path} ({res.doc_type or '?'})")
        for e in res.errors:
            print(f"    error: {e}")
        for w in res.warnings:
            print(f"    warning: {w}")
        failed += bool(problems)

    print(f"\nChecked {len(results)} document(s); invalid: {failed}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
