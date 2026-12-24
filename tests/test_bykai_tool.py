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
        self.assertIn("| 2 | 09:30 | plan | TASK-001 | opus (deep) |  |  | approved (auto) |  |", report.read_text())

    def test_run_log_tokens_duration_and_stats(self):
        report = self.root / "docs" / "runs" / "RUN-20260101-0900-x.md"
        report.parent.mkdir()
        report.write_text((REFS / "schemas" / "run-report.md").read_text())
        for stage, tok, dur in (("implementation", "72205", "35570"), ("review", "40.5k", "2m 5s"),
                                ("implementation", "10,000", "1:00")):
            code, out = run("run-log", str(report), "--stage", stage, "--target", "TASK-001", "--result", "ok",
                            "--tokens", tok, "--duration", dur, "--time", "10:00", cwd=self.root)
            self.assertEqual(code, 0, out)
        self.assertIn("| implementation | TASK-001 |  | 72205 | 36s | ok |", report.read_text())
        code, out = run("stats", str(report), cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("| implementation | 2 | 82205 | 1m 36s |", out)
        self.assertIn("| TASK-001 | 3 | 122705 | 3m 41s |", out)
        self.assertIn("Total: 4 stage(s), 170905 tokens", out)  # template row: 48200 tokens, 3m 12s
        self.assertEqual(run("run-log", str(report), "--stage", "x", "--target", "y", "--result", "z",
                             "--tokens", "lots", cwd=self.root)[0], 1)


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


DOD_PASSED = """---
type: dod-report
task: TASK-001
plan: docs/tasks/TASK-001-account-lockout/plan.md
result: passed
date: 2026-01-02
---

# DoD report TASK-001

## Result
PASSED.

## Command results
| Command | Result | Notes |
|---------|--------|-------|
| unit tests | ok | 12 |

## Acceptance criteria coverage
| AC | Test(s) | Status |
|----|---------|--------|
| AC-001.1 | login.test.ts | ok |

## Review status
| Review | Rounds | Verdict | Open MEDIUM/HIGH |
|--------|--------|---------|------------------|
| code | 1 | approved | 0 |

## General DoD
- [x] tests green

## Task DoD
- [x] lockout works

## Findings
None

## Required actions
None
"""

INDEX = """# Tasks

| ID | Title | SPEC | Status | Size | Depends on |
|----|-------|------|--------|------|------------|
| [TASK-001](TASK-001-account-lockout/task.md) | Account lockout | SPEC-001 | in-progress | M | — |
| TASK-002 | Other | SPEC-001 | todo | S | TASK-001 |
"""


class Deliver(ToolTest):
    def prepare(self, dod=DOD_PASSED):
        self.init_git()
        notes = self.task_dir / "implementation-notes.md"
        notes.write_text((REFS / "schemas" / "implementation-notes.md").read_text())
        if dod:
            (self.task_dir / "dod-report.md").write_text(dod)
        (self.root / "docs" / "tasks" / "README.md").write_text(INDEX)
        (self.root / "docs" / "runs").mkdir()
        run_report = (REFS / "schemas" / "run-report.md").read_text()
        (self.root / "docs" / "runs" / "RUN-20260101-0900-spec-001.md").write_text(run_report)
        (self.task_dir / "review-code.md").write_text("---\ntype: review\nverdict: approved\nround: 2\n---\n")
        return notes

    def test_refuses_without_passed_dod(self):
        self.prepare(dod=DOD_PASSED.replace("result: passed", "result: failed"))
        code, out = run("deliver", "TASK-001", "--summary", "done", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("not 'passed'", out)
        self.assertNotRegex((self.task_dir / "task.md").read_text(), r"(?m)^status: done")

    def test_closes_task_notes_index_and_run_report(self):
        notes = self.prepare()
        code, out = run("deliver", "TASK-001", "--summary", "Lockout after 5 attempts",
                        "--run", "RUN-20260101-0900-spec-001", cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertRegex((self.task_dir / "task.md").read_text(), r"(?m)^status: done")
        text = notes.read_text()
        self.assertRegex(text, r"(?m)^status: final")
        self.assertNotIn("<", text.split("---", 2)[2])  # no template placeholders left
        self.assertIn("Lockout after 5 attempts", text)
        self.assertIn("## Unresolved findings\n\nNone", text)
        index = (self.root / "docs" / "tasks" / "README.md").read_text()
        self.assertIn("| SPEC-001 | done | M |", index)
        self.assertIn("| TASK-002 | Other | SPEC-001 | todo |", index)
        report = (self.root / "docs" / "runs" / "RUN-20260101-0900-spec-001.md").read_text()
        self.assertIn("| TASK-001 | Login with account lockout after failed attempts | done | approved (r2) / n/a | passed |", report)
        self.assertRegex(report, r"\| 2 \| \d\d:\d\d \| delivery \| TASK-001 \|")
        self.assertIn("files to commit:", out)
        self.assertIn("docs/tasks/README.md", out)
        self.assertIn("dod-report.md", out)

    def test_refuses_crlf_in_changed_files(self):
        self.prepare()
        (self.root / "src" / "a.ts").write_bytes(b"export const a = 2;\r\n")
        code, out = run("deliver", "TASK-001", "--summary", "x", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("lf-check --fix", out)


class ResolveFinding(ToolTest):
    def test_moves_entry_to_decisions_with_commit(self):
        self.init_git()
        sha = subprocess.run(["git", "rev-parse", "--short=12", "HEAD"], cwd=self.root,
                             capture_output=True, text=True).stdout.strip()
        notes = self.task_dir / "implementation-notes.md"
        text = (REFS / "schemas" / "implementation-notes.md").read_text()
        text = text.replace("## Follow-up proposals",
                            "- SR-02 MEDIUM src/auth/login.ts: timing leak on unknown email\n"
                            "- CR-04 MEDIUM src/auth/route.ts: missing 423 mapping\n\n## Follow-up proposals")
        notes.write_text(text)
        code, out = run("resolve-finding", str(notes), "--text-match", "timing leak", "--by", "HEAD", cwd=self.root)
        self.assertEqual(code, 0, out)
        text = notes.read_text()
        decisions = text.split("## Decisions")[1].split("## Test runs")[0]
        self.assertIn(f"timing leak on unknown email — fixed in `{sha}`", decisions)
        unresolved = text.split("## Unresolved findings")[1]
        self.assertNotIn("timing leak", unresolved)
        self.assertIn("CR-04", unresolved)
        code, _ = run("resolve-finding", str(notes), "--text-match", "MEDIUM", "--by", "HEAD", cwd=self.root)
        self.assertEqual(code, 0)  # only CR-04 left, so the match is unique
        self.assertIn("## Unresolved findings\n\nNone", notes.read_text())

    def test_ambiguous_or_unknown_commit_fails(self):
        self.init_git()
        notes = self.task_dir / "implementation-notes.md"
        text = (REFS / "schemas" / "implementation-notes.md").read_text().replace(
            "## Follow-up proposals", "- A MEDIUM x\n- B MEDIUM y\n\n## Follow-up proposals")
        notes.write_text(text)
        self.assertIn("matches 2", run("resolve-finding", str(notes), "--text-match", "MEDIUM",
                                       "--by", "HEAD", cwd=self.root)[1])
        self.assertIn("not a commit", run("resolve-finding", str(notes), "--text-match", "A MEDIUM",
                                          "--by", "deadbeef", cwd=self.root)[1])


class FullRun(ToolTest):
    def configure(self, lines):
        (self.root / "AGENTS.md").write_text("# AGENTS\n\n## bykai configuration\n" + "\n".join(lines) + "\n")

    def setUp(self):
        super().setUp()
        self.init_git()
        self.py = sys.executable.replace("\\", "/")

    def test_runs_sides_and_records(self):
        self.configure([f"- test_commands.full_app: {self.py} -c pass && {self.py} -c \"print('lint ok')\"",
                        f"- test_commands.full_sql: {self.py} -c pass"])
        notes = self.task_dir / "implementation-notes.md"
        notes.write_text((REFS / "schemas" / "implementation-notes.md").read_text())
        code, out = run("full-run", "--side", "both", "--notes", str(notes), cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("full run passed", out)
        self.assertIn("app#1 passed, app#2 passed, sql#1 passed", notes.read_text())
        self.assertEqual(run("test-run", "check", cwd=self.root)[0], 0)  # only AGENTS.md (docs) is uncommitted
        rec = json.loads((self.root / ".bykai" / "last-full-run.json").read_text())
        self.assertEqual(rec["result"], "passed")

    def test_timeout_in_unchanged_file_is_rerun(self):
        script = self.root / "fake_runner.py"
        script.write_text("import sys\nprint('FAIL tests/slow.test.ts')\nprint('Error: Test timed out in 5000ms')\n"
                          "sys.exit(1)\n")
        self.configure([f"- test_commands.full_app: {self.py} fake_runner.py",
                        f"- test_commands.rerun: {self.py} -c \"import sys; print(sys.argv)\" {{files}}"])
        git(self.root, "add", "-A"); git(self.root, "commit", "-qm", "runner")
        code, out = run("full-run", "--side", "app", "--base", "HEAD", cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertIn("passed after timeout rerun", out)
        self.assertIn("timeout rerun (app): tests/slow.test.ts", out)

    def test_failure_in_changed_file_is_not_rerun(self):
        script = self.root / "fake_runner.py"
        script.write_text("import sys\nprint('FAIL src/a.ts')\nprint('timed out')\nsys.exit(1)\n")
        self.configure([f"- test_commands.full_app: {self.py} fake_runner.py",
                        f"- test_commands.rerun: {self.py} -c pass {{files}}"])
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True).stdout.strip()
        (self.root / "src" / "a.ts").write_text("export const a = 3;\n")
        git(self.root, "add", "-A"); git(self.root, "commit", "-qm", "change a")
        code, out = run("full-run", "--base", base, cwd=self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("failing (app): src/a.ts", out)
        self.assertEqual(json.loads((self.root / ".bykai" / "last-full-run.json").read_text())["result"], "failed")

    def test_no_commands_configured(self):
        code, out = run("full-run", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("test_commands.full_", out)


class LfCheck(ToolTest):
    def test_detects_and_fixes_worktree_and_staged(self):
        self.init_git()
        (self.root / "src" / "b.ts").write_bytes(b"a\r\nb\r\n")
        (self.root / "logo.png").write_bytes(b"\x89PNG\0\r\n")
        code, out = run("lf-check", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("src/b.ts", out)
        self.assertNotIn("logo.png", out)
        git(self.root, "add", "src/b.ts")
        code, out = run("lf-check", "--staged", "--fix", cwd=self.root)
        self.assertEqual(code, 0, out)
        self.assertEqual((self.root / "src" / "b.ts").read_bytes(), b"a\nb\n")
        staged = subprocess.run(["git", "show", ":src/b.ts"], cwd=self.root, capture_output=True).stdout
        self.assertEqual(staged, b"a\nb\n")
        self.assertEqual(run("lf-check", cwd=self.root)[0], 0)

    def test_respects_gitattributes_crlf(self):
        self.init_git()
        (self.root / ".gitattributes").write_text("*.bat text eol=crlf\n")
        (self.root / "run.bat").write_bytes(b"echo 1\r\n")
        self.assertEqual(run("lf-check", "run.bat", cwd=self.root)[0], 0)


class PlanDrift(ToolTest):
    def test_reports_changed_planned_files_and_contract_symbols(self):
        self.init_git()
        for rel in ("src/auth/application/ports.ts", "src/auth/application/login.ts"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text("export interface Clock { now(): Date }\n")
        git(self.root, "add", "-A"); git(self.root, "commit", "-qm", "plan written")
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True).stdout.strip()
        clean_out = run("plan-drift", "TASK-001", "--since", base, cwd=self.root)[1]
        self.assertNotIn("changed since", clean_out)
        self.assertNotIn("contract symbol", clean_out)
        (self.root / "src/auth/application/ports.ts").write_text("export interface Clock { nowUtc(): Date }\n")
        git(self.root, "commit", "-qam", "dependency changed the port")
        code, out = run("plan-drift", "TASK-001", "--since", base, cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("src/auth/application/ports.ts: changed since", out)
        self.assertIn("contract symbol `Clock`", out)

    def test_needs_a_baseline(self):
        self.init_git()
        new_dir = self.root / "docs" / "tasks" / "TASK-009-prefetched"
        new_dir.mkdir()
        (new_dir / "plan.md").write_text(self.plan.read_text().replace("TASK-001", "TASK-009"))  # untracked
        code, out = run("plan-drift", "TASK-009", cwd=self.root)
        self.assertEqual(code, 1)
        self.assertIn("--since", out)
        (new_dir / "plan.md").write_text(self.plan.read_text().replace("task: TASK-001", "task: TASK-009\nbase_commit: HEAD"))
        self.assertNotIn("no baseline", run("plan-drift", "TASK-009", cwd=self.root)[1])
