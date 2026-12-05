#!/usr/bin/env python3
"""Walidator artefaktów procesu bykai.

Sprawdza dokumenty Markdown (PRD, SPEC, TASK, plan, ...) względem schematów
z ../references/schemas.json: frontmatter, wymagane sekcje i reguły treści.

Użycie:
    validate_docs.py <plik-lub-katalog> [...] [--strict] [--schemas PATH]

Kod wyjścia: 0 — brak błędów, 1 — błędy walidacji, 2 — błąd użycia.
Tylko biblioteka standardowa.
"""
from __future__ import annotations

import argparse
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
    """Minimalny parser YAML: `klucz: wartość`, listy `[a, b]` i listy blokowe `- a`."""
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

def check_fr_has_ac(fm, sections, res: Result) -> None:
    body = sections.get(normalize_heading("Wymagania funkcjonalne"), "")
    parts = re.split(r"^###\s+FR-(\d{3})\b.*$", body, flags=re.MULTILINE)
    # parts = [przed, nr1, treść1, nr2, treść2, ...]
    for num, content in zip(parts[1::2], parts[2::2]):
        if not re.search(rf"AC-{num}\.\d+", content):
            res.errors.append(f"FR-{num}: brak kryteriów akceptacji AC-{num}.N")
        foreign = {a for a in re.findall(r"AC-(\d{3})\.\d+", content) if a != num}
        if foreign:
            res.warnings.append(
                f"FR-{num}: kryteria z innym numerem ({', '.join(sorted(foreign))}) — AC powinno mieć numer swojego FR"
            )


def check_ac_has_gwt(fm, sections, res: Result) -> None:
    body = sections.get(normalize_heading("Wymagania funkcjonalne"), "")
    blocks = re.split(r"(?=\*\*AC-\d{3}\.\d+\*\*|^\s*[-*]\s+AC-\d{3}\.\d+)", body, flags=re.MULTILINE)
    for block in blocks:
        m = re.match(r"\s*(?:[-*]\s+)?\**(AC-\d{3}\.\d+)", block)
        if not m:
            continue
        chunk = re.split(r"^###\s", block, flags=re.MULTILINE)[0].lower()
        has_given = re.search(r"\bgiven\b|zakładając|mając", chunk)
        has_when = re.search(r"\bwhen\b|\bgdy\b|\bkiedy\b", chunk)
        has_then = re.search(r"\bthen\b|\bwtedy\b|\bwówczas\b", chunk)
        if not (has_given and has_when and has_then):
            res.errors.append(f"{m.group(1)}: brak struktury Given/When/Then")


def check_approved_without_open_questions(fm, sections, res: Result) -> None:
    if fm.get("status") == "approved":
        questions = sections.get(normalize_heading("Otwarte pytania"), "")
        if UNCHECKED_RE.search(questions):
            res.errors.append("Status 'approved', ale sekcja 'Otwarte pytania' zawiera nierozwiązane pytania '- [ ]'")


def check_size_l_warning(fm, sections, res: Result) -> None:
    if fm.get("size") == "L":
        res.warnings.append("Rozmiar L — zadanie powinno zostać podzielone przed planowaniem")


def check_e2e_has_e2e_tests(fm, sections, res: Result) -> None:
    if fm.get("e2e") == "required":
        strategy = sections.get(normalize_heading("Strategia testów"), "")
        # poziom "e2e" jako osobna komórka tabeli (nie identyfikator scenariusza E2E-n)
        if not re.search(r"\|\s*e2e\s*\|", strategy, re.IGNORECASE):
            res.errors.append("e2e: required, ale 'Strategia testów' nie zawiera testów na poziomie e2e")


def check_passed_has_no_unchecked(fm, sections, res: Result) -> None:
    if fm.get("result") != "passed":
        return
    for name in ("DoD ogólne", "DoD zadania"):
        if UNCHECKED_RE.search(sections.get(normalize_heading(name), "")):
            res.errors.append(f"result: passed, ale sekcja '{name}' ma niespełnione pozycje '- [ ]'")
    if "❌" in sections.get(normalize_heading("Wyniki poleceń"), ""):
        res.errors.append("result: passed, ale 'Wyniki poleceń' zawiera niepowodzenie ❌")


def check_scope_not_empty(fm, sections, res: Result) -> None:
    if isinstance(fm.get("scope"), list) and not fm["scope"]:
        res.errors.append("Frontmatter: 'scope' nie może być pustą listą — podaj globy ścieżek (np. [\"apps/web/**\"])")


