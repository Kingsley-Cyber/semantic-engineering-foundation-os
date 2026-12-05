"""Exercise the acceptance guard through its CLI and real Git revisions."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().with_name("check_accepted_rows.py")
HEADER = "| ID | Date | Status | Decision | Owner words | Notes |\n|---|---|---|---|---|---|\n"
ACCEPTED = "| D-001 | 2026-12-04 | accepted | First decision | Owner | Original note |\n"
ASSISTANT = "| D-002 | 2026-12-04 | assistant | Second decision | Assistant | Draft |\n"


class CheckAcceptedRowsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        self.git("init")

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=EP00 Test", "-c", "user.email=ep00@test.invalid", *args],
            cwd=str(self.repo), check=True, capture_output=True, text=True,
        ).stdout.strip()

    def commit_text(self, text, path="development/DECISIONS.md"):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self.git("add", path)
        self.git("commit", "-m", "Decision revision")
        return self.git("rev-parse", "HEAD")

    def run_guard(self, base, head, path=None):
        args = [sys.executable, str(SCRIPT), "--base", base, "--head", head]
        if path is not None:
            args.extend(["--path", path])
        return subprocess.run(args, cwd=str(self.repo), capture_output=True, text=True)

    def test_added_accepted_row_is_reported(self):
        base = self.commit_text(HEADER)
        head = self.commit_text(HEADER + ACCEPTED)
        result = self.run_guard(base, head)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, ACCEPTED)

    def test_added_assistant_row_is_not_reported(self):
        base = self.commit_text(HEADER + ACCEPTED)
        head = self.commit_text(HEADER + ACCEPTED + ASSISTANT)
        result = self.run_guard(base, head)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_existing_accepted_notes_change_is_not_reported(self):
        base = self.commit_text(HEADER + ACCEPTED)
        head = self.commit_text(HEADER + ACCEPTED.replace("Original note", "Revised note"))
        result = self.run_guard(base, head)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_file_without_table_exits_zero_and_custom_path_works(self):
        base = self.commit_text("No decisions yet.\n", "notes.md")
        head = self.commit_text("Still no decisions.\n", "notes.md")
        result = self.run_guard(base, head, "notes.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_assistant_changed_to_accepted_is_reported(self):
        base = self.commit_text(HEADER + ASSISTANT)
        promoted = ASSISTANT.replace("| assistant |", "| accepted |")
        head = self.commit_text(HEADER + promoted)
        result = self.run_guard(base, head)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, promoted)

    def test_invalid_revision_does_not_report_success(self):
        head = self.commit_text(HEADER + ACCEPTED)
        result = self.run_guard("missing-revision", head)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr)


if __name__ == "__main__":
    unittest.main()
