"""Mechanical OKF verification, typed schemas, promotion gate, tier census, export and retrieval tests."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from kernel.knowledge import get_concept, load_concepts
from kernel.sef import KernelError, hook_configuration

REPO = Path(__file__).resolve().parents[1]
CLI = REPO / "sef"


class KnowledgeGateCLI(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("AGENTS.md", "Keep authority separate from drafts.\n")
        self.write("state.md", "## Next action\nVerify knowledge promotion.\n")
        self.write("foundation.toml", 'version = 1\n[roles]\nstate = "state.md"\nauthority = ["AGENTS.md"]\n')
        self.write("sources/spec.md", "# Spec\nExact invariant quote for mechanical verification.\n")
        self.write(
            "skills/okf-authoring/SKILL.md",
            "---\nname: okf-authoring\ndescription: OKF policy\n---\n# OKF\n## Canon quarantine\nLocked canon rules.\n",
        )
        self.write("schema.py", "class Contract:\n    pass\n")
        self.write(
            "knowledge/index.md",
            '---\ntype: Index\ntitle: Seed\ndescription: Seed index\nokf_version: "0.3"\nstatus: draft\ngenerated: false\nverified: false\n---\n# Seed\n',
        )
        self.write(
            "knowledge/log.md",
            "---\ntype: Log\ntitle: Log\ndescription: History\nstatus: draft\ngenerated: false\nverified: false\n---\n# Log\n",
        )

    def write(self, rel: str, text: str) -> Path:
        dest = self.root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        return dest

    def cli(self, *args: str, ok: bool = True) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, str(CLI), *args]
        if "--repo" not in args:
            cmd.extend(["--repo", str(self.root)])
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def test_two_stage_mechanical_promotion_holds_and_decision_override(self):
        self.cli("index")
        self.write(
            "knowledge/_drafts/contract-law.md",
            '---\ntype: Concept\ntitle: Contract law\ndescription: Grounded card\nstatus: draft\nverified: false\n'
            'x-documents: ["PY:schema.py::Contract"]\n'
            'x-quotes:\n  - source: SPEC\n    quote: "Exact invariant quote for mechanical verification."\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Rule\nContracts preserve invariants.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )
        self.write(
            "knowledge/_drafts/pending-observation.md",
            '---\ntype: Concept\ntitle: Pending observation\ndescription: Held until live recurrence\nstatus: draft\nverified: false\n'
            'x-awaiting: "OS-20: natural recurrence"\n'
            'x-documents: ["PY:schema.py::Contract"]\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Observation\nHistorical replay only.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )
        bad = self.write(
            "knowledge/_drafts/bad-quote.md",
            '---\ntype: Concept\ntitle: Bad quote\ndescription: Hallucinated quote\nstatus: draft\nverified: false\n'
            'x-quotes:\n  - source: SPEC\n    quote: "Quote that does not exist anywhere."\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Claim\nBad claim.[^SPEC]\n',
        )

        verify_bad = json.loads(self.cli("knowledge", "verify", ok=False).stdout)
        self.assertFalse(verify_bad["ok"])
        bad_card = [c for c in verify_bad["cards"] if c["path"].endswith("bad-quote.md")][0]
        self.assertIn("quote_not_found", {e["code"] for e in bad_card["errors"]})
        bad.unlink()

        verified = json.loads(self.cli("knowledge", "verify", "--write").stdout)
        self.assertTrue(verified["ok"])
        self.assertEqual(verified["verified_count"], 2)
        census_before = json.loads(self.cli("knowledge", "census").stdout)
        self.assertEqual(census_before["tiers"]["canon"], 0)
        self.assertEqual(census_before["tiers"]["verified_draft"], 2)

        promoted = json.loads(self.cli("knowledge", "promote", "--auto").stdout)
        self.assertEqual([p["to"] for p in promoted["promoted"]], ["knowledge/_canon/contract-law.md"])
        self.assertEqual(promoted["promoted"][0]["gate"], "mechanical-gate")
        self.assertEqual(len(promoted["held"]), 1)
        self.assertIn("OS-20", promoted["held"][0]["reason"])
        self.assertTrue((self.root / "knowledge/_canon/contract-law.md").is_file())
        self.assertFalse((self.root / "knowledge/_drafts/contract-law.md").exists())
        self.assertTrue((self.root / "knowledge/_drafts/pending-observation.md").is_file())

        self.write(
            "development/DECISIONS.md",
            "| ID | Date | Status | Decision |\n|---|---|---|---|\n"
            "| D-001 | 2026-12-09 | assistant | Not owner accepted |\n"
            "| D-002 | 2026-12-09 | accepted | Owner override |\n",
        )
        self.cli("knowledge", "promote", "pending-observation.md", ok=False)
        self.cli("knowledge", "promote", "pending-observation.md", "--decision", "D-001", ok=False)
        override = json.loads(self.cli("knowledge", "promote", "pending-observation.md", "--decision", "D-002").stdout)
        self.assertEqual(override["promoted"][0]["gate"], "decision:D-002")
        self.assertEqual(override["census"]["canon"], 2)

    def test_graph_index_okf_bridge_staleness_and_retrieval_fixes(self):
        self.write(
            "architecture/05-overview.md",
            '---\ntype: Overview\ntitle: Broad overview\ndescription: Chapter\nstatus: draft\n'
            'x-documents: ["PY:schema.py::Contract", "F:AGENTS.md", "F:state.md", "F:schema.py"]\n---\n'
            '# Chapter\nMentions Contract edge and stale behavior.\n',
        )
        self.write(
            "knowledge/_drafts/edge-card.md",
            '---\ntype: Concept\ntitle: Edge card\ndescription: Specific topic card\nstatus: draft\nverified: false\n'
            'x-documents: ["PY:schema.py::Contract"]\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Edge reliability\nSpecific Contract edge answer.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )
        self.cli("index")

        q6 = json.loads(self.cli("knowledge", "retrieve", "--method", "graph", "--node", "Contract", "--scope", "canon").stdout)
        self.assertEqual(q6["returned"], [])
        self.assertTrue(any(r["path"] == "knowledge/_drafts/edge-card.md" for r in q6["rejected"]))
        self.assertIn("skills/okf-authoring/SKILL.md", [p["path"] for p in q6["policy_sources"]])

        q4_draft = json.loads(
            self.cli("knowledge", "retrieve", "--method", "graph", "--node", "Contract", "--scope", "draft-permitted").stdout
        )
        self.assertEqual(q4_draft["baseline_path_order"][0], "architecture/05-overview.md")
        self.assertEqual(q4_draft["returned"][0], "knowledge/_drafts/edge-card.md")

        self.cli("knowledge", "promote", "--auto")
        self.cli("index")
        explained = json.loads(self.cli("explain", "knowledge/_canon/edge-card.md").stdout)
        self.assertEqual(explained["node"]["okf_tier"], "canon")
        self.assertEqual(explained["node"]["status"], "accepted")
        self.assertEqual(explained["node"]["graph_view"], "knowledge")
        gaps_fresh = json.loads(self.cli("gaps").stdout)
        self.assertEqual(gaps_fresh["knowledge_tiers"]["tiers"]["canon"], 1)
        self.assertEqual(gaps_fresh["knowledge_tiers"]["tiers"]["stale_canon"], 0)

        self.write("sources/spec.md", "# Spec\nChanged upstream wording invalidating recorded hash.\n")
        self.cli("index")
        gaps_stale = json.loads(self.cli("gaps").stdout)
        self.assertEqual(gaps_stale["knowledge_tiers"]["tiers"]["stale_canon"], 1)
        stale_node = json.loads(self.cli("explain", "knowledge/_canon/edge-card.md").stdout)["node"]
        self.assertEqual(stale_node["reliability"], "stale")
        q6_stale = json.loads(self.cli("knowledge", "retrieve", "--method", "graph", "--node", "Contract", "--scope", "canon").stdout)
        self.assertEqual(q6_stale["returned"], [])
        self.assertTrue(
            any(
                r["path"] == "knowledge/_canon/edge-card.md" and "Stale supporting source sha256" in r["reason"]
                for r in q6_stale["rejected"]
            )
        )

    def test_typed_schema_validation_relations_export_and_python_loader(self):
        self.cli("index")
        # Author a canonical base concept to link via card_ref and SKOS broader/complements.
        self.write(
            "knowledge/_drafts/base-concept.md",
            '---\ntype: Concept\nid: CON-base\ntitle: Base concept\ndescription: Anchor concept\nstatus: draft\nverified: false\n'
            'x-documents: ["PY:schema.py::Contract"]\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Base\nBase anchor.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )
        # Author a closed-world type: Schema card covering int, float, bool, str(pattern), enum, list(node_ref), dict and card_ref.
        self.write(
            "knowledge/_drafts/rule-schema.md",
            '---\ntype: Schema\nid: SCHEMA-rule\ntitle: Rule schema\ndescription: Closed-world rule slots\n'
            'defines_type: RuleCard\nstatus: draft\nverified: false\n'
            'fields:\n'
            '  code_key:\n    type: str\n    required: true\n    pattern: "^[a-z][a-z0-9_]*$"\n'
            '  max_retries:\n    type: int\n    required: true\n    min: 0\n    max: 10\n'
            '  weight:\n    type: float\n    required: false\n    default: 0.75\n    min: 0.0\n    max: 1.0\n'
            '  strict:\n    type: bool\n    required: true\n'
            '  severity:\n    type: enum\n    values: [low, medium, high]\n    required: true\n'
            '  targets:\n    type: list\n    item_type: node_ref\n    required: true\n    min_length: 1\n'
            '  parent_card:\n    type: card_ref\n    required: true\n'
            '  limits:\n    type: dict\n    required: true\n    fields:\n      timeout_ms:\n        type: int\n        required: true\n        min: 1\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Rule schema\nDefines RuleCard.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )

        # 1. Invalid RuleCard: bool passed for int, bad enum, undeclared key, bad node_ref -> all caught by verify!
        bad_rule = self.write(
            "knowledge/_drafts/bad-rule.md",
            '---\ntype: RuleCard\nid: RULE-bad\ntitle: Bad rule\ndescription: Violates schema\nstatus: draft\nverified: false\n'
            'data:\n'
            '  code_key: "Bad-Key"\n'
            '  max_retries: true\n'
            '  strict: "yes"\n'
            '  severity: critical\n'
            '  targets: ["PY:missing.py::Ghost"]\n'
            '  parent_card: CON-base\n'
            '  limits:\n    timeout_ms: 0\n'
            '  rogue_extra: 42\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Bad\nFails closed-world checks.[^SPEC]\n',
        )
        bad_report = json.loads(self.cli("knowledge", "verify", "bad-rule.md", ok=False).stdout)
        codes = {e["code"] for e in bad_report["cards"][0]["errors"]}
        self.assertTrue(
            {"pattern_mismatch", "type_mismatch", "invalid_enum_value", "unknown_node_ref", "out_of_range", "unknown_data_field"}
            <= codes,
            codes,
        )
        bad_rule.unlink()

        # 2. Untyped data block on an ungoverned type is also rejected closed-world.
        untyped = self.write(
            "knowledge/_drafts/mystery.md",
            '---\ntype: Concept\ntitle: Mystery\ndescription: Untyped data\nstatus: draft\nverified: false\n'
            'data:\n  anything: 123\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Mystery\nProse.[^SPEC]\n',
        )
        untyped_rep = json.loads(self.cli("knowledge", "verify", "mystery.md", ok=False).stdout)
        self.assertIn("untyped_data_block", {e["code"] for e in untyped_rep["cards"][0]["errors"]})
        untyped.unlink()

        # 3. Valid RuleCard (omitting optional 'weight' to test default=0.75, with SKOS broader & enables relations).
        self.write(
            "knowledge/_drafts/z-valid-rule.md",
            '---\ntype: RuleCard\nid: RULE-retry\ntitle: Retry rule\ndescription: Valid typed rule\nstatus: draft\nverified: false\n'
            'x-documents: ["PY:schema.py::Contract"]\n'
            'x-relations:\n'
            '  broader: ["CON-base"]\n'
            '  enables: ["PY:schema.py::Contract"]\n'
            'data:\n'
            '  code_key: "retry_contract"\n'
            '  max_retries: 3\n'
            '  strict: true\n'
            '  severity: high\n'
            '  targets: ["PY:schema.py::Contract"]\n'
            '  parent_card: CON-base\n'
            '  limits:\n    timeout_ms: 250\n'
            'sources:\n  - id: SPEC\n    title: Spec\n    url: ../../sources/spec.md\n---\n'
            '# Retry rule\nFree-text explanation alongside typed fields.[^SPEC]\n\n[^SPEC]: [Spec](../../sources/spec.md).\n',
        )

        # Trying to promote instance card alone before its Schema card is canonical fails closed (unpromoted_schema)!
        self.cli("knowledge", "promote", "z-valid-rule.md", ok=False)

        # Before promotion, canonical Python loader returns empty (drafts excluded from production code!).
        self.assertEqual(load_concepts(self.root, concept_type="RuleCard"), {})

        # promote --auto promotes Schema cards first, then base-concept and z-valid-rule in one deterministic pass!
        auto_res = json.loads(self.cli("knowledge", "promote", "--auto").stdout)
        self.assertEqual(auto_res["blocked"], [])
        self.assertEqual(auto_res["promoted"][0]["type"], "Schema")
        self.assertEqual(auto_res["census"]["canon"], 3)

        # Export CLI writes deterministic JSON and fills optional default weight=0.75.
        exported = json.loads(
            self.cli("knowledge", "export", "--type", "RuleCard", "-o", "knowledge/compiled-rules.json").stdout
        )
        self.assertEqual(exported["count"], 1)
        self.assertTrue((self.root / "knowledge/compiled-rules.json").is_file())
        rule_rec = exported["concepts"]["RULE-retry"]
        self.assertEqual(rule_rec["schema"], "SCHEMA-rule")
        self.assertEqual(rule_rec["data"]["max_retries"], 3)
        self.assertIs(rule_rec["data"]["strict"], True)
        self.assertEqual(rule_rec["data"]["weight"], 0.75)
        self.assertEqual(rule_rec["data"]["limits"]["timeout_ms"], 250)

        # Direct Python API load_concepts / get_concept returns native Python types.
        loaded = get_concept(self.root, "RULE-retry", concept_type="RuleCard")
        self.assertEqual(loaded["data"]["code_key"], "retry_contract")
        self.assertIsInstance(loaded["data"]["max_retries"], int)
        self.assertIsInstance(loaded["data"]["weight"], float)

        # Graph index resolves concept ID alias ("RULE-retry") and projects SKOS broader + enables edges!
        self.cli("index")
        explained = json.loads(self.cli("explain", "RULE-retry").stdout)
        self.assertEqual(explained["node"]["concept_id"], "RULE-retry")
        self.assertEqual(explained["node"]["typed_data"]["max_retries"], 3)
        rel_types = {(e["type"], e.get("skos"), e["t"]) for e in explained["relationships"] if e["s"] == explained["node"]["id"]}
        self.assertIn(("part_of", "broader", "F:knowledge/_canon/base-concept.md"), rel_types)
        self.assertIn(("enables", None, "PY:schema.py::Contract"), rel_types)

        # Mutating upstream source invalidates x-source-hashes -> load_concepts fails closed by default!
        self.write("sources/spec.md", "# Spec\nEdited spec text breaking canonical hash.\n")
        with self.assertRaises(KernelError):
            load_concepts(self.root, concept_type="RuleCard")
        self.assertIn("RULE-retry", load_concepts(self.root, concept_type="RuleCard", allow_stale=True))

    def test_repository_canonical_engineering_policy_matches_runtime_kernel(self):
        policy = get_concept(REPO, "POL-continuity-thresholds", concept_type="EngineeringPolicy")
        data = policy["data"]
        self.assertEqual(data["domain"], "continuity")
        self.assertEqual(data["stop_changed_files"], 3)
        self.assertEqual(data["snapshot_retention"], 20)
        self.assertEqual(data["bypass_prefix"], "SEF trivial:")
        self.assertIs(data["enforce_observed_runs"], True)
        codex_hooks = hook_configuration("codex")["hooks"]
        self.assertEqual(codex_hooks["SessionEnd"][0]["hooks"][0]["timeout"], data["codex_session_end_timeout_sec"])


if __name__ == "__main__":
    unittest.main()