CHECKS = {
    "fr_has_ac": check_fr_has_ac,
    "ac_has_gwt": check_ac_has_gwt,
    "approved_without_open_questions": check_approved_without_open_questions,
    "size_l_warning": check_size_l_warning,
    "e2e_has_e2e_tests": check_e2e_has_e2e_tests,
    "passed_has_no_unchecked": check_passed_has_no_unchecked,
    "scope_not_empty": check_scope_not_empty,
}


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
            res.errors.append("Brak frontmattera YAML z polem 'type'")
            return res
        return None
    doc_type = fm["type"]
    res.doc_type = doc_type
    schema = schemas.get(doc_type)
    if schema is None:
        if require_type:
            res.errors.append(f"Nieznany typ dokumentu '{doc_type}' (znane: {', '.join(sorted(k for k in schemas if not k.startswith('$')))})")
            return res
        return None

    for key in schema.get("required_fields", []):
        if key not in fm or fm[key] in ("", None):
            if not (key in fm and isinstance(fm[key], list)):
                res.errors.append(f"Frontmatter: brak wymaganego pola '{key}'")
    for key, allowed in schema.get("enums", {}).items():
        if key in fm and fm[key] not in allowed:
            res.errors.append(f"Frontmatter: '{key}: {fm[key]}' — dozwolone: {', '.join(allowed)}")
    for key, pattern in schema.get("patterns", {}).items():
        value = fm.get(key)
        if isinstance(value, str) and value and not re.match(pattern, value):
            res.errors.append(f"Frontmatter: '{key}: {value}' nie pasuje do wzorca {pattern}")
    for key, pattern in schema.get("list_patterns", {}).items():
        value = fm.get(key)
        if value is None:
            continue
        if not isinstance(value, list):
            res.errors.append(f"Frontmatter: '{key}' musi być listą")
            continue
        for item in value:
            if not re.match(pattern, item):
                res.errors.append(f"Frontmatter: element '{item}' w '{key}' nie pasuje do wzorca {pattern}")
    for key, value in fm.items():
        values = value if isinstance(value, list) else [value]
        if any(isinstance(v, str) and PLACEHOLDER_RE.search(v) for v in values):
            res.warnings.append(f"Frontmatter: pole '{key}' zawiera niewypełniony placeholder <...>")

    sections = extract_sections(body)
    for name in schema.get("sections", []):
        if normalize_heading(name) not in sections:
            res.errors.append(f"Brak sekcji '## {name}'")
        elif not sections[normalize_heading(name)].strip():
            res.warnings.append(f"Sekcja '## {name}' jest pusta (wpisz 'Nie dotyczy', jeśli tak ma być)")

    for rule in schema.get("section_rules", []):
        if _rule_skipped(rule, fm):
            continue
        content = sections.get(normalize_heading(rule["section"]))
        if content is not None and not re.search(rule["must_match"], content):
            res.errors.append(f"Sekcja '{rule['section']}': {rule['message']}")

    for check in schema.get("checks", []):
        CHECKS[check](fm, sections, res)
    return res


def iter_markdown(paths: list[Path]):
    for p in paths:
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*.md") if ".git" not in x.parts)
        else:
            yield p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Walidacja artefaktów procesu bykai")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--strict", action="store_true", help="traktuj ostrzeżenia jak błędy")
    parser.add_argument("--schemas", type=Path, default=DEFAULT_SCHEMAS)
    args = parser.parse_args(argv)

    try:
        schemas = json.loads(args.schemas.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Nie można wczytać schematów: {exc}", file=sys.stderr)
        return 2

    results: list[Result] = []
    for path in iter_markdown(args.paths):
        if not path.exists():
            print(f"Nie istnieje: {path}", file=sys.stderr)
            return 2
        explicit = path in args.paths
        res = validate_text(path.read_text(encoding="utf-8"), path, schemas, require_type=explicit)
        if res is not None:
            results.append(res)

    failed = 0
    for res in results:
        problems = res.errors + (res.warnings if args.strict else [])
        status = "FAIL" if problems else ("WARN" if res.warnings else "OK")
        print(f"[{status}] {res.path} ({res.doc_type or '?'})")
        for e in res.errors:
            print(f"    błąd: {e}")
        for w in res.warnings:
            print(f"    ostrzeżenie: {w}")
        failed += bool(problems)

    print(f"\nSprawdzono {len(results)} dokument(ów); niepoprawnych: {failed}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
