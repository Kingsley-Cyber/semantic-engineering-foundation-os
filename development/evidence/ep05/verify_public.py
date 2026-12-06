"""Exercise the public graph path on captured URCP bytes, without changing live URCP."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(output):
    capture = json.loads((HERE / "source.json").read_text())
    native = Path(capture["destination"])
    records = []
    with tempfile.TemporaryDirectory(prefix="sef-ep05-public-") as temporary:
        root = Path(temporary).resolve()
        for name, expected in capture["files"].items():
            data = (native / name).read_bytes()
            assert sha(data) == expected, name
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        patch = REPO / "development/adoption/ep04/urcp.patch"
        subprocess.run(["git", "-C", str(root), "apply", str(patch)], check=True)

        def cli(command, *args, expected=0):
            argv = [sys.executable, str(REPO / "sef"), command, "--repo", str(root), *args]
            proc = subprocess.run(argv, capture_output=True, text=True)
            records.append({"argv": argv, "exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr})
            assert proc.returncode == expected, records[-1]
            return proc

        cli("index")
        database = root / ".sef/local/graph.sqlite"
        def rows():
            with sqlite3.connect(database) as db:
                return list(db.iterdump())
        original = rows()
        cli("index")
        assert rows() == original, "Rebuild changed normalized rows"
        overview = json.loads(cli("overview").stdout)
        assert overview["fresh"] and overview["optional"]
        schema, contrast = "src/urcp/contracts/models.py", "src/urcp/plugins/web.py"
        importers = {name for name in capture["files"] if name.endswith(".py")
                     and "from urcp.contracts.models import" in (root / name).read_text()}
        bakeoff = json.loads((HERE / "bakeoff.json").read_text())
        assert importers == {row["source"] for row in bakeoff["graft-schema-raw"]}
        impact = json.loads(cli("impact", schema).stdout)
        assert {r["node"]["path"] for r in impact["impact"]} == importers
        unrelated = json.loads(cli("impact", contrast).stdout)
        assert importers.isdisjoint({r["node"]["path"] for r in unrelated["impact"]})
        consumers = json.loads(cli("consumers", schema).stdout)
        assert {e["s"] for e in consumers["consumers"]} == {"F:" + p for p in importers}
        assert json.loads(cli("explain", "Contract").stdout)["node"]["path"] == schema
        relationships = cli("relationships", schema)
        assert "LIVE-IMPLEMENTATION.md" in cli("resume").stdout
        assert "missing_roles" in json.loads(cli("gaps").stdout)
        for row in impact["impact"]:
            for edge in row["via"]:
                assert edge["reliability"] == "extracted"
                assert edge["provider_kind"] == "IMPORTS_FROM"
                assert edge["source_hash"] == sha((root / edge["source"]).read_bytes())
                assert schema in edge["supports"]

        task = json.loads((HERE / "a11-criteria.json").read_text())["tasks"][0]["prompt"]
        failure = cli("context", schema, "--task", task, "--budget-bytes", "0", expected=1)
        required = int(re.search(r"required_bytes=(\d+)", failure.stderr)[1])
        # Measured mandatory output plus the serialized direct-consumer sources and relationships.
        allowance = sum(len(json.dumps((root / p).read_text(), ensure_ascii=False).encode()) for p in importers)
        budget = required + allowance + len(relationships.stdout.encode())
        context = cli("context", schema, "--task", task, "--budget-bytes", str(budget)).stdout
        assert len(context.encode()) <= budget
        assert context == cli("context", schema, "--task", task, "--budget-bytes", str(budget)).stdout
        package = json.loads(context)
        assert set(package) == {"TASK", "AUTHORITY", "SEMANTICS", "ARCHITECTURE", "CODE", "IMPACT", "OPEN"}
        read = set(package["OPEN"][-1]["source_files_read"])
        assert schema in read and "src/urcp/contracts/registry.py" in read
        for group in package.values():
            if isinstance(group, list):
                for entry in group:
                    if "source" in entry:
                        assert entry["sha256"] == sha((root / entry["source"]).read_bytes())
        for name, expected in capture["files"].items():
            if name.endswith(".py"):
                assert sha((root / name).read_bytes()) == expected, "Native source changed: " + name
        before = (root / schema).read_bytes()
        (root / schema).write_bytes(before + b"\n# Scratch freshness probe.\n")
        stale = json.loads(cli("impact", schema, expected=1).stdout)
        assert not stale["fresh"]
        assert all(e["reliability"] == "stale" for row in stale["impact"] for e in row["via"])
        cli("context", schema, "--task", task, "--budget-bytes", str(budget), expected=1)
        cli("index")
        assert json.loads(cli("impact", schema).stdout)["fresh"]
        (root / schema).write_bytes(before)
        cli("index")
        assert rows() == original

    receipt = {"result": "PASS", "source_receipt_sha256": sha((HERE / "source.json").read_bytes()),
               "adoption_patch_sha256": sha(patch.read_bytes()), "schema_importers": sorted(importers),
               "context_bytes": len(context.encode()), "context_budget_bytes": budget,
               "budget_derivation": {"required_package_bytes": required, "serialized_consumer_bytes": allowance,
                                     "relationship_output_bytes": len(relationships.stdout.encode())},
               "context_sources": sorted(read), "commands": records,
               "scope": "Static dependency, public integration, reproducibility and freshness; no runtime or A11 planning claim"}
    Path(output).write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"PASS: {len(importers)} real schema importers, unrelated contrast, reproducible index, stale rejection; context {len(context.encode())}/{budget} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    verify(parser.parse_args().output)
