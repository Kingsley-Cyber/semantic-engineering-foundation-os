"""Grow the harness hub (I-081, D-049): status, add, sync, save and installs that link new bindings.

Each test captures and copies a small live harness into a temporary checkout with the P1 tools, then drives the
hub commands through their public CLIs on a temporary home."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
# Commits in a scratch repository must not read the user's git configuration (signing, hooks, identity).
GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_AUTHOR_NAME": "hub test", "GIT_AUTHOR_EMAIL": "hub@example.invalid",
           "GIT_COMMITTER_NAME": "hub test", "GIT_COMMITTER_EMAIL": "hub@example.invalid"}
# Stands in for tools/sef_graph.py: compile writes a file that changes with the skills; check exits as told.
GRAPH_STUB = """import os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
if sys.argv[1] == "compile":
    out = root / "architecture/graph/graph.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    skills = sorted(p for p in (root / "skills").rglob("*") if p.is_file())
    out.write_text("".join(p.relative_to(root).as_posix() + ":" + p.read_text() for p in skills))
sys.exit(int(os.environ.get("STUB_CHECK_EXIT", "0")) if sys.argv[1] == "check" else 0)
"""


def write(path, text, permissions=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(permissions)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def snapshot(root):
    result = {}
    for parent, dirs, files in os.walk(root):
        for name in dirs + files:
            path = Path(parent) / name
            key = path.relative_to(root).as_posix()
            if path.is_symlink():
                result[key] = ("link", os.readlink(path))
            elif path.is_dir():
                result[key] = ("dir", stat.S_IMODE(path.stat().st_mode))
            else:
                result[key] = ("file", stat.S_IMODE(path.stat().st_mode), path.read_bytes())
    return result


def load(path):
    spec = importlib.util.spec_from_file_location("hub_under_test", str(path))
    module = importlib.util.module_from_spec(spec)
    previous, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


class HubTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.home, self.checkout, self.other = self.base / "home", self.base / "checkout", self.base / "other-repo"
        # A live harness: a skill, a skill link inside the host folders, a skill that another repository owns,
        # and global instructions.
        write(self.home / ".claude/skills/alpha/SKILL.md", "alpha v1\n")
        write(self.home / ".claude/skills/alpha/run.sh", "echo alpha\n", 0o755)
        write(self.home / ".agents/skills/shared/SKILL.md", "shared v1\n")
        (self.home / ".claude/skills/shared").symlink_to(self.home / ".agents/skills/shared")
        write(self.other / "skills/owned/SKILL.md", "owned v1\n")
        (self.home / ".claude/skills/owned").symlink_to(self.other / "skills/owned")
        write(self.home / ".claude/CLAUDE.md", "rules v1\n")
        (self.home / ".codex").mkdir()
        for name in ("install.py", "tools/harness_inventory.py"):
            (self.checkout / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO / name, self.checkout / name)
        (self.checkout / "development").mkdir()
        write(self.checkout / ".gitignore", "__pycache__/\n*.pyc\n")
        self.inventory("capture", "--source-home", str(self.home))
        self.inventory("copy")

    def inventory(self, *args, code=0, env=None):
        proc = subprocess.run([sys.executable, str(self.checkout / "tools/harness_inventory.py"), *args],
                              cwd=self.base, capture_output=True, text=True, env=env)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def install(self, *args, code=0):
        proc = subprocess.run([sys.executable, str(self.checkout / "install.py"), "--home", str(self.home), *args],
                              cwd=self.base, capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return proc.stdout + proc.stderr

    def manifest(self):
        return json.loads((self.checkout / "development/harness-inventory.json").read_text())

    def frozen(self):
        return (self.checkout / "development/harness-inventory.json").read_text(), snapshot(self.checkout)

    def git(self, *args):
        proc = subprocess.run(["git", *args], cwd=self.checkout, capture_output=True, text=True,
                              env={**os.environ, **GIT_ENV})
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc.stdout

    def test_link_into_another_repository_stays_there(self):
        before = snapshot(self.home)
        owned = self.home / ".claude/skills/owned"
        self.assertIn("Skipped {}".format(owned), self.install("--dry-run"))
        self.assertEqual(snapshot(self.home), before)
        self.install()
        self.assertEqual(os.readlink(owned), str(self.other / "skills/owned"))
        for home_path, destination in ((".claude/skills/alpha", "skills/alpha"), (".claude/skills/shared", "skills/shared"),
                                       (".agents/skills/shared", "skills/shared"), (".claude/CLAUDE.md", "global/CLAUDE.md")):
            self.assertEqual(os.readlink(self.home / home_path), str(self.checkout / destination))
        state = json.loads((self.home / ".sef-install/state.json").read_text())
        self.assertNotIn(".claude/skills/owned", [entry["path"] for entry in state["entries"]])
        report = self.inventory("status")
        self.assertIn("external  .claude/skills/owned  links to " + str(self.other / "skills/owned"), report)
        self.assertIn("4 linked, 1 external", report)
        self.install("--uninstall")
        self.assertEqual(snapshot(self.home), before)

    def test_added_item_links_without_an_uninstall(self):
        write(self.home / ".claude/skills/beta/SKILL.md", "beta v1\n")
        write(self.home / ".claude/skills/beta/tool.py", "print('beta')\n", 0o755)
        before = snapshot(self.home)
        self.install()
        beta = self.home / ".claude/skills/beta"
        self.assertFalse(beta.is_symlink())
        self.assertIn("new       .claude/skills/beta", self.inventory("status", code=1))
        self.assertIn("Added .claude/skills/beta -> skills/beta (2 files)", self.inventory("add", str(beta)))
        self.assertEqual((self.checkout / "skills/beta/SKILL.md").read_text(), "beta v1\n")
        self.assertEqual(stat.S_IMODE((self.checkout / "skills/beta/tool.py").stat().st_mode), 0o755)
        # The inventory keeps capture order, and the new records are exactly what capture writes.
        manifest, captured = self.manifest(), load(self.checkout / "tools/harness_inventory.py").capture(self.home)
        self.assertEqual([b["home_path"] for b in manifest["bindings"]], [b["home_path"] for b in captured["bindings"]])
        self.assertEqual([f["destination"] for f in manifest["files"]], [f["destination"] for f in captured["files"]])
        self.assertEqual([f for f in manifest["files"] if f["binding"] == ".claude/skills/beta"],
                         [f for f in captured["files"] if f["binding"] == ".claude/skills/beta"])
        self.install()
        self.assertEqual(os.readlink(beta), str(self.checkout / "skills/beta"))
        self.assertEqual(os.readlink(self.home / ".claude/skills/alpha"), str(self.checkout / "skills/alpha"))
        self.assertIn("5 linked, 1 external", self.inventory("status"))
        self.install("--uninstall")
        self.assertEqual(snapshot(self.home), before)

    def test_add_refuses_what_the_hub_cannot_own(self):
        write(self.home / ".claude/skills/__pycache__/cache.pyc", "cache")
        (self.home / ".claude/skills/foreign").symlink_to(self.other / "skills/owned")
        write(self.home / ".claude/skills/gamma/SKILL.md", "gamma\n")
        write(self.checkout / "skills/gamma/SKILL.md", "an unrecorded copy\n")
        write(self.home / ".claude/notes.md", "notes\n")
        before = self.frozen()
        cases = {
            ".claude/skills/alpha": "Already in the hub",
            ".claude/skills/alpha/SKILL.md": "Add a direct child",
            ".claude/notes.md": "Add a direct child",
            ".claude/skills/absent": "No live item",
            ".claude/skills/__pycache__": "Capture excludes",
            ".claude/skills/foreign": "that repository keeps it",
            ".claude/skills/gamma": "no binding records it",
            "../outside": "Invalid home path",
            str(self.base / "elsewhere"): "is not inside",
        }
        for item, message in cases.items():
            self.assertIn(message, self.inventory("add", item, code=1), item)
        self.assertEqual(self.frozen(), before)

    def test_sync_copies_and_records_newer_live_files(self):
        write(self.home / ".claude/CLAUDE.md", "rules v2\n")
        write(self.home / ".claude/skills/alpha/SKILL.md", "alpha v2\n")
        write(self.home / ".claude/skills/alpha/notes/new.md", "new\n")
        (self.home / ".claude/skills/alpha/run.sh").unlink()
        write(self.other / "skills/owned/SKILL.md", "owned v2\n")
        report = self.inventory("status", code=1)
        self.assertIn("differs   .claude/CLAUDE.md  1 changed: (the file)", report)
        self.assertIn("differs   .claude/skills/alpha  1 live only: notes/new.md; 1 hub only: run.sh; 1 changed: SKILL.md",
                      report)
        out = self.inventory("sync")
        self.assertIn("synced    .claude/skills/alpha: 1 changed, 1 added, 1 removed", out)
        self.assertIn("synced    .claude/CLAUDE.md: 1 changed", out)
        self.assertIn("external  .claude/skills/owned: {} keeps it".format(self.other / "skills/owned"), out)
        self.assertEqual((self.checkout / "global/CLAUDE.md").read_text(), "rules v2\n")
        self.assertEqual((self.checkout / "skills/alpha/notes/new.md").read_text(), "new\n")
        self.assertFalse((self.checkout / "skills/alpha/run.sh").exists())
        self.assertEqual((self.checkout / "skills/owned/SKILL.md").read_text(), "owned v1\n")
        updates = {u["destination"]: (u["previous_sha256"], u["sha256"], u["authority"])
                   for u in self.manifest()["source_updates"]}
        self.assertEqual(updates, {
            "global/CLAUDE.md": (sha("rules v1\n"), sha("rules v2\n"), "D-049"),
            "skills/alpha/SKILL.md": (sha("alpha v1\n"), sha("alpha v2\n"), "D-049"),
            "skills/alpha/notes/new.md": (None, sha("new\n"), "D-049"),
            "skills/alpha/run.sh": (sha("echo alpha\n"), None, "D-049"),
        })
        self.assertIn("PASS", self.inventory("verify-copies"))
        self.assertIn("1 external, 4 same", self.inventory("status"))
        self.assertIn("Nothing to sync.", self.inventory("sync"))

    def test_sync_writes_nothing_when_both_sides_changed(self):
        # An adapted copy: the checkout holds a deliberate edit of the live file it came from.
        manifest = self.manifest()
        manifest["adaptations"] = [{"destination": "skills/alpha/run.sh", "original_sha256": sha("echo alpha\n"),
                                    "sha256": sha("echo adapted\n"), "reason": "test adaptation"}]
        (self.checkout / "development/harness-inventory.json").write_text(json.dumps(manifest, indent=2) + "\n")
        write(self.checkout / "skills/alpha/run.sh", "echo adapted\n", 0o755)
        self.assertIn("same      .claude/skills/alpha", self.inventory("status"))
        write(self.home / ".claude/skills/alpha/run.sh", "echo alpha v2\n", 0o755)
        before = self.frozen()
        self.assertIn("changed after its recorded adaptation", self.inventory("sync", code=1))
        self.assertEqual(self.frozen(), before)
        write(self.home / ".claude/skills/alpha/run.sh", "echo alpha\n", 0o755)
        write(self.home / ".claude/CLAUDE.md", "rules v2\n")
        write(self.checkout / "global/CLAUDE.md", "edited in the hub\n")
        before = self.frozen()
        self.assertIn("changed after its record; merge by hand: global/CLAUDE.md", self.inventory("sync", code=1))
        self.assertEqual(self.frozen(), before)
        write(self.checkout / "global/CLAUDE.md", "rules v1\n")
        write(self.home / ".agents/skills/shared/SKILL.md", "shared v2\n")
        before = self.frozen()
        self.assertIn("Two bindings share skills/shared", self.inventory("sync", code=1))
        self.assertEqual(self.frozen(), before)
        self.assertIn("synced    .claude/CLAUDE.md: 1 changed", self.inventory("sync", ".claude/CLAUDE.md"))
        self.assertIn("Not in the hub: .claude/skills/zeta", self.inventory("sync", ".claude/skills/zeta", code=1))

    def test_status_reports_missing_new_and_external_items(self):
        (self.home / ".claude/CLAUDE.md").unlink()
        write(self.home / ".claude/skills/delta/SKILL.md", "delta\n")
        (self.home / ".claude/skills/foreign").symlink_to(self.other / "skills/owned")
        (self.home / ".claude/skills/broken").symlink_to(self.home / ".claude/skills/gone")
        report = self.inventory("status", code=1)
        self.assertIn("missing   .claude/CLAUDE.md", report)
        self.assertIn("new       .claude/skills/delta  not in the hub: python3 tools/harness_inventory.py add "
                      ".claude/skills/delta", report)
        self.assertIn("external  .claude/skills/foreign  links to {}; not in the hub".format(self.other / "skills/owned"),
                      report)
        self.assertIn("missing   .claude/skills/broken  dangling link; not in the hub", report)
        self.assertIn("Hub checkout: " + str(self.checkout), report)

    def test_save_commits_only_the_harness_after_compile_and_check(self):
        write(self.checkout / "tools/sef_graph.py", GRAPH_STUB)
        env = {**os.environ, **GIT_ENV}
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")
        write(self.checkout / "skills/alpha/SKILL.md", "alpha grown in the hub\n")
        write(self.checkout / "notes.txt", "unrelated\n")
        refused = self.inventory("save", "-m", "Grow alpha", code=1, env=env)
        self.assertIn("Commit or stash these first", refused)
        self.assertIn("notes.txt", refused)
        self.assertFalse((self.checkout / "architecture/graph/graph.json").exists())  # refused before compile
        (self.checkout / "notes.txt").unlink()
        stopped = self.inventory("save", "-m", "Grow alpha", code=1, env={**env, "STUB_CHECK_EXIT": "1"})
        self.assertIn("tools/sef_graph.py check exited 1", stopped)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "1")
        self.inventory("save", "-m", "Grow alpha", env=env)
        self.assertEqual(self.git("rev-list", "--count", "HEAD").strip(), "2")
        self.assertEqual(self.git("log", "-1", "--format=%s").strip(), "Grow alpha")
        self.assertEqual(set(self.git("show", "--name-only", "--format=", "HEAD").split()),
                         {"skills/alpha/SKILL.md", "architecture/graph/graph.json"})
        self.assertEqual(self.git("status", "--porcelain").strip(), "")
        self.assertIn("Nothing to save.", self.inventory("save", "-m", "Again", env=env))
        self.assertIn("save requires -m MESSAGE", self.inventory("save", code=2))

    def test_repository_inventory_keeps_capture_order(self):
        module = load(REPO / "tools/harness_inventory.py")
        manifest = json.loads((REPO / "development/harness-inventory.json").read_text())
        ordered = json.loads(json.dumps(manifest))
        module.reorder(ordered)
        self.assertEqual(ordered, manifest)


if __name__ == "__main__":
    unittest.main()
