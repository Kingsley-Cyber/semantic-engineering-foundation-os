"""EP-03 public generation contracts; real Copier, files and Git."""
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BaselineCLI(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def cli(self, command, *args, ok=True):
        result = subprocess.run([sys.executable, str(ROOT / "sef"), command, "--repo", str(self.root), *args],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        return target

    def manifest(self):
        return tomllib.loads((self.root / "foundation.toml").read_text())

    def test_full_baseline_and_real_knowledge_validation(self):
        self.cli("init", "--modules", "governance,development_harness,knowledge_engineering,verification")
        self.cli("check")
        self.assertIn("Record the owner's task and authorized next action.", self.cli("resume"))
        doc = self.manifest()
        self.assertEqual(__import__("yaml").safe_load((self.root / ".copier-answers.yml").read_text())["baseline_version"],
                         (ROOT / "baseline/BASELINE_VERSION").read_text().strip())
        self.assertNotIn("version", doc["foundation"])
        for path in ("AGENTS.md", "CLAUDE.md", "README.md", "GOALS.md", "ARCHITECTURE.md",
                     "governance/ACCEPTANCE_CRITERIA.md", "governance/REWARD_HACKING_CONTRACT.md",
                     "governance/AUTHORITY.md", "governance/CHECKLIST.md", "development/PLANS.md",
                     "development/DECISIONS.md", "development/TRACEABILITY.md", "development/FAILURES.md",
                     "development/BLOCKERS.md", "development/evidence/README.md", "openspec/config.yaml",
                     ".copier-answers.yml"):
            self.assertTrue((self.root / path).is_file(), path)
        skills = ("repository-bootstrap", "architecture-planning", "knowledge-integration", "implementation",
                  "verification", "session-recovery", "architecture-review", "compatibility-review", "baseline-upgrade")
        for skill in skills:
            generated = self.root / ".agents/skills" / skill / "SKILL.md"
            self.assertEqual(generated.read_bytes(), (ROOT / "skills" / skill / "SKILL.md").read_bytes())
            self.assertEqual(generated.resolve(), (self.root / ".claude/skills" / skill / "SKILL.md").resolve())
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        result = subprocess.run([sys.executable, str(ROOT / "scripts/validate_okf.py"), str(self.root / "knowledge")],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_modules_are_independent_and_report_actual_selection(self):
        owners = {"governance": "governance/AUTHORITY.md", "development_harness": "openspec/config.yaml",
                  "knowledge_engineering": "knowledge/index.md", "verification": "development/TRACEABILITY.md"}
        for selected in ("none", *owners):
            with self.subTest(selected=selected), tempfile.TemporaryDirectory() as directory:
                self.root = Path(directory)
                subprocess.run(["git", "init", "-q", directory], check=True)
                self.cli("init", "--modules", selected)
                self.cli("check")
                self.assertEqual(self.manifest()["foundation"]["adopted_modules"], [] if selected == "none" else [selected])
                for module, path in owners.items():
                    self.assertEqual((self.root / path).exists(), module == selected, path)

    def test_owner_files_roles_and_overrides_survive_repeat(self):
        owner = {"GOALS.md": "Owner purpose\n", "SOURCE_AUTHORITY.md": "Owner sources\n",
                 "ACCEPTANCE_CRITERIA.md": "Owner acceptance\n", "CHECKLIST.md": "Owner checklist\n",
                 "README.md": "Owner readme\n", "context/SESSION_STATE.md": "## Next action\nInspect the parser.\n",
                 ".agents/skills/implementation/SKILL.md": "Owner custom procedure\n"}
        for path, content in owner.items():
            self.write(path, content)
        self.cli("init", "--role", "authority=SOURCE_AUTHORITY.md", "--role", "authority=ACCEPTANCE_CRITERIA.md",
                 "--override", "domain_specific_architecture")
        doc = self.manifest()
        self.assertEqual(doc["roles"]["state"], "context/SESSION_STATE.md")
        self.assertEqual(doc["roles"]["authority"], ["SOURCE_AUTHORITY.md", "ACCEPTANCE_CRITERIA.md"])
        self.assertEqual(doc["roles"]["checklist"], ["CHECKLIST.md"])
        for path in ("governance/AUTHORITY.md", "governance/ACCEPTANCE_CRITERIA.md", "governance/CHECKLIST.md"):
            self.assertFalse((self.root / path).exists())
        self.assertIn("domain_specific_architecture", doc["foundation"]["project_overrides"])
        self.assertIn("README.md", doc["foundation"]["project_overrides"])
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.cli("init")
        after = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)
        for path, content in owner.items():
            self.assertEqual((self.root / path).read_text(), content)
        self.assertIn("Inspect the parser.", self.cli("resume"))
        self.assertIn("reviewed migration", self.cli("init", "--modules", "none", ok=False))

    def test_preflight_conflicts_leave_owner_content_untouched(self):
        self.write(".claude/skills/custom/SKILL.md", "Existing authority\n")
        self.assertIn("Conflicting .claude/skills", self.cli("init", ok=False))
        self.assertFalse((self.root / "foundation.toml").exists())
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.assertEqual((self.root / ".claude/skills/custom/SKILL.md").read_text(), "Existing authority\n")

    def test_rejects_invalid_modules_and_escaping_targets(self):
        self.cli("init", "--modules", "unknown", ok=False)
        self.assertFalse((self.root / "foundation.toml").exists())
        outside = self.root.parent / (self.root.name + "-ignore")
        outside.write_text("owner\n")
        self.addCleanup(outside.unlink)
        (self.root / ".gitignore").symlink_to(outside)
        self.cli("init", ok=False)
        self.assertEqual(outside.read_text(), "owner\n")
        self.assertFalse((self.root / "foundation.toml").exists())


if __name__ == "__main__":
    unittest.main()
