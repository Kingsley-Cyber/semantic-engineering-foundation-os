"""Exercise the reversible installer through its public CLI on temporary homes."""

import hashlib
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
MANIFEST = json.loads((REPO / "development/harness-inventory.json").read_text())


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


class InstallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.home = self.base / "home"
        self.home.mkdir()

    def run_cli(self, *args, code=0, repo=REPO):
        proc = subprocess.run([sys.executable, str(repo / "install.py"), "--home", str(self.home), *args],
                              cwd=self.base, capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return proc

    def seed_originals(self):
        (self.home / ".claude/skills/agent-reach").mkdir(parents=True)
        script = self.home / ".claude/skills/agent-reach/original.sh"
        script.write_text("original executable\n")
        script.chmod(0o751)
        (script.parent / "relative").symlink_to("original.sh")
        (script.parent / "broken").symlink_to("missing")
        script.parent.chmod(0o750)
        (self.home / ".claude/CLAUDE.md").write_text("original instructions\n")
        (self.home / ".claude/CLAUDE.md").chmod(0o640)
        (self.home / ".codex/skills").mkdir(parents=True)
        (self.home / ".codex/AGENTS.md").symlink_to("missing-original")
        (self.home / ".claude/skills/vendor").mkdir()
        (self.home / ".claude/skills/vendor/keep").write_text("unrelated\n")

    def test_dry_run_does_not_write_and_home_is_required(self):
        before = snapshot(self.home)
        self.run_cli("--dry-run")
        self.assertEqual(snapshot(self.home), before)
        self.home.rmdir()
        self.run_cli("--dry-run")
        self.assertFalse(self.home.exists())
        proc = subprocess.run([sys.executable, str(REPO / "install.py")], capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.run_cli()
        self.run_cli("--uninstall")
        self.assertFalse(self.home.exists())

    def test_full_coverage_repeat_and_exact_restoration(self):
        self.seed_originals()
        before = snapshot(self.home)
        self.run_cli()
        for binding in MANIFEST["bindings"]:
            path = self.home / binding["home_path"]
            self.assertTrue(path.is_symlink(), str(path))
            self.assertEqual(path.resolve(), REPO / binding["destination"])
        adaptations = {a["destination"]: a["sha256"] for a in MANIFEST["adaptations"]}
        bindings = {b["home_path"]: b for b in MANIFEST["bindings"]}
        for entry in MANIFEST["files"]:
            binding = bindings[entry["binding"]]
            suffix = Path(entry["destination"]).relative_to(binding["destination"])
            path = self.home / binding["home_path"] / suffix
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                             adaptations.get(entry["destination"], entry["sha256"]))
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), entry["mode"])
        installed = snapshot(self.home)
        self.run_cli()
        self.run_cli("--dry-run")
        self.assertEqual(snapshot(self.home), installed)
        self.run_cli("--uninstall")
        self.assertEqual(snapshot(self.home), before)
        self.run_cli("--uninstall")
        self.assertEqual(snapshot(self.home), before)

    def test_changed_destination_preserved_until_repaired(self):
        self.seed_originals()
        before = snapshot(self.home)
        self.run_cli()
        dest = self.home / ".claude/CLAUDE.md"
        link = os.readlink(dest)
        dest.unlink()
        dest.write_text("user replacement must survive\n")
        changed = snapshot(self.home)
        self.assertIn(str(dest), self.run_cli("--uninstall", code=1).stderr)
        self.assertEqual(snapshot(self.home), changed)
        self.run_cli(code=1)
        self.assertEqual(snapshot(self.home), changed)
        dest.rename(self.home / "saved-user-instructions")
        dest.symlink_to(link)
        self.run_cli("--uninstall")
        before["saved-user-instructions"] = ("file", 0o644, b"user replacement must survive\n")
        self.assertEqual(snapshot(self.home), before)

    def test_partial_install_and_uninstall_resume_after_filesystem_error(self):
        self.seed_originals()
        before = snapshot(self.home)
        readonly = self.home / ".codex/skills"
        readonly.chmod(0o555)
        self.addCleanup(readonly.chmod, 0o755)
        self.run_cli(code=1)
        self.assertTrue((self.home / ".claude/skills/agent-reach").is_symlink())
        self.assertTrue((self.home / ".sef-install/state.json").is_file())
        readonly.chmod(0o755)
        self.run_cli()
        readonly.chmod(0o555)
        self.run_cli("--uninstall", code=1)
        self.assertFalse((self.home / ".claude/skills/agent-reach").is_symlink())
        self.assertTrue((self.home / ".codex/skills/codebase-intent-gap-analysis").is_symlink())
        readonly.chmod(0o755)
        self.run_cli("--uninstall")
        self.assertEqual(snapshot(self.home), before)

    def test_symlink_parent_rejected_before_writes(self):
        external = self.base / "external"
        external.mkdir()
        (self.home / ".claude").symlink_to(external, target_is_directory=True)
        before = snapshot(self.home)
        self.run_cli(code=1)
        self.assertEqual(snapshot(self.home), before)
        self.assertEqual(snapshot(external), {})

    def test_repository_edits_and_new_unrelated_home_files_survive(self):
        relocated = self.base / "checkout"
        relocated.mkdir()
        for name in ("install.py", "development/harness-inventory.json"):
            target = relocated / name
            target.parent.mkdir(exist_ok=True)
            shutil.copy2(REPO / name, target)
        for name in ("skills", "scripts", "kernel", "global", "agents"):
            shutil.copytree(REPO / name, relocated / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.run_cli(repo=relocated)
        dest = self.home / ".claude/CLAUDE.md"
        dest.write_text("edited through the installed link\n")
        unrelated = self.home / ".claude/new-user-file"
        unrelated.write_text("keep\n")
        self.run_cli("--uninstall", repo=relocated)
        self.assertEqual((relocated / "global/CLAUDE.md").read_text(), "edited through the installed link\n")
        self.assertEqual(unrelated.read_text(), "keep\n")
        self.assertFalse((self.home / ".sef-install").exists())


if __name__ == "__main__":
    unittest.main()
