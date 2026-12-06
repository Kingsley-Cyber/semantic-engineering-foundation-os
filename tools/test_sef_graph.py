"""Tests for tools/sef_graph.py, with planted negative cases (stdlib unittest; run from the repo root):

    python3 -m unittest -v tools.test_sef_graph
"""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sef_graph  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
BODY = "The owner wants work to survive compaction.\nAgents must write state to disk."


def make_fixture(tmp: Path, intent_extra=None, arch_extra=None, register_quote="write state to disk"):
    """A minimal repo: real vocabulary, one source, one claim, a goal table, two components."""
    (tmp / "architecture/graph").mkdir(parents=True)
    (tmp / "architecture/register").mkdir(parents=True)
    (tmp / "sources").mkdir()
    shutil.copy(REPO / "architecture/graph/vocabulary.yaml", tmp / "architecture/graph/vocabulary.yaml")
    (tmp / "sources/S1.md").write_text(f"---\nid: S1\n---\n\n<!-- BEGIN VERBATIM BODY -->\n{BODY}\n<!-- END VERBATIM BODY -->\n")
    sha = hashlib.sha256(BODY.encode()).hexdigest()
    (tmp / "sources/MANIFEST.json").write_text(json.dumps([{"id": "S1", "file": "S1.md", "kind": "owner-statement", "chars": len(BODY), "body_sha256": sha}]))
    (tmp / "PLAN.md").write_text("# Plan\n\n## 2. Goals\n\n| ID | Goal | Source |\n|---|---|---|\n| G1 | **Continuity.** Resume from disk. | [S1] |\n")
    (tmp / "architecture/register/register.yaml").write_text(yaml.safe_dump({"items": [
        {"id": "R-S1-01", "source": "S1", "speaker": "owner", "kind": "requirement", "statement": "Write state to disk.", "quote": register_quote}]}))
    intent = {"nodes": [{"id": "REQ-a", "kind": "Requirement", "title": "Durable state", "status": "proposed", "statement": "Must persist state."}],
              "edges": [["REQ-a", "refines", "G1"], ["REQ-a", "derives_from", "R-S1-01"]]}
    arch = {"nodes": [
        {"id": "C-a", "kind": "Component", "title": "Kernel", "status": "proposed", "responsibility": "Keep state."},
        {"id": "C-b", "kind": "Component", "title": "Helper", "status": "proposed", "responsibility": "Help."},
        {"id": "C-c", "kind": "Component", "title": "Friend", "status": "proposed", "responsibility": "Complement."},
        {"id": "K-a", "kind": "Contract", "title": "State format", "status": "proposed", "governs": "State file."}],
        "edges": [["C-a", "fulfills", "REQ-a"], ["C-a", "consumes", "K-a"], ["C-b", "requires", "C-a"], ["C-c", "complements", "C-a"]]}
    if intent_extra:
        for k, v in intent_extra.items():
            intent[k] += v
    if arch_extra:
        for k, v in arch_extra.items():
            arch[k] += v
    (tmp / "architecture/graph/intent.yaml").write_text(yaml.safe_dump(intent))
    (tmp / "architecture/graph/architecture.yaml").write_text(yaml.safe_dump(arch))
    return tmp


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def load(self, **kw):
        return sef_graph.Graph(make_fixture(self.tmp, **kw)).load()

    # --- positive baseline
    def test_valid_fixture_compiles(self):
        g = self.load()
        self.assertEqual(g.errors, [])
        self.assertIn("G1", g.nodes)                 # extracted from the PLAN table
        self.assertEqual(g.nodes["G1"]["origin"], "extracted")

    # --- closed-world negatives: each planted error must be caught
    def test_dangling_endpoint_fails(self):
        g = self.load(arch_extra={"edges": [["C-a", "requires", "C-missing"]]})
        self.assertTrue(any("endpoint does not exist" in e for e in g.errors))

    def test_invalid_endpoint_kind_fails(self):
        g = self.load(arch_extra={"edges": [["G1", "fulfills", "C-a"]]})
        self.assertTrue(any("may not be the source of fulfills" in e for e in g.errors))

    def test_unknown_relation_fails(self):
        g = self.load(arch_extra={"edges": [["C-a", "depends_on", "C-b"]]})
        self.assertTrue(any("unknown relationship type" in e for e in g.errors))

    def test_duplicate_id_fails(self):
        g = self.load(arch_extra={"nodes": [{"id": "C-a", "kind": "Component", "title": "Dup", "status": "proposed", "responsibility": "x"}]})
        self.assertTrue(any("duplicate node id C-a" in e for e in g.errors))

    def test_missing_required_field_fails(self):
        g = self.load(arch_extra={"nodes": [{"id": "C-z", "kind": "Component", "title": "No responsibility", "status": "proposed"}]})
        self.assertTrue(any("missing required field 'responsibility'" in e for e in g.errors))

    def test_accepted_without_owner_decision_fails(self):
        g = self.load(arch_extra={"nodes": [{"id": "C-y", "kind": "Component", "title": "Self-accepted", "status": "accepted", "responsibility": "x"}]})
        self.assertTrue(any("marked accepted without accepted_by" in e for e in g.errors))

    def test_quote_not_in_source_fails(self):
        g = self.load(register_quote="agents must never write anything")
        self.assertTrue(any("quote not found in S1" in e for e in g.errors))

    def test_source_body_tamper_fails(self):
        make_fixture(self.tmp)
        p = self.tmp / "sources/S1.md"
        p.write_text(p.read_text().replace("survive", "outlive"))
        g = sef_graph.Graph(self.tmp).load()
        self.assertTrue(any("body hash does not match" in e for e in g.errors))

    # --- semantics
    def test_impact_follows_requires_not_complements(self):
        g = self.load()
        hit = {nid for _, nid, _, _ in g.impact("C-a")}
        self.assertIn("C-b", hit)        # C-b requires C-a: affected
        self.assertNotIn("C-c", hit)     # C-c only complements C-a: never a dependency

    def test_contract_change_reaches_consumer(self):
        g = self.load()
        self.assertIn("C-a", {nid for _, nid, _, _ in g.impact("K-a")})

    def test_why_reaches_goal_and_quote(self):
        g = self.load()
        reached = {nxt for _, _, nxt in g.why("C-a")}
        self.assertTrue({"REQ-a", "G1", "R-S1-01"} <= reached)

    def test_why_does_not_borrow_a_dependents_reasons(self):
        g = self.load(intent_extra={"nodes": [{"id": "REQ-b", "kind": "Requirement", "title": "Other", "status": "proposed", "statement": "x"}]},
                      arch_extra={"edges": [["C-b", "fulfills", "REQ-b"]]})
        reached = {nxt for _, _, nxt in g.why("C-a")}
        self.assertIn("C-b", reached)          # C-b requires C-a: shown as "needed by"
        self.assertNotIn("REQ-b", reached)     # but C-b's own requirement does not justify C-a

    def test_implies_propagates_only_from_the_changed_decision(self):
        g = self.load(arch_extra={"nodes": [{"id": "CQ-1", "kind": "Consequence", "title": "c", "status": "proposed", "class": "necessary"}],
                                  "edges": [["C-a", "implies", "CQ-1"]]})
        self.assertIn("CQ-1", {nid for _, nid, _, _ in g.impact("C-a")})
        self.assertNotIn("CQ-1", {nid for _, nid, _, _ in g.impact("K-a")})   # K-a only affects C-a downstream

    def test_why_of_orphan_is_empty(self):
        g = self.load(arch_extra={"nodes": [{"id": "C-o", "kind": "Component", "title": "Orphan", "status": "proposed", "responsibility": "x"}]})
        self.assertEqual(g.why("C-o"), [])
        self.assertIn("C-o", g.gaps()["component with no requirement (why does it exist?)"])

    def test_context_respects_budget_and_priority(self):
        g = self.load()
        self.assertEqual(len(g.context("C-a", budget=2)), 2)
        top3 = [nid for nid, _, _ in g.context("C-a", budget=3)]
        self.assertEqual(sorted(top3), ["C-b", "K-a", "REQ-a"])      # the three priority-3 neighbours
        self.assertNotIn("C-c", top3)                                 # the priority-1 complement is cut first
        self.assertEqual([nid for nid, _, _ in g.context("C-a", budget=4)][-1], "C-c")

    def test_contradiction_settlement_states(self):
        claim2 = {"id": "R-S1-02", "source": "S1", "speaker": "owner", "kind": "requirement", "statement": "x", "quote": "survive compaction"}
        reg = self.tmp / "architecture/register/register.yaml"
        g = None
        for resolved, expect in ((None, "unresolved contradiction"), ("REQ-a", "contradiction with a proposed settlement, awaiting owner decision")):
            shutil.rmtree(self.tmp, ignore_errors=True)
            self.tmp.mkdir()
            attrs = {"resolved_by": resolved} if resolved else {}
            make_fixture(self.tmp, intent_extra={"edges": [["R-S1-01", "contradicts", "R-S1-02", attrs]]})
            items = yaml.safe_load(reg.read_text())["items"] + [claim2]
            reg.write_text(yaml.safe_dump({"items": items}))
            g = sef_graph.Graph(self.tmp).load()
            self.assertEqual(g.errors, [])
            self.assertIn(expect, g.gaps())
        shutil.rmtree(self.tmp, ignore_errors=True)
        self.tmp.mkdir()
        make_fixture(self.tmp, intent_extra={"edges": [["REQ-a", "contradicts", "G1", {"resolved_by": "D-999"}]]})
        g = sef_graph.Graph(self.tmp).load()
        self.assertTrue(any("resolved_by 'D-999' does not exist" in e for e in g.errors))

    def test_accepted_decision_settles_open_decision(self):
        """Only an accepted D-### row that says 'Settles OD-n' closes OD-n; the decision inherits its affects edges."""
        rows = {"accepted": ("| D-1 | 2026-12-04 | accepted | Settles OD-1: keep it small. | Owner: \"yes\" | — |", "superseded"),
                "assistant": ("| D-1 | 2026-12-04 | assistant | Settles OD-1: keep it small. | — | — |", "open")}
        for status, (row, expect) in rows.items():
            shutil.rmtree(self.tmp, ignore_errors=True)
            self.tmp.mkdir()
            make_fixture(self.tmp, arch_extra={"edges": [["OD-1", "affects", "C-a"]]})
            plan = self.tmp / "PLAN.md"
            plan.write_text(plan.read_text() + "\n## 11. Open decisions\n\n| ID | Question | Pick | Alternatives |\n|---|---|---|---|\n"
                            "| OD-1 | Size | small | big |\n")
            (self.tmp / "development").mkdir()
            (self.tmp / "development/DECISIONS.md").write_text(
                "# Decisions\n\n| ID | Date | Status | Decision | Owner words | Notes |\n|---|---|---|---|---|---|\n" + row + "\n")
            g = sef_graph.Graph(self.tmp).load()
            self.assertEqual(g.errors, [], status)
            self.assertEqual(g.nodes["OD-1"]["status"], expect, status)
            open_gap = g.gaps().get("open decision affecting design", [])
            inherited = [e for e in g.edges if e["s"] == "D-1" and e["type"] == "affects" and e["t"] == "C-a"]
            if expect == "superseded":
                self.assertEqual(g.nodes["OD-1"]["decided_by"], "D-1")
                self.assertEqual(open_gap, [])
                self.assertEqual(len(inherited), 1)
                self.assertEqual(inherited[0]["origin"], "generated")
            else:
                self.assertTrue(any(x.startswith("OD-1") for x in open_gap))
                self.assertEqual(inherited, [])
        self.assertEqual(sef_graph.settled_ids("Settles OD-27 and OD-3, OD-4."), ["OD-27", "OD-3", "OD-4"])
        self.assertEqual(sef_graph.settled_ids("Mentions OD-5 only."), [])
        self.assertEqual(sef_graph.clean("as [S9]'s phases; ([S3] §4 rates it)"), "as S9's phases; (S3 §4 rates it)")

    def test_ledger_row_outside_its_table_fails_check(self):
        make_fixture(self.tmp)
        (self.tmp / "development").mkdir()
        (self.tmp / "development/DECISIONS.md").write_text(
            "# Decisions\n\n| ID | Date | Status | Decision | Owner words | Notes |\n|---|---|---|---|---|---|\n"
            "| D-1 | 2026-12-04 | assistant | Keep it small. | — | — |\n\n| D-2 | 2026-12-04 | assistant | Split off. | — | — |\n")
        (self.tmp / "development/IDEAS.md").write_text(
            "# Ideas\n\n| ID | Date | Source | Idea | Class | Status | Plan |\n|---|---|---|---|---|---|---|\n"
            "| I-1 | 2026-12-04 | owner | One. | idea | proposed | — |\n\n| I-2 | 2026-12-04 | owner | Two. | idea | proposed | — |\n")
        g = sef_graph.Graph(self.tmp).load()
        self.assertIn("D-1", g.nodes)
        self.assertIn("I-1", g.nodes)
        self.assertNotIn("D-2", g.nodes)
        self.assertEqual(sorted(e.split(": row ")[1].split()[0] for e in g.errors if ": row " in e), ["D-2", "I-2"])

    def test_idea_status_reads_the_leading_word(self):
        make_fixture(self.tmp)
        (self.tmp / "development").mkdir()
        (self.tmp / "development/IDEAS.md").write_text(
            "# Ideas\n\n| ID | Date | Source | Idea | Class | Status | Plan |\n|---|---|---|---|---|---|---|\n"
            "| I-1 | 2026-12-04 | owner | One. | idea | accepted (D-9) | — |\n"
            "| I-2 | 2026-12-04 | owner | Two. | idea | planned | — |\n")
        g = sef_graph.Graph(self.tmp).load()
        self.assertEqual((g.nodes["I-1"]["status"], g.nodes["I-2"]["status"]), ("accepted", "proposed"))

    # --- evidence and the completion ladder
    def run_evidence(self, validates):
        make_fixture(self.tmp)
        (self.tmp / "subject.txt").write_text("v1")
        rc = sef_graph.main(["--root", str(self.tmp), "evidence", "run", "--id", "EV-t", "--cmd", f"{sys.executable} -c print(1)",
                             "--subject", "subject.txt", "--validates", *validates])
        self.assertEqual(rc, 0)

    def test_evidence_goes_stale_when_subject_changes(self):
        self.run_evidence(["C-a"])
        g = sef_graph.Graph(self.tmp).load()
        self.assertTrue(g.nodes["EV-t"]["fresh"])
        self.assertEqual(g.nodes["EV-t"]["exit"], 0)
        (self.tmp / "subject.txt").write_text("v2")
        g = sef_graph.Graph(self.tmp).load()
        self.assertFalse(g.nodes["EV-t"]["fresh"])
        self.assertTrue(any("EV-t" in x for x in g.gaps()["stale evidence (subject changed since it ran)"]))

    def test_ladder_is_non_compensatory(self):
        self.run_evidence(["C-a"])
        g = sef_graph.Graph(self.tmp).load()
        level, ok = g.ladder("C-a")
        self.assertTrue(ok["verified"])          # fresh passing evidence exists...
        self.assertFalse(ok["authored"])         # ...but nothing documents it
        self.assertEqual(level, "none")          # so verification does not compensate

    def test_method_tags_and_calls_are_extracted(self):
        make_fixture(self.tmp)
        (self.tmp / "tools").mkdir()
        (self.tmp / "tools/mod.py").write_text(
            'class Box:\n'
            '    def run(self):\n'
            '        """sef-implements: C-a"""\n'
            '        return self.helper()\n'
            '    def helper(self):\n'
            '        return 1\n'
            'def top():\n'
            '    return Box().run()\n')
        g = sef_graph.Graph(self.tmp).load()
        self.assertEqual(g.errors, [])
        self.assertIn("PY:tools/mod.py::Box.run", g.nodes)
        impl = {(e["s"], e["t"]) for e in g.edges if e["type"] == "implements"}
        self.assertIn(("PY:tools/mod.py::Box.run", "C-a"), impl)       # a tag on a method counts
        calls = {(e["s"], e["t"], e["origin"]) for e in g.edges if e["type"] == "calls"}
        self.assertIn(("PY:tools/mod.py::Box.run", "PY:tools/mod.py::Box.helper", "extracted"), calls)
        self.assertIn(("PY:tools/mod.py::top", "PY:tools/mod.py::Box.run", "inferred"), calls)   # receiver type unknown

    # --- upstream inventories (S7 Scenario H)
    def test_help_parser(self):
        text = "Usage: x\n\nCommands:\n  build [options]   Build it\n  check|verify      Check\n    continuation line\n  help              Help\n\nOptions:\n  -h  help\n"
        self.assertEqual(sef_graph.Graph.parse_help(text, "x"), ["build", "check", "help"])

    def test_help_parser_reads_sub_commands_header(self):
        # plumbum CLIs such as Copier 9.19.1 print "Sub-commands:" with a 4-space indent
        text = ("Usage:\n    x [SWITCHES]\n\nMeta-switches:\n    -h, --help    Help\n\nSub-commands:\n"
                "    check-update    Check\n                    continuation update line\n    copy            Copy\n"
                "    update          Update\n")
        self.assertEqual(sef_graph.Graph.parse_help(text, "x"), ["check-update", "copy", "update"])

    def test_integrated_operation_missing_from_inventory(self):
        make_fixture(self.tmp)
        inv = self.tmp / "architecture/graph/inventories"
        inv.mkdir()
        (inv / "tool@1.0.help.txt").write_text("Commands:\n  build   Build\n")
        ops = {"nodes": [
            {"id": "T-tool", "kind": "Tool", "title": "tool", "status": "proposed", "role": "r", "verdict": "integrate"},
            {"id": "OP-ok", "kind": "Operation", "title": "ok", "status": "proposed", "set": "integrated", "mutates": False, "purpose": "p", "tool": "T-tool", "version": "1.0", "upstream_command": "build"},
            {"id": "OP-gone", "kind": "Operation", "title": "gone", "status": "proposed", "set": "integrated", "mutates": False, "purpose": "p", "tool": "T-tool", "version": "1.0", "upstream_command": "detect"}],
            "edges": [["C-a", "owns", "OP-ok"], ["C-a", "owns", "OP-gone"]]}
        (self.tmp / "architecture/graph/operations.yaml").write_text(yaml.safe_dump(ops))
        g = sef_graph.Graph(self.tmp).load()
        self.assertEqual(g.errors, [])
        gaps = g.gaps()["integrated operation not verified against its tool inventory"]
        self.assertTrue(any("OP-gone" in x for x in gaps))
        self.assertFalse(any("OP-ok" in x for x in gaps))

    def test_check_compares_the_whole_graph_json(self):
        """meta.inputs hashes only record files, so a new document leaves it unchanged; graph.json is still stale."""
        root = make_fixture(self.tmp)
        gj = root / "architecture/graph/graph.json"
        gj.write_text(sef_graph.graph_text(sef_graph.load(root, quiet=True)), encoding="utf-8")
        self.assertIsNone(sef_graph.stale_graph_json(root, sef_graph.load(root, quiet=True)))
        inputs = json.loads(gj.read_text(encoding="utf-8"))["meta"]["inputs"]
        (root / "NOTES.md").write_text("# Notes\n\nSee [the plan](PLAN.md).\n")
        g = sef_graph.load(root, quiet=True)
        self.assertEqual(g.to_json()["meta"]["inputs"], inputs)
        self.assertIn("not what compile would write", sef_graph.stale_graph_json(root, g))

    # --- the real repository
    def test_real_repo_compiles_without_errors(self):
        g = sef_graph.Graph(REPO).load()
        self.assertEqual(g.errors, [])
        self.assertGreater(len(g.nodes), 500)


if __name__ == "__main__":
    unittest.main()
