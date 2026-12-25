"""Tests for the artifact validator (skills/delivery-process/scripts/validate_docs.py)."""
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
        self.text = (EXAMPLES / "SPEC-001-authentication.md").read_text(encoding="utf-8")

    def test_fr_without_ac_is_error(self):
        broken = self.text.replace("  - **AC-002.1**", "  - **XX-002.1**").replace(
            "  - **AC-002.2**", "  - **XX-002.2**").replace("  - **AC-002.3**", "  - **XX-002.3**")
        res = validate(broken)
        self.assertTrue(any("FR-002" in e for e in res.errors), res.errors)

    def test_ac_without_given_when_then_is_error(self):
        broken = self.text.replace("    - *Given* an account with 4 consecutive failed attempts\n", "")
        res = validate(broken)
        self.assertTrue(any("AC-002.1" in e for e in res.errors), res.errors)

    def test_approved_with_open_question_is_error(self):
        broken = self.text.replace("- [x] Is the counter", "- [ ] Is the counter")
        res = validate(broken)
        self.assertTrue(any("Open questions" in e for e in res.errors), res.errors)

    def test_missing_section_is_error(self):
        broken = self.text.replace("## Business rules", "## Something else")
        res = validate(broken)
        self.assertIn("Missing section '## Business rules'", res.errors)

    def test_bad_enum_and_id(self):
        broken = self.text.replace("status: approved", "status: done").replace("id: SPEC-001", "id: SPEC-1")
        res = validate(broken)
        self.assertTrue(any("status: done" in e for e in res.errors))
        self.assertTrue(any("id: SPEC-1" in e for e in res.errors))


class TaskAndPlanRules(unittest.TestCase):
    task = (EXAMPLES / "tasks" / "TASK-001-account-lockout" / "task.md").read_text(encoding="utf-8")
    plan = (EXAMPLES / "tasks" / "TASK-001-account-lockout" / "plan.md").read_text(encoding="utf-8")

    def test_plan_needs_passing_on_skeleton_list(self):
        text = self.plan.replace("### Passing on skeleton", "### Notes")
        self.assertTrue(any("Passing on skeleton" in e for e in validate(text).errors))
        relaxed = text.replace("tdd: required", "tdd: not-applicable")
        self.assertFalse(any("Passing on skeleton" in e for e in validate(relaxed).errors))

    def test_plan_needs_test_setup(self):
        text = self.plan.replace("### Test setup", "### Notes")
        self.assertTrue(any("Test setup" in e for e in validate(text).errors))
        relaxed = text.replace("tdd: required", "tdd: not-applicable")
        self.assertFalse(any("Test setup" in e for e in validate(relaxed).errors))

    def test_isolation_must_cover_changed_production_files(self):
        self.assertFalse(any("Test isolation" in w for w in validate(self.plan).warnings))
        text = self.plan.replace(', "src/auth/api/login.route.ts"]', ']')
        warnings = [w for w in validate(text).warnings if "Test isolation" in w]
        self.assertEqual(len(warnings), 1)
        self.assertIn("src/auth/api/login.route.ts", warnings[0])
        self.assertNotIn("tests/support", warnings[0])  # test support is never required in the lists

    def test_broad_deny_covers_changed_files(self):
        text = self.plan.replace('"deny": ["src/auth/application/login.ts"', '"deny": ["src/**", "src/auth/application/login.ts"')
        text = text.replace(', "src/auth/api/login.route.ts"]', ']')
        self.assertFalse(any("Test isolation" in w for w in validate(text).warnings))

    INC = ("## Increments\n\n### INC-1: lockout end to end\n- **ACs:** AC-002.1\n\n"
           "### INC-2: expiry\n- **ACs:** AC-002.3\n\n## Files to change")

    def test_increments_need_inc_blocks_with_acs(self):
        ok = self.plan.replace("## Files to change", self.INC, 1)
        self.assertEqual(validate(ok).errors, [])
        no_ac = ok.replace("- **ACs:** AC-002.3", "- **ACs:** later")
        self.assertTrue(any("INC-2" in e for e in validate(no_ac).errors))
        no_blocks = self.plan.replace("## Files to change", "## Increments\nSome text.\n\n## Files to change", 1)
        self.assertTrue(any("### INC-n" in e for e in validate(no_blocks).errors))

    def test_size_l_task_plan_needs_increments(self):
        task_l = self.task.replace("size: M", "size: L")
        def cross(plan_text):
            t = vd.validate_text(task_l, Path("t/task.md"), SCHEMAS)
            pl = vd.validate_text(plan_text, Path("t/plan.md"), SCHEMAS)
            vd.cross_check([(r, *r.parsed) for r in (t, pl)])
            return pl
        self.assertTrue(any("size L" in e for e in cross(self.plan).errors))
        self.assertEqual(cross(self.plan.replace("## Files to change", self.INC, 1)).errors, [])

    def test_inline_analysis_needs_section_with_go(self):
        inline = self.plan.replace("analysis: separate", "analysis: inline")
        self.assertTrue(any("## Analysis" in e for e in validate(inline).errors))
        with_section = inline.replace("## Goal and scope", "## Analysis\nKnown area.\n\n**Recommendation:** split\n\n## Goal and scope")
        self.assertTrue(any("Recommendation" in e for e in validate(with_section).errors))
        ok = with_section.replace("**Recommendation:** split", "**Recommendation:** go")
        self.assertEqual(validate(ok).errors, [])

    def test_size_l_warns(self):
        res = validate(self.task.replace("size: M", "size: L"))
        self.assertEqual(res.errors, [])
        self.assertTrue(any("Size L" in w for w in res.warnings))

    def test_requirements_pattern(self):
        res = validate(self.task.replace("[FR-001, FR-002", "[US-001, FR-002"))
        self.assertTrue(any("US-001" in e for e in res.errors), res.errors)

    def test_docs_task_does_not_need_ac(self):
        text = self.task.replace("kind: feature", "kind: docs")
        text = text.split("## Acceptance criteria")[0] + "## Acceptance criteria\nNot applicable.\n\n## Dependencies\nNone.\n\n## Notes\nNone.\n"
        self.assertEqual(validate(text).errors, [])

    def test_plan_e2e_required_needs_e2e_tests(self):
        broken = self.plan.replace("| E2E-1 | e2e |", "| E2E-1 | unit |").replace("tests/e2e/", "tests/x/")
        res = validate(broken)
        self.assertTrue(any("e2e" in e for e in res.errors), res.errors)

    def test_plan_without_contracts_is_error_unless_not_applicable(self):
        broken = self.plan.replace("### K-", "### X-")
        self.assertTrue(any("Contracts" in e for e in validate(broken).errors))
        relaxed = broken.replace("tdd: required", "tdd: not-applicable")
        self.assertFalse(any("Contracts" in e for e in validate(relaxed).errors))

    def test_dod_report_passed_with_unchecked_is_error(self):
        text = (TEMPLATES / "dod-report.md").read_text(encoding="utf-8").replace("result: failed", "result: passed")
        res = validate(text)
        self.assertTrue(any("unmet" in e for e in res.errors), res.errors)


