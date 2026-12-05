"""Public proposal contract with real OpenSpec and CRG; authored integration scenario."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "sef"


class ChangeCLI(unittest.TestCase):
    def test_capture_impact_preservation_and_rejections(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            files = {
                "foundation.toml": 'version = 1\n[roles]\nstate = "state.md"\nplan = ["plan.md"]\n',
                "state.md": "## Next action\nFinish the current slice.\n",
                "plan.md": "plan_version: 1\nPreserve independent work.\n",
                "request.txt": "Add an optional label.\r\nKeep the old interface.\r\n",
                "schema.py": "class Record:\n    pass\n",
                "consumer.py": "from schema import Record\ndef load():\n    return Record()\n",
                "independent.py": "def version():\n    return 'original'\n",
                "openspec/config.yaml": "schema: spec-driven\n",
                ".gitignore": ".sef/local/\n",
            }
            for name, content in files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content.encode())

            def run(*args, success=True):
                proc = subprocess.run([sys.executable, str(CLI), *args, "--repo", str(root)],
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode == 0, success, proc.stdout + proc.stderr)
                return proc

            def proposal(name, plan="plan.md"):
                return ("change", "propose", name, "--source", "request.txt", "--plan", plan,
                        "--target", "schema.py", "--classification", "compatible extension",
                        "--delta", "Add an optional label", "--compatibility", "Existing callers remain valid",
                        "--urgency", "Next checkpoint")

            run("index")
            self.assertIn("plan role", run(*proposal("bad-plan", "state.md"), success=False).stderr)
            self.assertFalse((root / "openspec/changes/bad-plan").exists())
            result = json.loads(run(*proposal("optional-label")).stdout)
            self.assertEqual(result["status"], "proposed")
            self.assertEqual(result["action"], "integrate at the next checkpoint")
            created = root / result["path"]
            receipt = json.loads((created / "impact.json").read_text())
            self.assertEqual((created / "source.txt").read_bytes(), files["request.txt"].encode())
            self.assertEqual((created / "previous-plan.md").read_bytes(), files["plan.md"].encode())
            self.assertEqual(receipt["source"]["sha256"], hashlib.sha256(files["request.txt"].encode()).hexdigest())
            self.assertEqual(receipt["plan"]["sha256"], hashlib.sha256(files["plan.md"].encode()).hexdigest())
            self.assertEqual(receipt["openspec"]["exit"], 0)
            self.assertTrue((created / ".openspec.yaml").is_file())
            self.assertFalse((created / "INCOMPLETE").exists())
            self.assertEqual({row["node"]["id"] for row in receipt["impact"]["F:schema.py"]},
                             {"F:consumer.py"})
            saved = {p.name: p.read_bytes() for p in created.iterdir()}
            self.assertIn("already exists", run(*proposal("optional-label"), success=False).stderr)
            self.assertEqual({p.name: p.read_bytes() for p in created.iterdir()}, saved)
            self.assertIn("stale", run(*proposal("another-label"), success=False).stderr)
            self.assertFalse((root / "openspec/changes/another-label").exists())
            for name, content in files.items():
                self.assertEqual((root / name).read_bytes(), content.encode(), name)


if __name__ == "__main__":
    unittest.main()
