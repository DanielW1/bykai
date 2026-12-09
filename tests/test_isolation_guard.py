"""Tests for the test isolation hook (hooks/test_isolation_guard.py), invoked the way Claude Code runs it."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "test_isolation_guard.py"
CONFIG = {
    "task": "TASK-001",
    "deny": ["src/auth/**"],
    "allow": ["src/auth/application/ports.ts", "src/auth/**/*.types.ts"],
}


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".bykai").mkdir()
        (self.root / ".bykai" / "test-isolation.json").write_text(json.dumps(CONFIG))

    def tearDown(self):
        self.tmp.cleanup()

    def run_hook(self, tool, tool_input, agent="bykai:contract-test-writer", cwd=None):
        payload = {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd or self.root)}
        if agent is not None:
            payload["agent_type"] = agent
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        proc = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload),
                              capture_output=True, text=True, env=env)
        return proc.returncode, proc.stderr

    def test_read_of_implementation_is_blocked(self):
        code, err = self.run_hook("Read", {"file_path": str(self.root / "src/auth/domain/lockout.ts")})
        self.assertEqual(code, 2)
        self.assertIn("TASK-001", err)

    def test_read_of_allowed_contract_passes(self):
        self.assertEqual(self.run_hook("Read", {"file_path": str(self.root / "src/auth/application/ports.ts")})[0], 0)
        self.assertEqual(self.run_hook("Read", {"file_path": "src/auth/domain/account.types.ts"})[0], 0)

    def test_read_outside_deny_passes(self):
        self.assertEqual(self.run_hook("Read", {"file_path": str(self.root / "docs/specs/SPEC-001.md")})[0], 0)
        self.assertEqual(self.run_hook("Read", {"file_path": "/etc/hosts"})[0], 0)

    def test_other_agents_and_main_thread_unaffected(self):
        path = {"file_path": str(self.root / "src/auth/domain/lockout.ts")}
        self.assertEqual(self.run_hook("Read", path, agent="bykai:implementer")[0], 0)
        self.assertEqual(self.run_hook("Read", path, agent=None)[0], 0)

    def test_e2e_writer_is_restricted_too(self):
        path = {"file_path": str(self.root / "src/auth/domain/lockout.ts")}
        self.assertEqual(self.run_hook("Read", path, agent="e2e-test-writer")[0], 2)

    def test_grep_over_whole_repo_blocked_but_tests_dir_allowed(self):
        self.assertEqual(self.run_hook("Grep", {"pattern": "login"})[0], 2)
        self.assertEqual(self.run_hook("Grep", {"pattern": "login", "path": "src"})[0], 2)
        self.assertEqual(self.run_hook("Grep", {"pattern": "login", "path": "tests"})[0], 0)

    def test_bash_reading_implementation_blocked(self):
        self.assertEqual(self.run_hook("Bash", {"command": "cat src/auth/domain/lockout.ts"})[0], 2)
        self.assertEqual(self.run_hook("Bash", {"command": "git show HEAD~1"})[0], 2)
        self.assertEqual(self.run_hook("Bash", {"command": "npx vitest run tests/unit/auth"})[0], 0)

    def test_relative_paths_resolved_from_subdirectory(self):
        sub = self.root / "src"
        sub.mkdir()
        code, _ = self.run_hook("Read", {"file_path": "auth/domain/x.ts"}, cwd=sub)
        self.assertEqual(code, 2)

    def test_no_marker_means_no_restrictions(self):
        (self.root / ".bykai" / "test-isolation.json").unlink()
        self.assertEqual(self.run_hook("Read", {"file_path": str(self.root / "src/auth/domain/x.ts")})[0], 0)


LAUNCHER = HOOK.parent / "run_python.sh"

@unittest.skipUnless(shutil.which("sh"), "requires a POSIX shell")
class LauncherTest(unittest.TestCase):
    """hooks/run_python.sh: interpreter discovery and fail-closed behaviour without Python."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "project"
        (self.root / ".bykai").mkdir(parents=True)
        (self.root / ".bykai" / "test-isolation.json").write_text(json.dumps(CONFIG))
        self.bin = Path(self.tmp.name) / "bin"
        self.bin.mkdir()
        for tool in ("sh", "cat", "dirname", "grep"):
            (self.bin / tool).symlink_to(shutil.which(tool))

    def tearDown(self):
        self.tmp.cleanup()

    def fake(self, name, body):
        path = self.bin / name
        path.write_text("#!" + shutil.which("sh") + "\n" + body + "\n")
        path.chmod(0o755)

    def run_launcher(self, payload):
        payload = {"cwd": str(self.root), **payload}
        env = {"PATH": str(self.bin), "CLAUDE_PROJECT_DIR": str(self.root)}
        proc = subprocess.run([str(self.bin / "sh"), str(LAUNCHER), str(HOOK)], input=json.dumps(payload),
                              capture_output=True, text=True, env=env, cwd=self.root)
        return proc.returncode, proc.stderr

    def read(self, rel, agent="bykai:contract-test-writer"):
        return {"tool_name": "Read", "tool_input": {"file_path": str(self.root / rel)}, "agent_type": agent}

    def test_store_alias_is_skipped_and_python_is_used(self):
        self.fake("python3", "echo 'Python was not found; run without arguments to install from the Microsoft Store' >&2; exit 9009")
        self.fake("python", f'exec "{sys.executable}" "$@"')
        self.assertEqual(self.run_launcher(self.read("src/auth/domain/x.ts"))[0], 2)
        self.assertEqual(self.run_launcher(self.read("src/auth/application/ports.ts"))[0], 0)

    def test_python2_is_skipped_and_py_launcher_is_used(self):
        self.fake("python", "exit 1")
        self.fake("py", f'[ "$1" = "-3" ] && shift; exec "{sys.executable}" "$@"')
        self.assertEqual(self.run_launcher(self.read("src/auth/domain/x.ts"))[0], 2)

    def test_no_python_refuses_isolated_agent_while_isolation_is_active(self):
        code, err = self.run_launcher(self.read("README.md"))
        self.assertEqual(code, 2)
        self.assertIn("no Python", err)

    def test_no_python_allows_other_agents_and_inactive_isolation(self):
        self.assertEqual(self.run_launcher(self.read("src/auth/domain/x.ts", agent=None))[0], 0)
        (self.root / ".bykai" / "test-isolation.json").unlink()
        self.assertEqual(self.run_launcher(self.read("src/auth/domain/x.ts"))[0], 0)

    def test_hooks_json_uses_the_launcher(self):
        hooks = json.loads((HOOK.parent / "hooks.json").read_text())
        command = hooks["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        self.assertIn("run_python.sh", command)
        self.assertIn("test_isolation_guard.py", command)


if __name__ == "__main__":
    unittest.main()
