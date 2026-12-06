"""Exercise reviewed adoption patches and compare unchanged native suites."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import adoption


HERE = Path(__file__).resolve().parent
SEF = HERE.parents[2] / "sef"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adopter", choices=("language", "urcp"))
    args = parser.parse_args()
    name = args.adopter
    manifest_path = HERE / (name + "-source.json")
    manifest = json.loads(manifest_path.read_text())
    bundle_path = HERE / (name + "-patch.json")
    bundle = json.loads(bundle_path.read_text())
    patch = HERE / (name + ".patch")
    work = Path(tempfile.mkdtemp(prefix="sef-ep04-proof-"))
    root = work / name
    env = dict(os.environ, UV_CACHE_DIR="/tmp/sef-ep04-uv", NO_COLOR="1")
    receipt = {
        "adopter": name, "scratch": str(root), "commands": [],
        "source_manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "patch_bundle_sha256": hashlib.sha256(bundle_path.read_bytes()).hexdigest(),
        "checks": [], "status": "incomplete",
    }
    destination = HERE / (name + "-proof.json")

    def save():
        destination.write_text(json.dumps(receipt, indent=2) + "\n")

    def run(command, expected=0):
        result = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True)
        record = dict(command=command, cwd=str(root), exit=result.returncode,
                      stdout=result.stdout, stderr=result.stderr)
        receipt["commands"].append(record)
        save()
        if expected is not None and result.returncode != expected:
            raise AssertionError(record)
        return record

    def checked(label, condition):
        if not condition:
            raise AssertionError(label)
        receipt["checks"].append(label)
        save()

    def identities():
        return {p: adoption.identity(root / p) for p in manifest["files"]}

    def native(label):
        command = (["uv", "run", "--python", "3.11", "--with", "pyyaml", "python", "-B",
                    "-m", "unittest", "discover", "-s", "tests", "-v"] if name == "language" else
                   ["uv", "run", "--python", "3.12", "pytest", "-vv", "--color=no"])
        inputs = identities()
        record = run(command, expected=None)
        record["input_identities"] = inputs
        text = record["stdout"] + record["stderr"]
        if name == "language":
            outcomes = re.findall(r"^(.+? \([^\n]+\)) \.\.\. (ok|FAIL|ERROR|skipped[^\n]*)$", text, re.M)
            count = re.search(r"Ran (\d+) tests", text)
            checked(label + " lists every unittest execution", bool(count) and len(outcomes) == int(count[1]))
        else:
            outcomes = re.findall(r"^(tests/\S+) (PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\b", text, re.M)
            count = re.search(r"collected (\d+) items", text)
            checked(label + " lists every pytest item", bool(count) and len(outcomes) == int(count[1]))
        record["outcomes"] = sorted([list(k) + [v] for k, v in Counter(outcomes).items()])
        record["failure_reasons"] = re.findall(r"^E\s+.*$", text, re.M)
        path = HERE / (name + "-" + label + "-native.json")
        path.write_text(json.dumps(record, indent=2) + "\n")
        return record

    save()
    try:
        run_prepare = [sys.executable, str(HERE / "adoption.py"), "prepare", name, "--repo", str(root)]
        adoption.prepare(root, manifest)
        checked("captured working bytes match before any adoption", identities() == manifest["files"])
        # Drift in any captured source must fail before a patch target changes.
        drift_name = next(p for p, value in manifest["files"].items()
                          if value is not None and p not in bundle["changes"])
        drift = root / drift_name
        old = drift.read_bytes()
        drift.write_bytes(old + b"\nEP-04 drift canary\n")
        before_reject = identities()
        rejected = run([sys.executable, str(HERE / "adoption.py"), "apply", name,
                        "--repo", str(root)], expected=1)
        checked("drift rejection names source and changes no captured bytes",
                "Source drift: " + drift_name in rejected["stderr"] and identities() == before_reject
                and not (root / "foundation.toml").exists())
        drift.write_bytes(old)
        run([sys.executable, str(HERE / "adoption.py"), "check", name, "--repo", str(root)])
        run([sys.executable, str(HERE / "adoption.py"), "apply", name, "--repo", str(root)])
        applied = identities()
        checked("unaffected source files preserved", all(applied[p] == v for p, v in manifest["files"].items()
                                                        if p not in bundle["changes"]))
        prefix = ["uv", "run", "--python", "3.12" if name == "urcp" else "3.11", "python", str(SEF)]
        run(prefix + ["check", "--repo", str(root)])
        resumed = run(prefix + ["resume", "--repo", str(root)])
        # Public resume must transport the complete authorized section, not a substitute action.
        state = "context/SESSION_STATE.md" if name == "language" else "LIVE-IMPLEMENTATION.md"
        action = (root / state).read_text().split("## Next action\n", 1)[1].strip()
        checked("resume contains the full recorded next action", action in resumed["stdout"])
        git_before = {key: run(["git", *cmd], expected=None)["stdout"] for key, cmd in {
            "head": ["rev-parse", "--verify", "HEAD"], "index": ["ls-files", "--stage"],
            "branches": ["for-each-ref", "refs/heads/", "--format=%(refname) %(objectname)"],
        }.items()}
        checkpoint = json.loads(run(prefix + ["checkpoint", "--repo", str(root)])["stdout"])
        checked("checkpoint complete and working bytes preserved", checkpoint["status"] == "complete" and identities() == applied)
        for key, command in {
            "head": ["rev-parse", "--verify", "HEAD"], "index": ["ls-files", "--stage"],
            "branches": ["for-each-ref", "refs/heads/", "--format=%(refname) %(objectname)"],
        }.items():
            checked("checkpoint preserves " + key, run(["git", *command], expected=None)["stdout"] == git_before[key])
        snapshot = checkpoint["snapshot"]
        excluded = {v["path"] for v in snapshot["excluded"]}
        for path in set(manifest["files"]) | set(bundle["changes"]):
            if path in excluded or not (root / path).is_file():
                continue
            data = subprocess.run(["git", "show", snapshot["ref"] + ":" + path], cwd=root, capture_output=True, check=True).stdout
            if data != (root / path).read_bytes():
                raise AssertionError("Snapshot bytes differ: " + path)
        checked("snapshot stores every nonexcluded captured file exactly", True)
        receipt["checkpoint"] = checkpoint
        run([sys.executable, str(HERE / "adoption.py"), "undo", name, "--repo", str(root)])
        checked("undo restores all captured bytes and removes added manifest",
                identities() == manifest["files"] and not (root / "foundation.toml").exists())
        # Native tests can mutate their checkout. Keep that output and prepare fresh bytes at the same path.
        before = native("comparison-before")
        root.rename(work / (name + "-before-observed"))
        adoption.prepare(root, manifest)
        run([sys.executable, str(HERE / "adoption.py"), "apply", name, "--repo", str(root)])
        after = native("comparison-after")
        checked("native test IDs and outcomes unchanged", before["outcomes"] == after["outcomes"])
        checked("native exit unchanged", before["exit"] == after["exit"])
        checked("native failure reasons unchanged", before["failure_reasons"] == after["failure_reasons"])
        checked("native input changes only reviewed adoption paths", all(
            before["input_identities"][p] == after["input_identities"][p]
            for p in manifest["files"] if p not in bundle["changes"]))
        adoption.verify_source(Path(manifest["source"]), manifest)
        checked("live source bytes and HEAD remain unchanged", True)
        receipt["native_summary"] = dict(before_exit=before["exit"], after_exit=after["exit"],
                                         outcomes=dict(Counter(v[1] for v in after["outcomes"])))
        receipt["status"] = "pass"
        save()
        print(json.dumps(dict(adopter=name, status="pass", checks=receipt["checks"], native=receipt["native_summary"]), indent=2))
    except Exception as exc:
        receipt["error"] = str(exc)
        save()
        raise


if __name__ == "__main__":
    main()
