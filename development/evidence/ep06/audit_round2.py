"""Verify regenerated inputs with the unchanged cycle evaluator before fresh recovery."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def source_changes(old, new):
    result = {}
    for stage in ("before", "final"):
        previous = json.loads((old / (stage + ".json")).read_text())
        current = json.loads((new / (stage + ".json")).read_text())
        changes = {}
        for kind in ("sha256", "links"):
            a, b = previous[kind], current[kind]
            changes[kind] = {name: {"old": a.get(name), "new": b.get(name)}
                             for name in sorted(a.keys() | b.keys()) if a.get(name) != b.get(name)}
        result[stage] = changes
    return result


def audit():
    manifest = json.loads((HERE / "round2-provenance.json").read_text())
    for group in ("frozen_files", "implementation_files", "cycle_artifacts"):
        for name, digest in manifest[group].items():
            assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
    old, new = HERE / "cycle-integrated", HERE / "cycle-round2"
    assert source_changes(old, new) == manifest["source_changes"]
    # The original evaluator selects inputs relative to its own file. Copy its exact bytes,
    # then supply the regenerated artifact directory at that same relative input location.
    with tempfile.TemporaryDirectory(prefix="round2-audit-", dir="/tmp/sef-ep06") as temporary:
        stage = Path(temporary)
        evaluator = stage / "audit_cycle.py"
        shutil.copyfile(HERE / "audit_cycle.py", evaluator)
        assert evaluator.read_bytes() == (HERE / "audit_cycle.py").read_bytes()
        (stage / "cycle-integrated").symlink_to(new, target_is_directory=True)
        proc = subprocess.run([sys.executable, str(evaluator)], capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        cycle = json.loads(proc.stdout)
    print(json.dumps(dict(status="PASS", cycle=cycle,
                         frozen_files=len(manifest["frozen_files"]),
                         source_changes=manifest["source_changes"],
                         fresh_recovery="NOT_RUN", owner_review="PENDING"), indent=2))


if __name__ == "__main__":
    audit()
