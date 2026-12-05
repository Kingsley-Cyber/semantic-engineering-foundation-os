"""Public recovery of real snapshot anchors and mapped plan history."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class RecoverySurfaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.git("init", "-q")
        self.cli("init")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def cli(self, command):
        proc = subprocess.run([sys.executable, str(REPO / "sef"), command, "--repo", str(self.root)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout

    def test_latest_snapshot_survives_missing_local_capture_and_unborn_head(self):
        self.assertIn("Recovery snapshot: none recorded", self.cli("resume"))
        first = json.loads(self.cli("checkpoint"))
        source = self.root / "component.txt"
        source.write_text("captured implementation\n")
        latest = json.loads(self.cli("checkpoint"))
        capture = json.loads(Path(latest["capture"]).read_text())
        self.assertEqual(capture["snapshot"]["ref"], latest["snapshot"]["ref"])
        self.assertEqual(capture["snapshot"]["commit"], latest["snapshot"]["commit"])
        self.assertIsNone(capture["head"])
        self.assertEqual(self.git("show", latest["snapshot"]["ref"] + ":component.txt"), source.read_bytes())
        shutil.rmtree(self.root / ".sef/local")
        source.write_text("work after checkpoint\n")
        before = (self.git("status", "--porcelain"), self.git("for-each-ref"), source.read_bytes())
        for command in ("resume", "preflight"):
            output = self.cli(command)
            self.assertIn(latest["snapshot"]["ref"] + " " + latest["snapshot"]["commit"], output)
            self.assertNotIn(first["snapshot"]["ref"], output)
            self.assertIn("independent of HEAD; compare with current sources", output)
        self.assertEqual(before, (self.git("status", "--porcelain"), self.git("for-each-ref"), source.read_bytes()))
        self.assertFalse((self.root / ".git/index").exists())
        self.assertFalse((self.root / ".sef/local").exists())

    def test_custom_mappings_expose_current_and_prior_records_without_rewriting(self):
        manifest = self.root / "foundation.toml"
        manifest.write_text(manifest.read_text().replace(
            'plan = ["development/PLANS.md", "development/active"]', 'plan = ["work/current.md", "work/active"]'
        ).replace('changes = ["openspec/changes"]', 'changes = ["work/proposals"]'))
        current = "# Plan\nplan_version: 7\n## Reconciliation\nIntegrate after the parser check, before export.\n"
        prior = "# Plan\nplan_version: 6\nPrior acceptance and unfinished work.\n"
        records = {"work/current.md": current, "work/active/export.md": "# Export\nKeep pending review.\n",
                   "work/proposals/parser-extension/previous-plan.md": prior}
        for name, content in records.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        before = {name: (self.root / name).read_bytes() for name in records}
        output = self.cli("resume")
        self.assertIn("plan: work/current.md, work/active", output)
        self.assertIn("changes: work/proposals", output)
        for name, content in records.items():
            self.assertIn(name, output)
            self.assertIn(content, output)
        self.assertIn("historical, not current authority", output)
        self.assertEqual(before, {name: (self.root / name).read_bytes() for name in records})


if __name__ == "__main__":
    unittest.main()
