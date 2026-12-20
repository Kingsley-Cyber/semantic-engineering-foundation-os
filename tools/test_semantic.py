"""PR 2: dynamic RDF/OWL/SHACL temporal semantic layer."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
CLI = REPO / "sef"


def write(root: Path, name: str, text: str) -> Path:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class SemanticLayerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        write(
            self.root,
            "foundation.toml",
            'version = 1\n[roles]\nstate = "state.md"\nplan = ["plan.md"]\n'
            '[check]\nrequired_sections = ["Next action"]\n',
        )
        write(self.root, "state.md", "## Next action\nKeep the live plan honest.\n")
        write(self.root, "plan.md", "---\nid: live-plan\nstatus: active\n---\n# Plan\nShip the slice.\n")
        write(self.root, ".gitignore", ".sef/local/\n")

    def cli(self, *args, ok=True):
        proc = subprocess.run(
            [sys.executable, str(CLI), *args, "--repo", str(self.root)],
            capture_output=True,
            text=True,
        )
        if ok:
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        else:
            self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def seed_plan(self, ident="old-plan", status="active", extra=""):
        write(
            self.root,
            f"openspec/changes/{ident}/proposal.md",
            "---\n"
            f"id: {ident}\n"
            f"status: {status}\n"
            "implements:\n- src/app.py\n"
            "verifiedBy:\n- tests/test_app.py\n"
            f"{extra}"
            "---\n# Proposal\nKeep the declared plan aligned with code.\n",
        )
        write(self.root, "src/app.py", f'"""sef-implements: {ident}"""\n\ndef value():\n    return 1\n')
        write(self.root, "tests/test_app.py", f'"""sef-implements: {ident}"""\n\ndef test_value():\n    assert True\n')

    def test_scratch_project_check_and_resume_stay_green(self):
        self.cli("check")
        resume = self.cli("resume")
        self.assertIn("Next action (state.md):", resume.stdout)
        self.assertIn("Semantic resume (reasoned graph):", resume.stdout)

    def test_change_once_supersede_updates_resume_impact_and_shacl(self):
        self.seed_plan("old-plan")
        first = json.loads(self.cli("semantic", "validate", "--json").stdout)
        self.assertTrue(first["conforms"], first)
        resume = self.cli("resume").stdout
        self.assertIn("old-plan", resume)
        self.assertNotIn("superseded old-plan", resume)

        write(
            self.root,
            "openspec/changes/new-plan/proposal.md",
            "---\n"
            "id: new-plan\n"
            "status: active\n"
            "supersedes: old-plan\n"
            "implements:\n- src/app.py\n"
            "verifiedBy:\n- tests/test_app.py\n"
            "---\n# Replacement\nThe old plan is no longer current.\n",
        )
        failed = json.loads(self.cli("semantic", "validate", "--json", ok=False).stdout)
        self.assertFalse(failed["conforms"], failed)
        messages = " ".join(row.get("message") or "" for row in failed["violations"])
        self.assertIn("superseded", messages)
        resume = self.cli("resume").stdout
        self.assertIn("new-plan", resume)
        self.assertIn("superseded", resume)
        impact = json.loads(self.cli("semantic", "impact", "old-plan").stdout)
        impacted = {row.get("id") for row in impact["impact"]}
        self.assertTrue({"src/app.py", "tests/test_app.py"} & impacted or any("app.py" in (item or "") for item in impacted), impact)

        write(self.root, "src/app.py", '"""sef-implements: new-plan"""\n\ndef value():\n    return 1\n')
        write(self.root, "tests/test_app.py", '"""sef-implements: new-plan"""\n\ndef test_value():\n    assert True\n')
        write(
            self.root,
            "openspec/changes/old-plan/proposal.md",
            "---\n"
            "id: old-plan\n"
            "status: superseded\n"
            "---\n# Old proposal\nKept for history.\n",
        )
        repaired = json.loads(self.cli("semantic", "validate", "--json").stdout)
        self.assertTrue(repaired["conforms"], repaired)

    def test_policy_card_edit_without_python_changes_resume_and_shacl(self):
        write(
            self.root,
            "knowledge/_canon/runtime-policy.md",
            "---\n"
            "type: EngineeringPolicy\n"
            "id: POL-runtime\n"
            "title: Runtime policy\n"
            "status: stable\n"
            "---\n# Policy\nGoverns src/app.py.\n",
        )
        write(self.root, "src/app.py", "---\ngovernedBy: POL-runtime\n---\nVALUE = 1\n")
        self.assertTrue(json.loads(self.cli("semantic", "validate", "--json").stdout)["conforms"])
        self.assertIn("POL-runtime", self.cli("resume").stdout)
        write(
            self.root,
            "knowledge/_canon/runtime-policy.md",
            "---\n"
            "type: EngineeringPolicy\n"
            "id: POL-runtime\n"
            "title: Runtime policy\n"
            "status: superseded\n"
            "---\n# Policy\nThis policy is no longer current.\n",
        )
        failed = json.loads(self.cli("semantic", "validate", "--json", ok=False).stdout)
        self.assertFalse(failed["conforms"], failed)
        self.assertIn("superseded", self.cli("resume").stdout)

    def test_declared_impl_none_and_missing_active_links_are_caught(self):
        write(
            self.root,
            "architecture/graph/architecture.yaml",
            "nodes:\n"
            "  - {id: C-demo, kind: Component, title: Demo, status: proposed, impl: none}\n"
            "  - {id: REQ-live, kind: Requirement, title: Live requirement, status: active}\n",
        )
        write(self.root, "src/demo.py", '"""sef-implements: C-demo"""\n\ndef run():\n    return 1\n')
        failed = json.loads(self.cli("semantic", "validate", "--json", ok=False).stdout)
        self.assertFalse(failed["conforms"], failed)
        blob = json.dumps(failed)
        self.assertIn("impl none", blob)
        self.assertIn("Active requirement lacks", blob)
        check = self.cli("check", ok=False)
        self.assertIn("semantic drift", check.stdout)

        write(
            self.root,
            "architecture/graph/architecture.yaml",
            "nodes:\n"
            "  - {id: C-demo, kind: Component, title: Demo, status: proposed, impl: src/demo.py}\n"
            "  - {id: REQ-live, kind: Requirement, title: Live requirement, status: active}\n",
        )
        write(self.root, "src/demo.py", '"""sef-implements: C-demo, REQ-live"""\n\ndef run():\n    return 1\n')
        write(self.root, "tests/test_demo.py", "---\nverifies: REQ-live\n---\n\ndef test_run():\n    assert True\n")
        # The requirement still needs verifiedBy; add it on the requirement via a proposal-like sidecar is unnecessary
        # because the test file frontmatter emits verifies/verifiedBy.
        repaired = json.loads(self.cli("semantic", "validate", "--json").stdout)
        self.assertTrue(repaired["conforms"], repaired)

    def test_reasoning_runs_before_shacl_and_infers_inverses(self):
        write(
            self.root,
            "architecture/graph/architecture.yaml",
            "nodes:\n  - {id: C-demo, kind: Component, title: Demo, status: proposed, impl: none}\n",
        )
        write(self.root, "src/demo.py", '"""sef-implements: C-demo"""\n\ndef run():\n    return 1\n')
        sys.path.insert(0, str(REPO))
        from kernel import semantic

        asserted = semantic.compile_graph(self.root)
        component = semantic._uri("component", "C-demo")
        code = semantic._uri("code", "src/demo.py")
        implemented_by = semantic._sef("implementedBy")
        implements = semantic._sef("implements")
        self.assertIn((code, implements, component), asserted)
        self.assertNotIn((component, implemented_by, code), asserted)
        shapes = semantic.load_shapes(self.root)
        before = semantic.validate(asserted, shapes)
        self.assertTrue(before["conforms"], before)
        reasoned = semantic.reason(asserted)
        self.assertIn((component, implemented_by, code), reasoned)
        after = semantic.validate(reasoned, shapes)
        self.assertFalse(after["conforms"], after)
        self.assertTrue(any("impl none" in (row.get("message") or "") for row in after["violations"]), after)

    def test_checkpoint_emits_prov_o_queryable_by_sparql(self):
        capture = json.loads(self.cli("checkpoint").stdout)
        self.assertEqual(capture["status"], "complete")
        self.assertTrue(Path(capture["provenance"]).is_file())
        query = json.loads(self.cli("semantic", "query", "--preset", "provenance").stdout)
        self.assertTrue(query["results"], query)
        row = query["results"][0]
        self.assertTrue(row.get("event"))
        self.assertTrue(row.get("receipt"))
        turtle = Path(capture["provenance"]).read_text(encoding="utf-8")
        self.assertIn("wasGeneratedBy", turtle)
        self.assertIn("SessionEvent", turtle)

    def test_missing_semantic_packages_are_clean_sef_errors(self):
        script = r"""
import sys
class Block:
    def find_spec(self, name, path, target=None):
        if name.split(".", 1)[0] in {"rdflib", "owlrl", "pyshacl"}:
            raise ModuleNotFoundError("No module named %r" % name.split(".", 1)[0])
        return None
sys.meta_path.insert(0, Block())
for name in list(sys.modules):
    if name.split(".", 1)[0] in {"rdflib", "owlrl", "pyshacl"}:
        sys.modules.pop(name, None)
from kernel.sef import main
raise SystemExit(main())
"""
        proc = subprocess.run(
            [sys.executable, "-c", script, "semantic", "validate", "--repo", str(self.root)],
            cwd=REPO,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertTrue(proc.stderr.startswith("sef:"), proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("Traceback", proc.stdout)

    def test_self_hosted_semantic_validate_and_check(self):
        check = subprocess.run(
            [sys.executable, str(CLI), "check", "--repo", str(REPO)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        validate = subprocess.run(
            [sys.executable, str(CLI), "semantic", "validate", "--json", "--repo", str(REPO)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
        report = json.loads(validate.stdout)
        self.assertTrue(report["conforms"], report)


if __name__ == "__main__":
    unittest.main()
