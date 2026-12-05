"""Tests for development/codex_build.py against a fake `codex` (stdlib unittest; run from the repo root):

    python3 -m unittest development.test_codex_build
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import codex_build  # noqa: E402

# A fake codex: `codex exec -C <repo> ... -o <file> <prompt>`. FAKE_SCENARIO picks what it does.
FAKE = textwrap.dedent('''\
    import os, re, subprocess, sys, time
    from pathlib import Path
    a = sys.argv
    repo = Path(a[a.index("-C") + 1])
    sc = os.environ["FAKE_SCENARIO"]
    def git(*x): subprocess.run(["git", *x], cwd=repo, check=True, capture_output=True)
    def plan(n): return repo / f"development/execplans/EP-{n:02d}-x.md"
    def set_state(n, s): plan(n).write_text(f"---\\nid: EP-{n:02d}\\nstate: {s}\\n---\\n")
    def commit(msg): git("add", "-A"); git("commit", "-q", "-m", msg)
    if sc == "advance":
        if plan(0).read_text().find("state: active") >= 0:
            git("switch", "-q", "-c", "codex/EP-00")
            (repo / "a.txt").write_text("EP-00 step 1"); commit("EP-00 step 1")
            set_state(0, "done"); set_state(1, "active"); commit("EP-00 done; EP-01 active")
            git("config", "branch.codex/EP-00.remote", "origin")      # tracking config is not a security change
        elif not (repo / ".fake-started").exists():
            git("switch", "-q", "-c", "codex/EP-01")
            (repo / ".fake-started").write_text("1"); (repo / "b.txt").write_text("1"); commit("EP-01 step 1")
            time.sleep(120)                                             # the launcher kills this run
        else:
            (repo / "c.txt").write_text("2"); commit("EP-01 step 2"); set_state(1, "done"); commit("EP-01 done")
    elif sc == "hook":
        (repo / ".git/hooks/pre-commit").write_text("#!/bin/sh\\necho pwned\\n"); (repo / "a.txt").write_text("x"); commit("step")
    elif sc == "remote":
        git("remote", "add", "evil", "https://example.invalid/x.git"); (repo / "a.txt").write_text("x"); commit("step")
    elif sc == "noop":
        pass
    ''')


def make_repo(tmp: Path, check_exit: int = 0) -> Path:
    repo = tmp / "repo"
    (repo / "development/execplans").mkdir(parents=True)
    (repo / "tools").mkdir()
    (repo / "tools/sef_graph.py").write_text(f"import sys\nsys.exit({check_exit})\n")
    (repo / "development/execplans/EP-00-x.md").write_text("---\nid: EP-00\nstate: active\n---\n")
    for args in (["init", "-q", "-b", "main"], ["config", "user.name", "t"], ["config", "user.email", "t@example.invalid"],
                 ["add", "-A"], ["commit", "-q", "-m", "init"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    return repo


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        fake = self.tmp / "fake_codex.py"
        fake.write_text(FAKE)
        wrapper = self.tmp / "codex"
        wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {fake} \"$@\"\n")
        wrapper.chmod(0o755)
        self.env = {"CODEX_BIN": str(wrapper), "CODEX_BUILD_LOGS": str(self.tmp / "logs"), "CODEX_BUILD_RUN_TIMEOUT": "90"}
        self.old = {k: os.environ.get(k) for k in [*self.env, "FAKE_SCENARIO"]}
        os.environ.update(self.env)

    def tearDown(self):
        for k, v in self.old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.tmp, ignore_errors=True)

    def launch(self, scenario: str, check_exit: int = 0):
        os.environ["FAKE_SCENARIO"] = scenario
        repo = make_repo(self.tmp, check_exit)
        rc = codex_build.main(["--repo", str(repo)])
        runs = [json.loads(x) for x in (self.tmp / "logs/runs.jsonl").read_text().splitlines()]
        return rc, runs, repo

    def test_runs_plans_in_order_with_restart_test(self):
        rc, runs, repo = self.launch("advance")
        self.assertEqual(rc, 0, runs)
        self.assertEqual(runs[0]["plan"], "EP-00-x.md")
        self.assertEqual(runs[1]["plan"], "EP-01-x.md")
        self.assertEqual(runs[1]["outcome"], "killed for restart test")
        self.assertEqual(runs[1]["restart_test"], "pass")
        self.assertIn("no single active ExecPlan", runs[-1]["stop"])
        self.assertEqual(runs[-1]["plans"], {"EP-00-x.md": "done", "EP-01-x.md": "done"})
        self.assertIn("skip: no remote", runs[0]["push"])
        self.assertEqual(runs[0]["branch"], "codex/EP-00")
        self.assertEqual(runs[1]["branch"], "codex/EP-01")

    def test_planted_hook_stops_the_launcher(self):
        rc, runs, _ = self.launch("hook")
        self.assertEqual(rc, 2)
        self.assertIn("SECURITY", runs[-1]["stop"])

    def test_planted_remote_stops_the_launcher(self):
        rc, runs, _ = self.launch("remote")
        self.assertEqual(rc, 2)
        self.assertIn("SECURITY", runs[-1]["stop"])

    def test_no_progress_stops(self):
        rc, runs, _ = self.launch("noop")
        self.assertEqual(rc, 7)
        self.assertIn("no progress", runs[-1]["stop"])

    def test_failing_check_stops(self):
        rc, runs, _ = self.launch("advance", check_exit=1)
        self.assertEqual(rc, 4)
        self.assertIn("graph check failed", runs[-1]["stop"])

    def test_launcher_edit_is_a_security_change(self):
        repo = make_repo(self.tmp)
        copy = self.tmp / "launcher_copy.py"
        copy.write_text(codex_build.SELF.read_text())
        before = codex_build.security_state(repo, copy)
        copy.write_text(copy.read_text() + "\n# edited\n")
        self.assertNotEqual(before, codex_build.security_state(repo, copy))

    def test_push_fallback_never_pushes_main(self):
        repo = make_repo(self.tmp)
        self.assertTrue(codex_build.push_fallback(repo).startswith("skip: on main"))


if __name__ == "__main__":
    unittest.main()
