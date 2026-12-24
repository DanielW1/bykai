"""Plugin consistency: component frontmatter and cross-references."""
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
    assert m, f"{path}: missing frontmatter"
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
                self.assertTrue(listed, "an agent should preload skills")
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
                prose = re.sub(r"```.*?```", "", body, flags=re.S)  # skip examples inside code blocks
                for link in re.findall(r"\]\(([^)#]+)\)", prose):
                    target = (link.replace("${CLAUDE_PLUGIN_ROOT}", str(ROOT))
                              if "${CLAUDE_PLUGIN_ROOT}" in link else skill_dir / link)
                    self.assertTrue(Path(target).exists(), f"dead link: {link}")


if __name__ == "__main__":
    unittest.main()


class ModelRouting(unittest.TestCase):
    """Every agent has exactly one tier and floor in the model-routing table; no model names in process rules."""
    TIERS = ["light", "standard", "deep"]

    def setUp(self):
        text = (ROOT / "skills" / "model-routing" / "SKILL.md").read_text(encoding="utf-8")
        table = text.split("## 2. Role → tier", 1)[1].split("\n## ", 1)[0]
        self.rows = {m.group(1): (m.group(2), m.group(3))
                     for m in re.finditer(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*(\w+)\s*\|\s*(\w+)\s*\|", table, re.M)}

    def test_every_agent_has_a_tier(self):
        self.assertEqual(set(self.rows), AGENTS)

    def test_tiers_and_floors_are_valid(self):
        for agent, (tier, floor) in self.rows.items():
            self.assertIn(tier, self.TIERS, agent)
            self.assertIn(floor, self.TIERS, agent)
            self.assertLessEqual(self.TIERS.index(floor), self.TIERS.index(tier), agent)

    def test_agents_do_not_pin_a_model(self):
        for path in (ROOT / "agents").glob("*.md"):
            fm, _ = frontmatter(path)
            self.assertIn("model: inherit", fm, f"{path.name}: routing is done by the orchestrator, keep model: inherit")


class ContextBudget(unittest.TestCase):
    """Guards for the token-lean layout: what agents preload and that moved content stays reachable."""

    def test_every_agent_preloads_the_process_core(self):
        # codebase-analyst works outside the process artifacts (free-form analysis of foreign code)
        for path in (p for p in (ROOT / "agents").glob("*.md") if p.stem != "codebase-analyst"):
            fm, _ = frontmatter(path)
            with self.subTest(agent=path.stem):
                self.assertRegex(fm, r"(?m)^\s+-\s+delivery-process\s*$")

    def test_plugin_root_paths_exist(self):
        files = [*ROOT.glob("skills/**/*.md"), *ROOT.glob("agents/*.md"), *ROOT.glob("commands/*.md")]
        for path in files:
            for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+[\w/])", path.read_text(encoding="utf-8")):
                with self.subTest(file=str(path.relative_to(ROOT)), ref=ref):
                    self.assertTrue((ROOT / ref).exists(), f"missing: {ref}")

    def test_relative_links_in_references_resolve(self):
        for path in ROOT.glob("skills/*/references/**/*.md"):
            rel = path.relative_to(ROOT).as_posix()
            if "/schemas/" in rel or "/examples/" in rel or "template" in path.name:
                continue  # templates and examples link to files of the target project
            prose = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\]\(([^)#:]+)\)", prose):
                with self.subTest(file=str(path.relative_to(ROOT)), link=link):
                    self.assertTrue((path.parent / link).exists(), f"dead link: {link}")

    def test_core_skills_stay_small(self):
        """The skills preloaded by most agents must stay lean (chars; ~4 chars per token)."""
        for name, limit in (("delivery-process", 8000), ("testing-strategy", 9000)):
            with self.subTest(skill=name):
                self.assertLess(len((ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")), limit)

    def test_orchestrator_skills_stay_small(self):
        """The canonical task flow and the pipeline are read by the main thread for every task."""
        for name, limit in (("tdd-implementation", 9000), ("delivery-pipeline", 10500)):
            with self.subTest(skill=name):
                self.assertLess(len((ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")), limit)

    def test_agent_context_budget(self):
        """Agent body + preloaded skills, loaded on every call, stay under ~8.5k tokens (34000 chars)."""
        sizes = {p.parent.name: len(p.read_text(encoding="utf-8")) for p in (ROOT / "skills").glob("*/SKILL.md")}
        for agent in (ROOT / "agents").glob("*.md"):
            text = agent.read_text(encoding="utf-8")
            m = re.search(r"skills:\n((?:\s+- .+\n)+)", text)
            preload = re.findall(r"- (\S+)", m.group(1)) if m else []
            with self.subTest(agent=agent.stem):
                self.assertLess(len(text) + sum(sizes.get(s, 0) for s in preload), 34000)
