"""Check CLI recovery at journal creation and removal boundaries."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]


class JournalRecoveryTests(unittest.TestCase):
    def run_cli(self, home, *args, code=0):
        proc = subprocess.run([sys.executable, str(REPO / "install.py"), "--home", str(home), *args],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)

    def test_incomplete_journal_creation_and_empty_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            home = Path(root)
            state = home / ".sef-install"
            (state / "backups").mkdir(parents=True)
            (state / "state.json.tmp").write_text('{"interrupted":')
            self.run_cli(home, "--dry-run")
            self.assertEqual((state / "state.json.tmp").read_text(), '{"interrupted":')
            self.run_cli(home)
            self.run_cli(home, "--uninstall")
            self.assertEqual(list(home.iterdir()), [])
            state.mkdir()
            self.run_cli(home, "--uninstall")
            self.assertTrue(home.is_dir())
            self.assertEqual(list(home.iterdir()), [])

    def test_missing_journal_preserves_backups(self):
        with tempfile.TemporaryDirectory() as root:
            home = Path(root)
            backup = home / ".sef-install/backups/0"
            backup.parent.mkdir(parents=True)
            backup.write_text("original must survive")
            self.run_cli(home, "--uninstall", code=1)
            self.run_cli(home, code=1)
            self.assertEqual(backup.read_text(), "original must survive")

    def test_removal_resumes_after_backup_directory_was_removed(self):
        with tempfile.TemporaryDirectory() as root:
            home = Path(root)
            self.run_cli(home)
            state = home / ".sef-install"
            record = json.loads((state / "state.json").read_text())
            # Reproduce the persisted filesystem at the final uninstall cleanup boundary.
            for entry in record["entries"]:
                (home / entry["path"]).unlink()
            for directory in reversed(record["created_dirs"]):
                (home / directory).rmdir()
            (state / "backups").rmdir()
            record["operation"] = "uninstall"
            (state / "state.json").write_text(json.dumps(record))
            self.run_cli(home, "--uninstall")
            self.assertEqual(list(home.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
