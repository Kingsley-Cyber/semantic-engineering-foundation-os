"""EP-02 structural validation and real Git recovery acceptance."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q")
        self.cli("init")

    def git(self, *args, **kwargs):
        env = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@localhost",
                   GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@localhost")
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, env=env, **kwargs).stdout

    def cli(self, command, *args, ok=True):
        p = subprocess.run([sys.executable, str(REPO / "sef"), command, "--repo", str(self.root), *args],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode == 0, ok, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def test_snapshot_restores_worktree_and_preserves_index(self):
        tracked = self.root / "tracked.txt"
        tracked.write_text("original\n")
        self.git("add", ".")
        self.git("commit", "-qm", "baseline")
        tracked.write_text("staged\n")
        self.git("add", "tracked.txt")
        tracked.write_text("unstaged\n")
        (self.root / "new.txt").write_text("untracked\n")
        (self.root / ".gitignore").write_text("/.sef/local/\nsecret.txt\n")
        (self.root / "secret.txt").write_text("excluded\n")
        index = self.root / ".git/index"
        before = (index.read_bytes(), self.git("rev-parse", "HEAD"), self.git("for-each-ref", "refs/heads/"))
        snap = json.loads(self.cli("snapshot"))
        self.assertEqual(before, (index.read_bytes(), self.git("rev-parse", "HEAD"), self.git("for-each-ref", "refs/heads/")))
        self.assertEqual(self.git("show", snap["ref"] + ":tracked.txt"), b"unstaged\n")
        self.assertEqual(self.git("show", ":tracked.txt"), b"staged\n")
        self.assertIn({"path": "secret.txt", "reason": "gitignore"}, snap["excluded"])
        self.assertNotIn(b"secret.txt", self.git("ls-tree", "-r", "--name-only", snap["ref"]))
        target = self.root / ".sef/local/restored"
        target.mkdir()
        env = dict(os.environ, GIT_INDEX_FILE=str(self.root / ".sef/local/restore-index"))
        for args in (["read-tree", snap["ref"]], ["checkout-index", "--all", "--prefix", str(target) + os.sep]):
            subprocess.run(["git", "-C", str(self.root), *args], env=env, check=True, capture_output=True)
        self.assertEqual((target / "tracked.txt").read_text(), "unstaged\n")
        self.assertEqual((target / "new.txt").read_text(), "untracked\n")
        self.assertEqual(tracked.read_text(), "unstaged\n")
        self.assertEqual(before[0], index.read_bytes())

    def test_retention_large_exclusion_and_unborn_head(self):
        large = self.root / "large.bin"
        # Sparse file exceeds Git's documented default without allocating its contents.
        with large.open("wb") as f:
            f.truncate(512 * 1024 * 1024 + 1)
        first = json.loads(self.cli("snapshot"))
        self.assertIsNone(first["head"])
        self.assertIn("large.bin", [x["path"] for x in first["excluded"]])
        large.unlink()
        for _ in range(20):
            self.cli("snapshot")
        refs = self.git("for-each-ref", "--format=%(refname)", "refs/sef/snapshots/").decode().splitlines()
        self.assertEqual(len(refs), 20)
        self.assertNotIn(first["ref"], refs)
        self.assertFalse((self.root / ".git/index").exists())

    def test_checkpoint_captures_prompts_and_reports_partial_failure(self):
        transcript = self.root / ".sef/local/input.jsonl"
        transcript.parent.mkdir(parents=True, exist_ok=True)
        transcript.write_text(json.dumps({"type": "user", "message": {"content": "Inspect this project."}}) + "\n")
        result = json.loads(self.cli("checkpoint", "--transcript", str(transcript)))
        self.assertEqual(result["user_prompts"], ["Inspect this project."])
        self.assertEqual(result["status"], "complete")
        self.assertTrue(Path(result["capture"]).is_file())
        self.assertTrue(self.git("show", result["snapshot"]["ref"] + ":development/SESSION_STATE.md"))
        result = self.cli("checkpoint", "--transcript", str(transcript.parent / "missing.jsonl"), ok=False)
        self.assertIn("Checkpoint incomplete", result)
        captures = sorted(transcript.parent.glob("capture-*.json"))
        self.assertEqual(json.loads(captures[-1].read_text())["status"], "incomplete")

    def test_missing_sections_and_false_verified_rows_fail(self):
        self.cli("check")
        manifest = self.root / "foundation.toml"
        if "traceability" not in __import__("tomllib").loads(manifest.read_text())["roles"]: manifest.write_text(manifest.read_text() + 'traceability = ["development/TRACEABILITY.md"]\n')
        trace = self.root / "development/TRACEABILITY.md"
        trace.write_text("| REQ | Implemented by (paths) | Contracts | Evidence | Status |\n|---|---|---|---|---|\n| R1 | `missing.py` | | | VERIFIED |\n")
        output = self.cli("check", ok=False)
        self.assertIn("VERIFIED row has no evidence", output)
        self.assertIn("missing.py", output)
        trace.write_text("| REQ | Implemented by (paths) | Contracts | Evidence | Status |\n|---|---|---|---|---|\n| R1 | `development/SESSION_STATE.md` | | `absent.txt` | VERIFIED |\n")
        self.assertIn("absent.txt", self.cli("check", ok=False))
        state = self.root / "development/SESSION_STATE.md"
        state.write_text("## Next action\n<!-- nothing -->\n")
        self.assertIn("missing or empty section Next action", self.cli("check", ok=False))

    def test_readme_tree_uses_existing_generator(self):
        from scripts.update_tree import build_tree
        readme = self.root / "README.md"
        readme.touch()
        readme.write_text("<!-- REPO_TREE_START -->\n" + build_tree(self.root) + "\n<!-- REPO_TREE_END -->\n")
        self.cli("check")
        (self.root / "new.txt").touch()
        self.assertIn("stale repository tree", self.cli("check", ok=False))


if __name__ == "__main__":
    unittest.main()
