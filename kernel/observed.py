"""Immutable command receipts and explicit mechanical workflow comparisons."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from kernel.sef import KernelError, project_path

COMMANDS = ("observe", "flow", "drift")
STORE = ".sef/observations"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):
        raise KernelError(f"Invalid observation identifier: {value!r}")
    return value


def archive_path(root, relative):
    path = root / STORE
    for part in Path(STORE).parts + Path(relative).parts:
        if part in {"..", "/"}:
            raise KernelError("Invalid observation archive path")
    target = path / relative
    for component in (target, *target.parents):
        if component == root:
            break
        if component.is_symlink():
            raise KernelError(f"Observation archive cannot contain symlinks: {component}")
    if not target.resolve().is_relative_to(root):
        raise KernelError("Observation archive escapes repository")
    return target


def strings(value):
    return isinstance(value, list) and bool(value) and all(isinstance(x, str) and x for x in value)


def contract_from(data, root):
    doc = json.loads(data)
    if not isinstance(doc, dict) or type(doc.get("format")) is not int or doc["format"] != 1:
        raise KernelError("Observed contract requires format 1")
    identifier(doc.get("id"))
    if not strings(doc.get("authority")) or not isinstance(doc.get("scope"), str) or not doc["scope"]:
        raise KernelError("Observed contract requires authority paths and explicit scope")
    if not isinstance(doc.get("steps"), list) or not doc["steps"]:
        raise KernelError("Observed contract requires ordered steps")
    ids = set()
    for step in doc["steps"]:
        if not isinstance(step, dict):
            raise KernelError("Invalid observed step")
        sid = identifier(step.get("id"))
        if sid in ids:
            raise KernelError("Duplicate observed step identifier")
        ids.add(sid)
        expected = step.get("expected")
        if (not strings(step.get("argv_prefix")) or not strings(step.get("implementation"))
                or not isinstance(expected, dict) or set(expected) != {"exit", "answer_present"}
                or type(expected["exit"]) is not int or type(expected["answer_present"]) is not bool):
            raise KernelError("Steps require argv_prefix, implementation, integer exit and boolean answer_present")
        for name in step["implementation"]:
            project_path(root, name)
    for name in doc["authority"]:
        project_path(root, name)
    return doc


def receipt_from(data):
    receipt = json.loads(data)
    if (not isinstance(receipt, dict) or not strings(receipt.get("argv"))
            or type(receipt.get("exit")) is not int
            or type(receipt.get("answer_present")) is not bool
            or not isinstance(receipt.get("status"), str) or not receipt["status"]):
        raise KernelError("Receipt requires argv, integer exit, boolean answer_present and original status")
    return receipt


def source_bytes(root, name):
    path = project_path(root, name)
    if path.is_symlink():
        raise KernelError(f"Observation source must be a regular file: {name}")
    return path.read_bytes()


def source_hash(root, name):
    path = project_path(root, name)
    return digest(source_bytes(root, name)) if path.is_file() else None


def ingest(root, run, contract, receipts):
    identifier(run)
    raw_contract = source_bytes(root, contract)
    doc = contract_from(raw_contract, root)
    blobs = {digest(raw_contract): raw_contract}

    def reference(name, data):
        sha = digest(data)
        blobs[sha] = data
        return {"path": name, "sha256": sha}

    events = []
    for name in receipts:
        data = source_bytes(root, name)
        receipt_from(data)
        ref = reference(name, data)
        if any(item["sha256"] == ref["sha256"] for item in events):
            raise KernelError("Duplicate receipt identity in one run")
        events.append(ref)
    names = set(doc["authority"]) | {p for step in doc["steps"] for p in step["implementation"]}
    record = {"format": 1, "run": run, "contract": reference(contract, raw_contract),
              "receipts": events, "static_at_ingestion": {p: source_hash(root, p) for p in sorted(names)}}
    serialized = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
    destination = archive_path(root, run)
    if destination.exists():
        existing, _, _ = read_run(root, run)
        if existing != record:
            raise KernelError(f"Conflicting observation identity: {run}; previous archive retained")
        return {"run": run, "ingested": False, "archive": f"{STORE}/{run}", "events": len(events)}
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".ingest-", dir=destination.parent) as temp:
        staged = Path(temp) / run
        staged.mkdir()
        for sha, data in blobs.items():
            (staged / (sha + ".json")).write_bytes(data)
        (staged / "manifest.json").write_bytes(serialized)
        # Reject concurrent changes before publishing the immutable directory.
        if any(source_hash(root, ref["path"]) != ref["sha256"] for ref in [record["contract"], *events]):
            raise KernelError("Observation sources changed during ingestion")
        if any(source_hash(root, p) != sha for p, sha in record["static_at_ingestion"].items()):
            raise KernelError("Static references changed during ingestion")
        os.rename(staged, destination)
    return {"run": run, "ingested": True, "archive": f"{STORE}/{run}", "events": len(events)}


def read_run(root, run):
    identifier(run)
    manifest = archive_path(root, f"{run}/manifest.json")
    if not manifest.exists():
        return None, None, []
    record = json.loads(manifest.read_bytes())
    if (not isinstance(record, dict) or record.get("format") != 1 or record.get("run") != run
            or not isinstance(record.get("receipts"), list)
            or not isinstance(record.get("static_at_ingestion"), dict)):
        raise KernelError(f"Invalid observation manifest: {run}")

    def read(ref):
        if (not isinstance(ref, dict) or set(ref) != {"path", "sha256"}
                or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", ref["sha256"])):
            raise KernelError(f"Invalid observation reference: {run}")
        project_path(root, ref["path"])
        data = archive_path(root, f"{run}/{ref['sha256']}.json").read_bytes()
        if digest(data) != ref["sha256"]:
            raise KernelError(f"Changed archived observation bytes: {run}")
        return data

    doc = contract_from(read(record.get("contract")), root)
    receipts = [receipt_from(read(ref)) for ref in record["receipts"]]
    if len({ref["sha256"] for ref in record["receipts"]}) != len(receipts):
        raise KernelError(f"Duplicate receipt identity in archived run: {run}")
    names = set(doc["authority"]) | {p for step in doc["steps"] for p in step["implementation"]}
    if set(record["static_at_ingestion"]) != names:
        raise KernelError(f"Invalid static observation references: {run}")
    for sha in record["static_at_ingestion"].values():
        if sha is not None and (not isinstance(sha, str) or not re.fullmatch(r"[a-f0-9]{64}", sha)):
            raise KernelError(f"Invalid static identity: {run}")
    return record, doc, receipts


def flow(root, run):
    record, doc, receipts = read_run(root, run)
    if record is None:
        return {"run": run, "comparison": "unknown", "issues": ["No archived observation"], "events": []}
    identities = dict(record["static_at_ingestion"])
    identities.update({ref["path"]: ref["sha256"] for ref in [record["contract"], *record["receipts"]]})
    changed = sorted(p for p, sha in identities.items() if source_hash(root, p) != sha)
    steps, issues, events = [], [], []
    for position, receipt in enumerate(receipts):
        ref = record["receipts"][position]
        events.append({"position": position, "source": ref, "receipt": receipt,
                       "archive": f"{STORE}/{run}/{ref['sha256']}.json"})
    for position, step in enumerate(doc["steps"]):
        event = events[position] if position < len(events) else None
        differences = []
        if event is not None:
            actual = event["receipt"]
            if actual["argv"][:len(step["argv_prefix"])] != step["argv_prefix"]:
                differences.append("argv_prefix differs")
            differences.extend(f"{key}: expected {value!r}, observed {actual[key]!r}"
                               for key, value in step["expected"].items() if actual[key] != value)
        state = "unknown" if event is None else "mismatch" if differences else "match"
        static = [{"path": p, "present": (root / p).is_file(),
                   "sha256_at_ingestion": record["static_at_ingestion"][p],
                   "historical_execution_identity": "unknown"} for p in step["implementation"]]
        if any(not item["present"] for item in static) or any(record["static_at_ingestion"][p] is None for p in doc["authority"]):
            if state == "match":
                state = "unknown"
            differences.append("Missing static implementation or authority reference")
        steps.append({"id": step["id"], "intended": step, "implemented": static, "observed": event,
                      "comparison": state, "differences": differences})
    if len(events) > len(steps):
        issues.append("Unexpected receipts after the declared sequence")
    comparison = ("stale" if changed else "mismatch" if issues or any(s["comparison"] == "mismatch" for s in steps)
                  else "unknown" if any(s["comparison"] == "unknown" for s in steps) else "match")
    return {"run": run, "contract": record["contract"], "scope": doc["scope"], "authority": doc["authority"],
            "comparison": comparison, "changed": changed, "issues": issues, "steps": steps, "events": events,
            "historical_execution_identity": "unknown", "semantic_acceptance": "not evaluated"}


def archive_sources(root):
    directory = archive_path(root, "")
    result = {}
    if directory.exists():
        for run in sorted(directory.iterdir()):
            if run.name.startswith(".ingest-"):
                continue
            record, _, _ = read_run(root, run.name)
            if record is None:
                raise KernelError(f"Incomplete observation archive: {run.name}")
            for path in sorted(run.iterdir()):
                safe = archive_path(root, f"{run.name}/{path.name}")
                result[safe.relative_to(root).as_posix()] = safe.read_bytes()
            # Explicit imports retain freshness inputs even when Git ignores their original paths.
            names = set(record["static_at_ingestion"])
            names.update(ref["path"] for ref in [record["contract"], *record["receipts"]])
            for name in names:
                if project_path(root, name).is_file():
                    result[name] = source_bytes(root, name)
    return result


def graph_records(root):
    directory = archive_path(root, "")
    if not directory.exists():
        return [], []
    nodes, edges = [], []
    for path in sorted(directory.iterdir()):
        if path.name.startswith(".ingest-"):
            continue
        result = flow(root, path.name)
        record, _, _ = read_run(root, path.name)
        contract_path = f"{STORE}/{path.name}/{record['contract']['sha256']}.json"
        supports = {record["contract"]["path"]: record["contract"]["sha256"], **record["static_at_ingestion"]}
        for step in result["steps"]:
            nid = f"OBS:{path.name}:step:{step['id']}"
            nodes.append({"id": nid, "kind": "Workflow", "title": step["id"], "origin": "declared",
                          "status": "authored", "source": contract_path, "subjects": supports})
            for item in step["implemented"]:
                edges.append(("F:" + item["path"], nid, "implements", contract_path, "declared", {}))
        for event in result["events"]:
            nid = f"OBS:{path.name}:event:{event['position']}"
            subjects = dict(supports, **{event["source"]["path"]: event["source"]["sha256"]})
            reliability = "stale" if result["comparison"] == "stale" else "observed"
            nodes.append({"id": nid, "kind": "Evidence", "title": f"{path.name} receipt {event['position']}",
                          "origin": "observed", "reliability": reliability, "graph_view": "execution",
                          "status": event["receipt"]["status"], "cmd": event["receipt"]["argv"],
                          "exit": event["receipt"]["exit"], "subjects": subjects, "source": event["archive"]})
            if event["position"] < len(result["steps"]):
                step = result["steps"][event["position"]]
                edges.append((nid, f"OBS:{path.name}:step:{step['id']}", "observes", event["archive"], reliability,
                              {"comparison": step["comparison"], "exit": event["receipt"]["exit"],
                               "supporting_event": event["position"], "status": event["receipt"]["status"]}))
    return nodes, edges


def check_runs(root, runs):
    errors = []
    if not runs:
        errors.append("Observed runs is empty")
    for run in runs:
        try:
            result = flow(root, run)
            if result["comparison"] != "match":
                errors.append(f"Observed run {run}: {result['comparison']}; inspect sef drift {run}")
        except (KernelError, OSError, ValueError) as exc:
            errors.append(f"Observed run {run}: invalid evidence: {exc}")
    return errors


def register(subs):
    for command in COMMANDS:
        parser = subs.add_parser(command, help="Source-backed command receipt " + command)
        parser.add_argument("run")
        parser.add_argument("--repo", default=".")
        if command == "observe":
            parser.add_argument("--contract", required=True)
            parser.add_argument("--receipt", action="append", default=[])


def dispatch(args, root):
    if args.command == "observe":
        return ingest(root, args.run, args.contract, args.receipt), 0
    result = flow(root, args.run)
    return result, int(result["comparison"] != "match") if args.command == "drift" else 0
