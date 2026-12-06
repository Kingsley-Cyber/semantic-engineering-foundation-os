"""Check preserved cycle artifacts against actual working and checkpoint bytes."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def audit():
    folder = HERE / "cycle-integrated"
    before = json.loads((folder / "before.json").read_text())
    final = json.loads((folder / "final.json").read_text())
    proof = json.loads((folder / "proof.json").read_text())
    commands = json.loads((folder / "commands.json").read_text())
    root = Path(final["root"])
    for snapshot in (before, final):
        assert {n: hashlib.sha256(t.encode()).hexdigest() for n, t in snapshot["files"].items()} == snapshot["sha256"]
    assert set(proof["preserved"]) == {"health.py", "tests/test_quote.py"}
    for name, digest in proof["preserved"].items():
        assert before["sha256"][name] == final["sha256"][name] == digest
    proposal = "openspec/changes/optional-fee/"
    impact = json.loads(final["files"][proposal + "impact.json"])
    assert final["files"][proposal + "source.txt"] == final["files"]["changes/fee.txt"]
    assert final["files"][proposal + "previous-plan.md"] == before["files"]["development/PLANS.md"]
    assert impact["plan"]["sha256"] == proof["old_plan_sha256"] == before["sha256"]["development/PLANS.md"]
    assert impact["source"]["sha256"] == final["sha256"]["changes/fee.txt"]
    assert impact["status"] == "proposed" and impact["classification"] == "compatible extension"
    assert "plan_version: 2" in final["files"]["development/PLANS.md"]
    assert "Change log:" in final["files"]["development/PLANS.md"]
    for row in commands:
        if row["exit"]:
            assert row["exit"] == 2 and row["argv"][-2:] == ["main.py", '{"quantity":3,"unit_cents":125,"fee_cents":-1}']
    app = [r for r in commands if len(r["argv"]) > 1 and r["argv"][1] == "main.py" and r["exit"] == 0]
    assert [json.loads(r["stdout"]) for r in app] == [{"total_cents": 375}, {"total_cents": 400}]
    native = [r for r in commands if "unittest" in r["argv"]]
    assert len(native) == 2 and all(r["exit"] == 0 for r in native)
    assert any("validate" in r["argv"] and "optional-fee" in r["argv"] and r["exit"] == 0 for r in commands)
    names = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"]).decode().split("\0")
    assert set(names) - {""} == set(final["files"]) | set(final["links"])
    commit = proof["checkpoint"]["snapshot"]["commit"]
    for name, content in final["files"].items():
        assert (root / name).read_bytes() == content.encode(), name
        assert subprocess.check_output(["git", "-C", str(root), "show", commit + ":" + name]) == content.encode(), name
    for name, target in final["links"].items():
        assert (root / name).readlink().as_posix() == target
        assert subprocess.check_output(["git", "-C", str(root), "show", commit + ":" + name]).decode() == target
    result = dict(status="PASS", source_files=len(final["files"]), directory_links=len(final["links"]),
                  snapshot_commit=commit, preserved=proof["preserved"],
                  a10="Mechanical reconciliation and preservation proven on the authored scenario",
                  a9="Mechanical chain proven; actual fresh recovery remains unproven", owner_review="PENDING")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    audit()
