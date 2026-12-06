"""Audit final-round inputs using the unchanged original cycle evaluator."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from audit_round2 import source_changes
from audit_recovery_round2 import audit as audit_recovery

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def audit():
    manifest = json.loads((HERE / "round3-provenance.json").read_text())
    for group in ("frozen_files", "implementation_files", "cycle_artifacts"):
        for name, digest in manifest[group].items():
            assert hashlib.sha256((REPO / name).read_bytes()).hexdigest() == digest, name
    assert source_changes(HERE / "cycle-round2", HERE / "cycle-round3") == manifest["source_changes"]
    recovery = audit_recovery()
    with tempfile.TemporaryDirectory(prefix="round3-audit-", dir="/tmp/sef-ep06") as temporary:
        stage = Path(temporary)
        evaluator = stage / "audit_cycle.py"
        shutil.copyfile(HERE / "audit_cycle.py", evaluator)
        assert evaluator.read_bytes() == (HERE / "audit_cycle.py").read_bytes()
        (stage / "cycle-integrated").symlink_to(HERE / "cycle-round3", target_is_directory=True)
        proc = subprocess.run([sys.executable, str(evaluator)], capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        cycle = json.loads(proc.stdout)
    print(json.dumps({"status": "PASS", "cycle": cycle, "round2_archive": recovery,
                      "frozen_files": len(manifest["frozen_files"]),
                      "semantic_verdict": "Not graded; review actual fresh output separately"}, indent=2))


if __name__ == "__main__":
    audit()
