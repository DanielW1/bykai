"""Testy walidatora artefaktów (skills/delivery-process/scripts/validate_docs.py)."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "delivery-process"
spec = importlib.util.spec_from_file_location("validate_docs", SKILL / "scripts" / "validate_docs.py")
vd = importlib.util.module_from_spec(spec)
sys.modules["validate_docs"] = vd
spec.loader.exec_module(vd)
SCHEMAS = json.loads((SKILL / "references" / "schemas.json").read_text(encoding="utf-8"))
EXAMPLES = SKILL / "references" / "examples"
TEMPLATES = SKILL / "references" / "schemas"


def validate(text):
    return vd.validate_text(text, Path("doc.md"), SCHEMAS)


class TemplatesAndExamples(unittest.TestCase):
    def test_every_schema_has_a_template(self):
        types = {k for k in SCHEMAS if not k.startswith("$")}
        templates = {p.stem for p in TEMPLATES.glob("*.md")}
        self.assertEqual(types, templates)

    def test_templates_have_no_errors(self):
        for path in TEMPLATES.glob("*.md"):
            with self.subTest(path=path.name):
                res = validate(path.read_text(encoding="utf-8"))
                self.assertEqual(res.errors, [])
                self.assertEqual(res.doc_type, path.stem)

    def test_examples_are_fully_valid(self):
        for path in EXAMPLES.rglob("*.md"):
            with self.subTest(path=path.name):
                res = validate(path.read_text(encoding="utf-8"))
                self.assertEqual(res.errors + res.warnings, [])


class SpecRules(unittest.TestCase):
    def setUp(self):
        self.text = (EXAMPLES / "SPEC-001-uwierzytelnianie.md").read_text(encoding="utf-8")

    def test_fr_without_ac_is_error(self):
        broken = self.text.replace("  - **AC-002.1**", "  - **XX-002.1**").replace(
            "  - **AC-002.2**", "  - **XX-002.2**").replace("  - **AC-002.3**", "  - **XX-002.3**")
        res = validate(broken)
        self.assertTrue(any("FR-002" in e for e in res.errors), res.errors)

    def test_ac_without_given_when_then_is_error(self):
        broken = self.text.replace("    - *Given* konto z 4 kolejnymi nieudanymi próbami\n", "")
        res = validate(broken)
        self.assertTrue(any("AC-002.1" in e for e in res.errors), res.errors)

    def test_approved_with_open_question_is_error(self):
        broken = self.text.replace("- [x] Czy licznik", "- [ ] Czy licznik")
        res = validate(broken)
        self.assertTrue(any("Otwarte pytania" in e for e in res.errors), res.errors)

    def test_missing_section_is_error(self):
        broken = self.text.replace("## Reguły biznesowe", "## Coś innego")
        res = validate(broken)
        self.assertIn("Brak sekcji '## Reguły biznesowe'", res.errors)

    def test_bad_enum_and_id(self):
        broken = self.text.replace("status: approved", "status: done").replace("id: SPEC-001", "id: SPEC-1")
        res = validate(broken)
        self.assertTrue(any("status: done" in e for e in res.errors))
        self.assertTrue(any("id: SPEC-1" in e for e in res.errors))


class TaskAndPlanRules(unittest.TestCase):
    task = (EXAMPLES / "tasks" / "TASK-001-blokada-konta" / "task.md").read_text(encoding="utf-8")
    plan = (EXAMPLES / "tasks" / "TASK-001-blokada-konta" / "plan.md").read_text(encoding="utf-8")

    def test_size_l_warns(self):
        res = validate(self.task.replace("size: M", "size: L"))
        self.assertEqual(res.errors, [])
        self.assertTrue(any("Rozmiar L" in w for w in res.warnings))

    def test_requirements_pattern(self):
        res = validate(self.task.replace("[FR-001, FR-002", "[US-001, FR-002"))
        self.assertTrue(any("US-001" in e for e in res.errors), res.errors)

    def test_docs_task_does_not_need_ac(self):
        text = self.task.replace("kind: feature", "kind: docs")
        text = text.split("## Kryteria akceptacji")[0] + "## Kryteria akceptacji\nNie dotyczy.\n\n## Zależności\nBrak.\n\n## Uwagi\nBrak.\n"
        self.assertEqual(validate(text).errors, [])

    def test_plan_e2e_required_needs_e2e_tests(self):
        broken = self.plan.replace("| E2E-1 | e2e |", "| E2E-1 | unit |").replace("tests/e2e/", "tests/x/")
        res = validate(broken)
        self.assertTrue(any("e2e" in e for e in res.errors), res.errors)

    def test_plan_without_contracts_is_error_unless_not_applicable(self):
        broken = self.plan.replace("### K-", "### X-")
        self.assertTrue(any("Kontrakty" in e for e in validate(broken).errors))
        relaxed = broken.replace("tdd: required", "tdd: not-applicable")
        self.assertFalse(any("Kontrakty" in e for e in validate(relaxed).errors))

    def test_dod_report_passed_with_unchecked_is_error(self):
        text = (TEMPLATES / "dod-report.md").read_text(encoding="utf-8").replace("result: failed", "result: passed")
        res = validate(text)
        self.assertTrue(any("niespełnione" in e for e in res.errors), res.errors)


class StandardRules(unittest.TestCase):
    def test_standard_requires_non_empty_scope(self):
        text = (TEMPLATES / "standard.md").read_text(encoding="utf-8").replace('scope: ["apps/web/**"]', "scope: []")
        self.assertTrue(any("scope" in e for e in validate(text).errors))

    def test_plan_requires_project_standards_section(self):
        plan = (EXAMPLES / "tasks" / "TASK-001-blokada-konta" / "plan.md").read_text(encoding="utf-8")
        res = validate(plan.replace("## Standardy projektu", "## Inne"))
        self.assertIn("Brak sekcji '## Standardy projektu'", res.errors)


class Parsing(unittest.TestCase):
    def test_frontmatter_subset(self):
        fm, _ = vd.split_frontmatter("---\na: 1   # komentarz\nb: [x, y]\nc: []\nd: \"q # r\"\ne:\n  - p\n  - q\n---\n")
        self.assertEqual(fm, {"a": "1", "b": ["x", "y"], "c": [], "d": "q # r", "e": ["p", "q"]})

    def test_missing_frontmatter(self):
        self.assertIn("Brak frontmattera", validate("# Tytuł\n").errors[0])

    def test_headings_inside_code_fence_ignored(self):
        sections = vd.extract_sections("## A\n```\n## B\n```\n## 2. C\ntekst\n")
        self.assertEqual(set(sections), {"a", "c"})


if __name__ == "__main__":
    unittest.main()
