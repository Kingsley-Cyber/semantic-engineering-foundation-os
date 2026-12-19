"""Public graph mechanics with the real pinned provider; authored examples, not A11 proof."""
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "sef"


class GraphCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("schema.py", "class Contract:\n    pass\n")
        self.write("consumer.py", "from schema import Contract\ndef load():\n    return Contract()\n")
        self.write("unrelated.py", "def other():\n    return 'unrelated'\n")
        self.write("AGENTS.md", "Preserve the declared contract.\n")
        self.write("state.md", "## Next action\nInspect the contract consumers.\n")
        self.write("foundation.toml", 'version = 1\n[roles]\nstate = "state.md"\nauthority = ["AGENTS.md"]\n')
        self.cli("index")

    def write(self, path, text):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        return dest

    def cli(self, command, *args, ok=True):
        proc = subprocess.run([sys.executable, str(CLI), command, "--repo", str(self.root), *args],
                              capture_output=True, text=True)
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def test_consumers_contrast_provenance_and_aliases(self):
        impact = json.loads(self.cli("impact", "schema.py").stdout)
        self.assertEqual({r["node"]["id"] for r in impact["impact"]}, {"F:consumer.py"})
        self.assertEqual(json.loads(self.cli("impact", "unrelated.py").stdout)["impact"], [])
        consumers = json.loads(self.cli("consumers", "schema.py").stdout)["consumers"]
        self.assertEqual({e["s"] for e in consumers}, {"F:consumer.py"})
        for edge in consumers:
            self.assertEqual(edge["reliability"], "extracted")
            self.assertEqual(edge["provider_kind"], "IMPORTS_FROM")
            self.assertEqual(edge["source_hash"], hashlib.sha256((self.root / edge["source"]).read_bytes()).hexdigest())
            self.assertIn("schema.py", edge["supports"])
        self.assertEqual(json.loads(self.cli("explain", "Contract").stdout)["node"]["id"], "PY:schema.py::Contract")
        self.assertTrue(json.loads(self.cli("relationships", "schema.py").stdout)["relationships"])
        self.assertIn("Inspect the contract consumers.", self.cli("resume").stdout)

    def test_context_exact_budget_required_sources_and_omissions(self):
        args = ("schema.py", "--task", "Change the schema")
        failure = self.cli("context", *args, "--budget-bytes", "0", ok=False)
        budget = int(re.search(r"required_bytes=(\d+)", failure.stderr)[1])
        while True:
            proc = subprocess.run([sys.executable, str(CLI), "context", "--repo", str(self.root),
                                   *args, "--budget-bytes", str(budget)], capture_output=True, text=True)
            if proc.returncode == 0:
                break
            next_budget = int(re.search(r"required_bytes=(\d+)", proc.stderr)[1])
            self.assertGreater(next_budget, budget)
            budget = next_budget
        self.assertLessEqual(len(proc.stdout.encode()), budget)
        self.assertEqual(proc.stdout, self.cli("context", *args, "--budget-bytes", str(budget)).stdout)
        context = json.loads(proc.stdout)
        self.assertEqual(set(context), {"TASK", "AUTHORITY", "SEMANTICS", "ARCHITECTURE", "CODE", "IMPACT", "OPEN"})
        included = {row["source"] for group in context.values() if isinstance(group, list)
                    for row in group if "source" in row}
        self.assertTrue({"schema.py", "foundation.toml", "AGENTS.md"} <= included)
        self.assertIn("F:consumer.py", context["OPEN"][-1]["omitted"])

    def test_stale_support_and_atomic_failed_rebuild(self):
        database = self.root / ".sef/local/graph.sqlite"
        before = database.read_bytes()
        self.write("schema.py", "class Contract:\n    field = True\n")
        result = json.loads(self.cli("impact", "schema.py", ok=False).stdout)
        self.assertFalse(result["fresh"])
        self.assertTrue(all(e["reliability"] == "stale" for row in result["impact"] for e in row["via"]))
        self.cli("context", "schema.py", "--task", "Change", "--budget-bytes", "0", ok=False)
        self.write("schema.py", "class Contract(:\n")
        self.cli("index", ok=False)
        self.assertEqual(database.read_bytes(), before)
        self.write("schema.py", "class Contract:\n    field = True\n")
        self.cli("index")
        self.assertTrue(json.loads(self.cli("impact", "schema.py").stdout)["fresh"])

    def test_ambiguity_new_files_and_unresolved_references(self):
        self.write("other.py", "from unavailable_package import Thing\nclass Contract:\n    pass\n")
        self.cli("overview", ok=False)
        self.cli("index")
        self.cli("explain", "Contract", ok=False)
        gaps = json.loads(self.cli("gaps", "--full").stdout)
        self.assertTrue(any(e["reliability"] == "unresolved" and e["source"] == "other.py" for e in gaps["edges"]))
        summary = json.loads(self.cli("gaps").stdout)
        self.assertIn("edge_counts", summary)
        self.assertGreaterEqual(summary["edge_counts"]["unresolved"], 1)
        self.assertLessEqual(len(summary["edges"]), 10)
        self.assertTrue(summary["edges_truncated"] or summary["edge_counts"]["total"] <= 10)
        self.assertEqual(json.loads(self.cli("explain", "schema.py::Contract").stdout)["node"]["id"], "PY:schema.py::Contract")
        self.assertEqual(list((self.root / ".sef/local").iterdir()), [self.root / ".sef/local/graph.sqlite"])

    def test_rebuild_reproduces_rows_and_missing_authority_fails(self):
        def rows():
            with sqlite3.connect(self.root / ".sef/local/graph.sqlite") as db:
                return list(db.iterdump())
        before = rows()
        self.cli("index")
        self.assertEqual(rows(), before)
        self.write("foundation.toml", 'version = 1\n[roles]\nstate = "state.md"\nauthority = ["missing.md"]\n')
        self.cli("index")
        self.assertEqual(json.loads(self.cli("gaps").stdout)["missing_roles"], {"authority": ["missing.md"]})
        self.assertIn("Required role sources are missing", self.cli("context", "schema.py", "--task", "Change",
                      "--budget-bytes", "0", ok=False).stderr)


if __name__ == "__main__":
    unittest.main()
