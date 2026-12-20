"""PR 1 cleanup: CLI dependencies, live policy loading and self-hosting."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
CLI = REPO / "sef"


class CleanupTests(unittest.TestCase):
    def test_sef_script_declares_pyyaml(self):
        text = CLI.read_text(encoding="utf-8")
        self.assertIn("dependencies", text)
        self.assertIn("pyyaml", text)

    def test_missing_yaml_is_a_clean_sef_error(self):
        script = r"""
import sys
class BlockYaml:
    def find_spec(self, name, path, target=None):
        if name == "yaml" or name.startswith("yaml."):
            raise ModuleNotFoundError("No module named 'yaml'")
        return None
sys.meta_path.insert(0, BlockYaml())
sys.modules.pop("yaml", None)
from kernel.sef import main
raise SystemExit(main())
"""
        proc = subprocess.run(
            [sys.executable, "-c", script, "index", "--repo", str(REPO)],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(proc.stderr.startswith("sef:"), proc.stderr)
        self.assertIn("PyYAML", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("Traceback", proc.stdout)

    def test_self_hosted_resume_and_check(self):
        self.assertTrue((REPO / "foundation.toml").is_file())
        resume = subprocess.run(
            [sys.executable, str(CLI), "resume", "--repo", str(REPO)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(resume.returncode, 0, resume.stdout + resume.stderr)
        self.assertIn("Next action (development/SESSION_STATE.md):", resume.stdout)
        check = subprocess.run(
            [sys.executable, str(CLI), "check", "--repo", str(REPO)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertIn("OK: structural checks passed", check.stdout)

    def test_policy_card_change_alters_stop_threshold_without_python_edit(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        for rel in (
            "kernel/sef.py",
            "kernel/graph.py",
            "PLAN.md",
            "skills/okf-authoring/SKILL.md",
            "skills/kr-modeling/SKILL.md",
        ):
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / rel, dest)
        for card in (REPO / "knowledge/_canon").glob("*.md"):
            dest = root / "knowledge/_canon" / card.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(card, dest)
        (root / "knowledge/index.md").write_text(
            '---\ntype: Index\ntitle: Seed\ndescription: Seed\nokf_version: "0.3"\n'
            "status: stable\ngenerated: false\nverified: true\n---\n# Seed\n",
            encoding="utf-8",
        )
        (root / "knowledge/log.md").write_text(
            "---\ntype: Log\ntitle: Log\ndescription: History\nstatus: draft\n"
            "generated: false\nverified: false\n---\n# Log\n",
            encoding="utf-8",
        )
        (root / "state.md").write_text("## Next action\nWatch the stop threshold.\n", encoding="utf-8")
        (root / "foundation.toml").write_text(
            'version = 1\n[roles]\nstate = "state.md"\nknowledge = ["knowledge"]\n',
            encoding="utf-8",
        )
        policy = root / "knowledge/_canon/continuity-thresholds.md"
        policy.write_text(policy.read_text(encoding="utf-8").replace("stop_changed_files: 3", "stop_changed_files: 5"), encoding="utf-8")
        # Rewrite state last so setup files are not newer than the state write.
        (root / "state.md").write_text("## Next action\nWatch the stop threshold.\n", encoding="utf-8")
        python_before = (root / "kernel/sef.py").read_bytes()

        def hook(event, **fields):
            payload = dict(cwd=str(root), hook_event_name=event, session_id="policy-test", **fields)
            proc = subprocess.run(
                [sys.executable, str(REPO / "kernel/hooks/continuity.py"), "--host", "claude"],
                input=json.dumps(payload),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            return json.loads(proc.stdout)

        hook("SessionStart")
        for name in ("a", "b", "c"):
            (root / name).write_text("change\n", encoding="utf-8")
        self.assertEqual(hook("Stop"), {})
        for name in ("d", "e"):
            (root / name).write_text("change\n", encoding="utf-8")
        blocked = hook("Stop")
        self.assertEqual(blocked.get("decision"), "block")
        self.assertEqual((root / "kernel/sef.py").read_bytes(), python_before)
        self.assertIn("stop_changed_files: 5", policy.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
