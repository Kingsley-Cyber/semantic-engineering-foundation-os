"""Deterministic event contract checks, distinct from live-host acceptance."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
ADAPTER = REPO / "kernel/hooks/continuity.py"


class HookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def init(self):
        p = subprocess.run([sys.executable, str(REPO / "sef"), "init", "--repo", str(self.root)], capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)

    def event(self, name, host="claude", **fields):
        payload = dict(cwd=str(self.root), hook_event_name=name, session_id="contract-test", **fields)
        p = subprocess.run([sys.executable, str(ADAPTER), "--host", host], input=json.dumps(payload), capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_no_manifest_only_suggests_init_without_writing(self):
        before = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*"))
        output = self.event("SessionStart")
        self.assertIn("sef init", output["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(before, sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*")))

    def test_stop_once_reentry_new_changes_and_state_update(self):
        self.init()
        self.event("SessionStart")
        for n in ("a", "b", "c"):
            (self.root / n).write_text("change\n")
        self.assertEqual(self.event("Stop", stop_hook_active=True), {})
        self.assertEqual(self.event("Stop")["decision"], "block")
        self.assertEqual(self.event("Stop"), {})
        path = self.root / "a"
        stamp = path.stat().st_mtime_ns
        path.write_text("different bytes\n")
        os.utime(path, ns=(stamp, stamp))
        self.assertEqual(self.event("Stop")["decision"], "block")
        state = self.root / "development/SESSION_STATE.md"
        state.write_text(state.read_text() + "\nState updated after changes.\n")
        self.assertEqual(self.event("Stop"), {})
        self.assertEqual(self.event("UserPromptSubmit"), {})

    def test_trivial_explanation_and_stale_nudge(self):
        self.init()
        self.event("SessionStart")
        for n in ("a", "b", "c"):
            (self.root / n).write_text("format only\n")
        self.assertIn("state is behind 3", self.event("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.event("Stop", last_assistant_message="SEF trivial: whitespace-only edits."), {})
        self.assertEqual(self.event("Stop"), {})
        observation = json.loads((self.root / ".sef/local/observation.json").read_text())
        self.assertIn("whitespace-only", observation["trivial_explanation"])

    def test_both_hosts_reanchor_and_capture_without_precompact(self):
        self.init()
        state = self.root / "development/SESSION_STATE.md"
        state.write_text(state.read_text().replace("Record the owner's task and authorized next action.", "Inspect the cedar fixture."))
        for host in ("claude", "codex"):
            self.event("SessionEnd", host=host)
            for source in ("startup", "resume", "compact", "clear"):
                output = self.event("SessionStart", host=host, source=source)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("Inspect the cedar fixture.", output)
                self.assertIn("development/SESSION_STATE.md", output)
                if source == "compact":
                    self.assertIn("Re-anchor", output)
        self.assertTrue(list((self.root / ".sef/local").glob("capture-*.json")))
        events = [json.loads(s) for s in (self.root / ".sef/local/events.jsonl").read_text().splitlines()]
        self.assertNotIn("PreCompact", [e["event"] for e in events])


if __name__ == "__main__":
    unittest.main()
