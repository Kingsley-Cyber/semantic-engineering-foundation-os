"""D-019 replay through the public recorder and graph check."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from tools.test_sef_graph import make_fixture

TOOL = Path(__file__).resolve().parent / "sef_graph.py"


class ReplayTests(unittest.TestCase):
    def test_recorded_exit_is_replayed_and_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as d:
            root = make_fixture(Path(d))
            (root / "subject.txt").write_text("subject\n")
            (root / "check_sample.py").write_text('import unittest\nfrom pathlib import Path\nclass Check(unittest.TestCase):\n    def test_external_state(self):\n        self.assertTrue(Path("ready").exists())\n')
            ready = root / "ready"
            ready.touch()
            def run(*args):
                return subprocess.run([sys.executable, str(TOOL), "--root", str(root), *args], capture_output=True, text=True)
            p = run("evidence", "run", "--id", "EV-replay", "--cmd", f"{sys.executable} -m unittest check_sample", "--subject", "subject.txt", "check_sample.py", "--validates", "C-a", "--replay")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("exit 0", p.stdout)
            p = run("check")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("observed=0", p.stdout)
            ready.unlink()
            p = run("check")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("evidence exit changed (0 -> 1)", p.stdout)


if __name__ == "__main__":
    unittest.main()