class StandardRules(unittest.TestCase):
    def test_standard_requires_non_empty_scope(self):
        text = (TEMPLATES / "standard.md").read_text(encoding="utf-8").replace('scope: ["apps/web/**"]', "scope: []")
        self.assertTrue(any("scope" in e for e in validate(text).errors))

    def test_plan_requires_project_standards_section(self):
        plan = (EXAMPLES / "tasks" / "TASK-001-account-lockout" / "plan.md").read_text(encoding="utf-8")
        res = validate(plan.replace("## Project standards", "## Other"))
        self.assertIn("Missing section '## Project standards'", res.errors)


class ReviewRules(unittest.TestCase):
    template = (TEMPLATES / "review.md").read_text(encoding="utf-8")

    def test_approved_with_open_medium_is_error(self):
        res = validate(self.template.replace("verdict: changes-requested", "verdict: approved"))
        self.assertTrue(any("CR-01" in e for e in res.errors), res.errors)

    def test_approved_after_fix_is_valid(self):
        text = self.template.replace("verdict: changes-requested", "verdict: approved").replace(
            "| <recommendation> | open |", "| <recommendation> | fixed |")
        self.assertEqual(validate(text).errors, [])

    def test_invalid_severity_and_status(self):
        text = self.template.replace("| CR-01 | MEDIUM |", "| CR-01 | major |").replace("| noted |", "| ignored |")
        errors = validate(text).errors
        self.assertTrue(any("severity 'major'" in e for e in errors), errors)
        self.assertTrue(any("status 'ignored'" in e for e in errors), errors)

    def test_open_low_warns(self):
        res = validate(self.template.replace("| noted |", "| open |"))
        self.assertTrue(any("CR-02" in w for w in res.warnings), res.warnings)

    def test_escalated_only_in_round_three(self):
        text = self.template.replace("verdict: changes-requested", "verdict: escalated")
        self.assertTrue(any("round 3" in e for e in validate(text).errors))
        self.assertFalse(any("round 3" in e for e in validate(text.replace("round: 1", "round: 3")).errors))

    def test_dod_passed_with_open_high_finding_is_error(self):
        text = (TEMPLATES / "dod-report.md").read_text(encoding="utf-8")
        text = text.replace("result: failed", "result: passed").replace("- [ ]", "- [x]")
        text = text.replace("## Required actions", "| CR-03 | HIGH | a.ts:1 | x | y | open |\n\n## Required actions")
        self.assertTrue(any("open HIGH/MEDIUM" in e for e in validate(text).errors))


