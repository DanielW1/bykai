"""Spójność wtyczki: frontmatter komponentów i odwołania między nimi."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
AGENTS = {p.stem for p in (ROOT / "agents").glob("*.md")}
COMMANDS = {p.stem for p in (ROOT / "commands").glob("*.md")}


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path}: brak frontmattera"
    return m.group(1), text[m.end():]


class Structure(unittest.TestCase):
    def test_manifests_are_valid_json(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        self.assertEqual(plugin["name"], "bykai")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        json.loads((ROOT / "hooks" / "hooks.json").read_text())

    def test_skill_names_match_directories(self):
        for name in SKILLS:
            fm, _ = frontmatter(ROOT / "skills" / name / "SKILL.md")
            with self.subTest(skill=name):
                self.assertIn(f"name: {name}\n", fm + "\n")
                self.assertRegex(fm, r"description: .{80,}")

    def test_agents_reference_existing_skills(self):
        for name in AGENTS:
            fm, _ = frontmatter(ROOT / "agents" / f"{name}.md")
            with self.subTest(agent=name):
                self.assertIn(f"name: {name}\n", fm + "\n")
                listed = re.findall(r"^\s+-\s+([\w-]+)\s*$", fm, re.M)
                self.assertTrue(listed, "agent powinien wstępnie ładować skille")
                self.assertLessEqual(set(listed), SKILLS)

    def test_commands_reference_existing_agents_skills_and_commands(self):
        for name in COMMANDS:
            fm, body = frontmatter(ROOT / "commands" / f"{name}.md")
            with self.subTest(command=name):
                self.assertIn("description:", fm)
                for agent in re.findall(r"agent\w*\s+`([\w-]+)`", body):
                    self.assertIn(agent, AGENTS)
                for skill in re.findall(r"`bykai:([\w-]+)`", body):
                    self.assertIn(skill, SKILLS)
                for cmd in re.findall(r"/bykai:([\w-]+)", body):
                    self.assertIn(cmd, COMMANDS)

    def test_skills_reference_existing_commands_and_files(self):
        for name in SKILLS:
            skill_dir = ROOT / "skills" / name
            _, body = frontmatter(skill_dir / "SKILL.md")
            with self.subTest(skill=name):
                for cmd in re.findall(r"/bykai:([\w-]+)", body):
                    self.assertIn(cmd, COMMANDS)
                prose = re.sub(r"```.*?```", "", body, flags=re.S)  # przykłady w blokach kodu pomijamy
                for link in re.findall(r"\]\(([^)#]+)\)", prose):
                    target = (link.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT))
                              if "${CLAUDE_PLUGIN_ROOT}" in link else skill_dir / link)
                    self.assertTrue(Path(target).exists(), f"martwy link: {link}")


if __name__ == "__main__":
    unittest.main()
