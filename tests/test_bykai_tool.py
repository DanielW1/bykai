"""Tests for the orchestrator helper (skills/delivery-process/scripts/bykai_tool.py)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFS = ROOT / "skills" / "delivery-process" / "references"
TOOL = ROOT / "skills" / "delivery-process" / "scripts" / "bykai_tool.py"
EXAMPLES = REFS / "examples"


def run(*args, cwd):
    proc = subprocess.run([sys.executable, str(TOOL), *args], cwd=cwd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class ToolTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        docs = self.root / "docs"
        (docs / "specs").mkdir(parents=True)
        (docs / "database").mkdir()
        shutil.copy(EXAMPLES / "SPEC-001-authentication.md", docs / "specs")
        shutil.copytree(EXAMPLES / "tasks", docs / "tasks")
        shutil.copy(EXAMPLES / "database" / "db-plan.md", docs / "database")
        self.task_dir = docs / "tasks" / "TASK-001-account-lockout"
        self.plan = self.task_dir / "plan.md"

    def tearDown(self):
        self.tmp.cleanup()

    def init_git(self):
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")
        (self.root / ".gitignore").write_text(".bykai/\n")
        (self.root / "src").mkdir()
        (self.root / "src" / "a.ts").write_text("export const a = 1;\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")


class Isolation(ToolTest):
    def test_on_writes_lock_with_task_and_gitignore(self):
        code, out = run("isolation-on", str(self.plan), cwd=self.root)
        self.assertEqual(code, 0, out)
        cfg = json.loads((self.root / ".bykai" / "test-isolation.json").read_text())
        self.assertEqual(cfg["task"], "TASK-001")
        self.assertIn("src/auth/domain/**", cfg["deny"])
        self.assertIn(".bykai/", (self.root / ".gitignore").read_text())
        self.assertEqual(run("isolation-off", cwd=self.root)[0], 0)
        self.assertFalse((self.root / ".bykai" / "test-isolation.json").exists())

    def test_plan_without_json_block_fails(self):
        self.plan.write_text(self.plan.read_text().replace("```json", "```text"))
        text = self.plan.read_text()
        start = text.index("## Test isolation")
        self.plan.write_text(text[:start] + "## Test isolation\nnone\n\n" + text[text.index("## Implementation steps"):])
        self.assertEqual(run("isolation-on", str(self.plan), cwd=self.root)[0], 1)


class Edits(ToolTest):
    def test_approve_keeps_crlf_and_adds_approved_by(self):
        self.plan.write_bytes(self.plan.read_bytes().replace(b"status: approved", b"status: draft  # draft | approved")
                              .replace(b"\n", b"\r\n"))
        code, out = run("approve", str(self.plan), "--by", "auto (RUN-20260101-0900)", cwd=self.root)
        self.assertEqual(code, 0, out)
        raw = self.plan.read_bytes()
        self.assertNotIn(b"\n", raw.replace(b"\r\n", b""), "mixed line endings")
        self.assertIn(b"status: approved  # draft | approved\r\napproved_by: auto (RUN-20260101-0900)\r\n", raw)

    def test_approve_keeps_lf(self):
        run("approve", str(self.plan), "--by", "human", cwd=self.root)
        self.assertNotIn(b"\r", self.plan.read_bytes())

    def test_add_low_appends_rows_and_drops_none(self):
        notes = self.task_dir / "implementation-notes.md"
        notes.write_text((REFS / "schemas" / "implementation-notes.md").read_text())
        for i in (1, 2):
            code, out = run("add-low", str(notes), "--id", f"CR-0{i}", "--source", "code-review",
                            "--location", "login.ts:login", "--issue", "naming | style", cwd=self.root)
            self.assertEqual(code, 0, out)
        text = notes.read_text()
        self.assertIn("| CR-01 | code-review | login.ts:login | naming \\| style |  |", text)
        self.assertLess(text.index("CR-01"), text.index("CR-02"))
        self.assertLess(text.index("CR-02"), text.index("## Unresolved findings"))

    def test_run_log_numbers_rows(self):
        report = self.root / "docs" / "runs" / "RUN-20260101-0900-x.md"
        report.parent.mkdir()
        report.write_text((REFS / "schemas" / "run-report.md").read_text())
        code, out = run("run-log", str(report), "--stage", "plan", "--target", "TASK-001", "--result",
                        "approved (auto)", "--model", "opus (deep)", "--time", "09:30", cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("| 2 | 09:30 | plan | TASK-001 | opus (deep) | approved (auto) |  |", report.read_text())


class TestRuns(ToolTest):
    def test_record_and_reuse_until_code_changes(self):
        self.init_git()
        notes = self.task_dir / "implementation-notes.md"
        notes.write_text((REFS / "schemas" / "implementation-notes.md").read_text())
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "docs")
        code, out = run("test-run", "record", "--result", "passed", "--command", "npm test",
                        "--summary", "120 passed", "--notes", str(notes), cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("| full | npm test | passed (120 passed) |", notes.read_text())
        self.assertEqual(run("test-run", "check", cwd=self.root)[0], 0)

        (self.root / "docs" / "extra.md").write_text("doc change\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "docs only")
        code, out = run("test-run", "check", cwd=self.root)
        self.assertEqual(code, 0, out)

        (self.root / "src" / "a.ts").write_text("export const a = 2;\n")
        code, out = run("test-run", "check", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("src/a.ts", out)

    def test_failed_or_missing_run_is_not_reusable(self):
        self.init_git()
        self.assertEqual(run("test-run", "check", cwd=self.root)[0], 1)
        run("test-run", "record", "--result", "failed", "--command", "npm test", cwd=self.root)
        self.assertEqual(run("test-run", "check", cwd=self.root)[0], 1)

    def test_run_with_uncommitted_code_is_not_reusable(self):
        self.init_git()
        (self.root / "src" / "a.ts").write_text("export const a = 3;\n")
        run("test-run", "record", "--result", "passed", "--command", "npm test", cwd=self.root)
        code, out = run("test-run", "check", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("uncommitted", out)


class ContextPack(ToolTest):
    def test_red_pack_has_requirements_data_and_contracts_but_no_approach(self):
        code, out = run("context-pack", "TASK-001", "--for", "red", cwd=self.root)
        self.assertEqual(code, 0, out)
        text = (self.root / ".bykai" / "context" / "TASK-001-red.md").read_text()
        for needle in ("**AC-002.3**", "BR-001", "NFR-001", "### Account", "AP-01", "## Plan — Contracts",
                       "## Plan — Test isolation"):
            self.assertIn(needle, text)
        for forbidden in ("## Plan — Approach", "Implementation steps", "Files to change", "## Plan — Project standards"):
            self.assertNotIn(forbidden, text)

    def test_full_pack_adds_standards_and_dod(self):
        run("context-pack", "TASK-001", cwd=self.root)
        text = (self.root / ".bykai" / "context" / "TASK-001-full.md").read_text()
        self.assertIn("## Plan — Project standards", text)
        self.assertIn("## Plan — Definition of Done", text)

    def test_unknown_task_fails(self):
        self.assertEqual(run("context-pack", "TASK-999", cwd=self.root)[0], 1)


if __name__ == "__main__":
    unittest.main()
