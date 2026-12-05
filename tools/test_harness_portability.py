"""Prove relocated harness paths using the installed CLI and hook entrypoints."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]


class PortabilityTests(unittest.TestCase):
    def test_relocated_installed_validator_hooks_and_resources(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary).resolve()
            checkout, home, project = base / "relocated checkout", base / "home", base / "project"
            checkout.mkdir()
            project.mkdir()
            for name in ("skills", "agents", "scripts", "kernel", "global", "prompts", "architecture"):
                shutil.copytree(REPO / name, checkout / name, ignore=shutil.ignore_patterns("__pycache__"))
            (checkout / "development").mkdir()
            shutil.copy2(REPO / "install.py", checkout / "install.py")
            shutil.copy2(REPO / "development/harness-inventory.json", checkout / "development/harness-inventory.json")
            # A controlled scratch home and executable search path exclude live GPU/account tooling.
            env = os.environ.copy()
            for key in ("CLAUDE_PROJECT_DIR", "CLAUDE_KR_ROOT", "PYTHONPATH", "CLAUDE_KR_STRICT_SESSION"):
                env.pop(key, None)
            env.update(HOME=str(home), PATH=os.defpath, PYTHONDONTWRITEBYTECODE="1")

            def run(script, *args, payload=None, code=0):
                proc = subprocess.run([sys.executable, str(script), *args], cwd=project, env=env,
                                      input=json.dumps(payload) if payload is not None else None,
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
                return proc.stdout

            run(checkout / "install.py", "--home", str(home))
            manifest = json.loads((checkout / "development/harness-inventory.json").read_text())
            for binding in manifest["bindings"]:
                self.assertEqual((home / binding["home_path"]).resolve(), checkout / binding["destination"])
            for entry in manifest["files"]:
                self.assertEqual((checkout / entry["destination"]).read_bytes(), (REPO / entry["destination"]).read_bytes())
            validator = home / ".claude/scripts/validate_okf.py"
            for bundle in ("prompts", "architecture"):
                self.assertIn("Result: PASS", run(validator, str(checkout / bundle)))
            shutil.copytree(checkout / "prompts", project / "knowledge")
            payload = {"cwd": str(project)}
            start = run(home / ".claude/hooks/session_start.py", payload=payload)
            context = json.loads(start)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("OKF: PASS", context)
            self.assertIn("Wrote graph snapshot:", context)
            snapshots = list((project / ".claude/graph").glob("*/graph.json"))
            self.assertTrue(snapshots)
            self.assertTrue(json.loads(snapshots[0].read_text())["nodes"])
            stop = home / ".claude/hooks/stop_gate.py"
            self.assertEqual(run(stop, payload=payload), "")
            # Invalid scratch input must still be rejected by the unchanged validator and copied hook.
            (project / "knowledge/broken.md").write_text("---\ntype: Note\nstatus: invalid\n---\ninvalid status\n")
            self.assertIn("Result: FAIL", run(validator, str(project / "knowledge"), code=1))
            rejection = json.loads(run(stop, payload=payload))
            self.assertEqual(rejection["decision"], "block")
            self.assertIn("broken.md", rejection["reason"])
            self.assertNotIn("failed to run", rejection["reason"])
            run(checkout / "install.py", "--home", str(home), "--uninstall")
            self.assertFalse(home.exists())


if __name__ == "__main__":
    unittest.main()
