"""Public CLI acceptance for EP-02. No mocked filesystem or Git boundary."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "sef"


class KernelCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def cli(self, command, *args, ok=True):
        p = subprocess.run([sys.executable, str(CLI), command, "--repo", str(self.root), *args],
                           capture_output=True, text=True)
        if ok:
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        else:
            self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_default_recovery_and_alias(self):
        self.cli("init")
        state = self.root / "development/SESSION_STATE.md"
        state.write_text(state.read_text().replace("Record the owner's task and authorized next action.", "Inspect the amber parser."))
        for command in ("resume", "preflight"):
            output = self.cli(command)
            self.assertIn("Next action (development/SESSION_STATE.md):\nInspect the amber parser.", output)
            self.assertIn("Role pointers:", output)
            self.assertIn("State age:", output)

    def test_repeat_preserves_existing_content(self):
        self.write(".gitignore", "private/\n")
        self.write("context/SESSION_STATE.md", "## Next action\nRead the owner decision.\n")
        log = self.write(".claude/logs/today.md", "Existing journal\n")
        before = log.read_bytes()
        self.cli("init")
        self.assertIn('state = "context/SESSION_STATE.md"', (self.root / "foundation.toml").read_text())
        watched = [self.root / "foundation.toml", self.root / ".gitignore", self.root / "context/SESSION_STATE.md", log]
        contents = [p.read_bytes() for p in watched]
        self.cli("init")
        self.assertEqual(contents, [p.read_bytes() for p in watched])
        self.assertEqual(before, log.read_bytes())
        self.assertFalse((self.root / "development/SESSION_STATE.md").exists())
        self.assertIn("Read the owner decision.", self.cli("resume"))

    def test_conflicts_require_explicit_mapping(self):
        paths = [self.write(p, f"## Next action\nUse {p}\n") for p in
                 ("context/SESSION_STATE.md", "development/SESSION_STATE.md")]
        before = [p.read_bytes() for p in paths]
        self.assertIn("Conflicting", self.cli("init", ok=False))
        self.assertFalse((self.root / "foundation.toml").exists())
        self.cli("init", "--state", "context/SESSION_STATE.md")
        self.assertEqual(before, [p.read_bytes() for p in paths])
        self.assertIn("Use context/SESSION_STATE.md", self.cli("resume"))

    def test_escape_and_symlink_rejected(self):
        self.cli("init", "--state", "../outside.md", ok=False)
        (self.root / "escape").symlink_to(self.root.parent, target_is_directory=True)
        self.cli("init", "--state", "escape/outside.md", ok=False)
        self.assertFalse((self.root / "foundation.toml").exists())

    def test_control_is_preserved(self):
        path = self.write(".control/state.json", '{"task":"owned elsewhere"}\n')
        before = path.read_bytes()
        result = self.cli("init")
        self.assertIn("harness handoff", result)
        self.assertIn("harness checkpoint", result)
        self.assertFalse((self.root / "foundation.toml").exists())
        self.assertEqual(before, path.read_bytes())

    def test_polymath_and_cpcs_keep_existing_state(self):
        report = self.write("CONTINUITY-REPORT.md", "## Next action\nContinue the report task.\n")
        original = report.read_bytes()
        self.cli("init")
        self.assertIn('state = "CONTINUITY-REPORT.md"', (self.root / "foundation.toml").read_text())
        self.assertEqual(original, report.read_bytes())
        self.assertIn("Continue the report task.", self.cli("resume"))

    def test_missing_action_is_failure(self):
        self.write("context/SESSION_STATE.md", "## Next action\n<!-- empty -->\n")
        self.cli("init")
        self.assertIn("Missing or empty Next action", self.cli("resume", ok=False))


if __name__ == "__main__":
    unittest.main()