class RunReportRules(unittest.TestCase):
    template = (TEMPLATES / "run-report.md").read_text(encoding="utf-8")

    def test_template_is_valid(self):
        self.assertEqual(validate(self.template).errors, [])

    def test_paused_without_next_steps_is_error(self):
        text = self.template.replace("status: running", "status: paused").replace(
            "<Exactly what the human should do next (answer questions, approve, run a command to resume).>", "")
        self.assertTrue(any("Next steps" in e for e in validate(text).errors))

    def test_auto_approval_in_gated_run_warns(self):
        text = self.template.replace("approved by human", "approved (auto)")
        self.assertTrue(any("auto" in w for w in validate(text).warnings))
        self.assertFalse(any("auto-approvals" in w for w in validate(text.replace("mode: gated", "mode: auto")).warnings))

    def test_invalid_profile_is_error(self):
        text = self.template.replace("profile: balanced", "profile: turbo")
        self.assertTrue(any("turbo" in e for e in validate(text).errors))

    def test_invalid_mode_and_id(self):
        text = self.template.replace("mode: gated", "mode: yolo").replace("id: RUN-20260101-0900-spec-001", "id: RUN-1")
        errors = validate(text).errors
        self.assertTrue(any("yolo" in e for e in errors), errors)
        self.assertTrue(any("RUN-1" in e for e in errors), errors)


class DataModelRules(unittest.TestCase):
    plan = (EXAMPLES / "database" / "db-plan.md").read_text(encoding="utf-8")
    spec = (EXAMPLES / "SPEC-001-authentication.md").read_text(encoding="utf-8")

    def test_entity_without_source_is_error(self):
        broken = self.plan.replace("- **Source:** SPEC-001/FR-001, SPEC-001/FR-002, SPEC-001/BR-001, SPEC-001/NFR-001\n", "")
        self.assertTrue(any("Entity 'Account'" in e for e in validate(broken).errors))

    def test_traceability_and_paradigm_required(self):
        broken = self.plan.replace("paradigm: relational", "paradigm: spreadsheet")
        broken = broken.split("## Traceability")[0] + "## Traceability\nTODO\n\n## Open questions\nNone.\n\n## Change history\nNone.\n"
        errors = validate(broken).errors
        self.assertTrue(any("paradigm" in e for e in errors), errors)
        self.assertTrue(any("Traceability" in e for e in errors), errors)

    def test_spec_must_declare_data_impact(self):
        broken = self.spec.replace("**Data impact:** new", "Data changes: some")
        self.assertTrue(any("Data impact" in e for e in validate(broken).errors))

    def test_cross_check_reports_uncovered_spec(self):
        spec = vd.validate_text(self.spec, Path("spec.md"), SCHEMAS)
        plan = vd.validate_text(self.plan.replace("specs: [SPEC-001]", "specs: [SPEC-002]"), Path("db-plan.md"), SCHEMAS)
        vd.cross_check([(r, *r.parsed) for r in (spec, plan)])
        self.assertTrue(any("SPEC-001" in w and "db-plan update" in w for w in spec.warnings), spec.warnings)

    def test_cross_check_quiet_when_covered_or_no_impact(self):
        spec = vd.validate_text(self.spec, Path("spec.md"), SCHEMAS)
        plan = vd.validate_text(self.plan, Path("db-plan.md"), SCHEMAS)
        vd.cross_check([(r, *r.parsed) for r in (spec, plan)])
        self.assertEqual(spec.warnings, [])
        none_spec = vd.validate_text(self.spec.replace("**Data impact:** new", "**Data impact:** none"), Path("s.md"), SCHEMAS)
        vd.cross_check([(none_spec, *none_spec.parsed)])
        self.assertEqual(none_spec.warnings, [])


class InvestigationRules(unittest.TestCase):
    template = (TEMPLATES / "investigation.md").read_text(encoding="utf-8")

    def filled(self):
        text = self.template.replace("<Facts with file + symbol references (`src/import/run.ts` → `runImport()`), "
                                     "command output, measurements. Hypotheses marked as such.>",
                                     "`src/import/run.ts` → `runImport()` loads rows one by one.")
        return text.replace("title: <The question in one line, e.g. \"Why does the nightly import take 10 minutes?\">",
                            "title: Why is the nightly import slow")

    def test_filled_investigation_is_valid(self):
        res = validate(self.filled())
        self.assertEqual(res.errors, [])
        self.assertEqual(res.doc_type, "investigation")

    def test_findings_need_code_references_and_valid_recommendation(self):
        no_refs = self.filled().replace("`src/import/run.ts` → `runImport()` loads", "The import loads")
        self.assertTrue(any("Findings" in e for e in validate(no_refs).errors))
        bad = self.filled().replace("recommendation: no-action", "recommendation: go")
        self.assertTrue(any("recommendation" in e for e in validate(bad).errors))


class Parsing(unittest.TestCase):
    def test_frontmatter_subset(self):
        fm, _ = vd.split_frontmatter("---\na: 1   # comment\nb: [x, y]\nc: []\nd: \"q # r\"\ne:\n  - p\n  - q\n---\n")
        self.assertEqual(fm, {"a": "1", "b": ["x", "y"], "c": [], "d": "q # r", "e": ["p", "q"]})

    def test_missing_frontmatter(self):
        self.assertIn("Missing YAML frontmatter", validate("# Title\n").errors[0])

    def test_headings_inside_code_fence_ignored(self):
        sections = vd.extract_sections("## A\n```\n## B\n```\n## 2. C\ntekst\n")
        self.assertEqual(set(sections), {"a", "c"})


if __name__ == "__main__":
    unittest.main()
