"""Graph compatibility with the baseline's internal directory aliases."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "sef"


class DirectoryAlias(unittest.TestCase):
    def test_link_identity_canonical_sources_and_escape_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            (root / ".gitignore").write_text(".sef/local/\n")
            canonical = root / ".agents/skills"
            canonical.mkdir(parents=True)
            (canonical / "SKILL.md").write_text("Canonical instructions\n")
            (root / ".claude").mkdir()
            alias = root / ".claude/skills"
            alias.symlink_to("../.agents/skills")

            def run(*args, ok=True):
                result = subprocess.run([sys.executable, str(CLI), *args, "--repo", str(root)],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
                return result

            run("index")
            link = json.loads(run("explain", ".claude/skills").stdout)["node"]
            self.assertEqual(link["kind"], "Data")
            self.assertEqual(link["source_hash"], hashlib.sha256(b"../.agents/skills").hexdigest())
            self.assertEqual(json.loads(run("explain", ".agents/skills/SKILL.md").stdout)["node"]["path"],
                             ".agents/skills/SKILL.md")
            database = (root / ".sef/local/graph.sqlite").read_bytes()
            alias.unlink()
            alias.symlink_to("../.agents")
            self.assertFalse(json.loads(run("overview", ok=False).stdout)["fresh"])
            alias.unlink()
            alias.symlink_to(root.parent)
            self.assertIn("escapes project", run("index", ok=False).stderr)
            self.assertEqual((root / ".sef/local/graph.sqlite").read_bytes(), database)
            alias.unlink()
            alias.symlink_to("../.agents/skills/SKILL.md")
            self.assertIn("source is a symlink", run("index", ok=False).stderr)


if __name__ == "__main__":
    unittest.main()
