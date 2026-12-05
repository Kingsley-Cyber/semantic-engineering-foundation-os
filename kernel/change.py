"""OpenSpec proposal capture with source-backed SEF impact.

sef-implements: C-intake, OP-change-propose
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from kernel import graph
from kernel.sef import KernelError, load_manifest, local_dir, project_path

OPENSPEC = "@fission-ai/openspec@2.3.0"
ACTIONS = {
    "independent addition": "continue current work",
    "critical correction": "pause affected work as soon as it is received",
    "compatible extension": "integrate at the next checkpoint",
    "future possibility": "keep in the discovery backlog",
}


def propose(args, root):
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", args.name):
        raise KernelError("Change name must be lowercase kebab-case")
    for field in ("delta", "compatibility", "urgency"):
        if not getattr(args, field).strip():
            raise KernelError(f"{field} must describe the proposed change")
    manifest = load_manifest(root)
    source = project_path(root, args.source)
    plan = project_path(root, args.plan)
    config = project_path(root, "openspec/config.yaml")
    destination = project_path(root, "openspec/changes/" + args.name)
    if destination.exists() or destination.is_symlink():
        raise KernelError("Change already exists; preserve its history and choose a new identity")
    if not config.is_file():
        raise KernelError("OpenSpec config is missing; initialize the development_harness baseline")
    for path in (source, plan, config):
        if not path.is_file() or path.is_symlink():
            raise KernelError(f"Expected a regular project file: {path.relative_to(root)}")
    index = graph.Index(root)
    if not index.status()["fresh"]:
        raise KernelError("Graph is stale; run sef index before proposing: " + graph.encode(index.status()))
    plan_name = plan.relative_to(root).as_posix()
    source_name = source.relative_to(root).as_posix()
    if plan_name not in graph.mapped_files(manifest["roles"], index.hashes, "plan"):
        raise KernelError("Plan must belong to the manifest's plan role")
    if source_name not in index.hashes:
        raise KernelError("Change source must be included in the current source index")
    targets = sorted({index.resolve(query) for query in args.target})
    affected = {nid: index.impact(nid) for nid in targets}
    original = source.read_bytes()
    previous_plan = plan.read_bytes()
    receipt = {
        "status": "proposed", "classification": args.classification,
        "action": ACTIONS[args.classification], "semantic_delta": args.delta,
        "compatibility": args.compatibility, "urgency": args.urgency,
        "source": {"path": source_name, "sha256": graph.digest(original)},
        "plan": {"path": plan_name, "sha256": graph.digest(previous_plan)},
        "targets": targets, "impact": affected, "indexed_sources": index.hashes,
        "provider": index.meta["provider"], "provider_version": index.meta["provider_version"],
        "limits": "Declared and extracted relationships are impact candidates, not execution or owner acceptance.",
    }
    # OpenSpec owns creation and schema metadata. Stage first so provider failure publishes no partial proposal.
    with tempfile.TemporaryDirectory(prefix="proposal-", dir=local_dir(root)) as temporary:
        staging = Path(temporary)
        (staging / "openspec").mkdir()
        (staging / "openspec/config.yaml").write_bytes(config.read_bytes())
        env = dict(os.environ)
        env.setdefault("npm_config_cache", str(local_dir(root) / "npm-cache"))
        env["OPENSPEC_TELEMETRY"] = "0"
        argv = ["npx", "--yes", OPENSPEC, "new", "change", args.name, "--schema", "spec-driven", "--json"]
        proc = subprocess.run(argv, cwd=staging, env=env, capture_output=True, text=True)
        if proc.returncode:
            raise KernelError("OpenSpec creation failed: " + proc.stdout + proc.stderr)
        created = staging / "openspec/changes" / args.name
        if not (created / ".openspec.yaml").is_file():
            raise KernelError("OpenSpec did not create the expected change metadata")
        receipt["openspec"] = {"argv": argv, "exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
        (created / "source.txt").write_bytes(original)
        (created / "previous-plan.md").write_bytes(previous_plan)
        (created / "impact.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
        (created / "proposal.md").write_text(
            f"## Why\n\n{args.delta}\n\n"
            "Verbatim input: [source.txt](source.txt). Interpretation and classification remain proposed.\n\n"
            f"## What Changes\n\n{args.delta}\n\n"
            "## Capabilities\n\nDefine domain spec deltas before implementation.\n\n"
            f"## Impact\n\nSee [design.md](design.md) and [impact.json](impact.json).\n"
        )
        candidates = sorted({nid for nid in targets} | {
            row["node"]["id"] for rows in affected.values() for row in rows})
        (created / "design.md").write_text(
            "## Context\n\nSource identity and graph support hashes: [impact.json](impact.json).\n"
            "Prior plan: [previous-plan.md](previous-plan.md).\n\n"
            f"## Proposed classification\n\n{args.classification}: {ACTIONS[args.classification]}.\n\n"
            f"Compatibility: {args.compatibility}\n\nUrgency: {args.urgency}\n\n"
            "## Affected candidates\n\n" + "\n".join(f"- `{nid}`" for nid in candidates) + "\n\n"
            "## Reconciliation\n\nReview requirements, contracts, code and evidence against the source.\n"
            "Record authorized acceptance changes, preserved work and the revised plan at the stated checkpoint.\n"
            "This proposal does not accept a decision or revise the active plan.\n"
        )
        if {name: graph.digest(data) for name, data in graph.sources(root).items()} != index.hashes:
            raise KernelError("Sources changed during proposal creation; re-index and review before retrying")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.mkdir()  # Exclusive claim; duplicate identities can never overwrite history.
        incomplete = destination / "INCOMPLETE"
        incomplete.write_text("Interrupted publication: preserve this directory and inspect the staged artifacts before reuse.\n")
        shutil.copytree(created, destination, dirs_exist_ok=True)
        incomplete.unlink()
    return {"path": destination.relative_to(root).as_posix(), "status": "proposed",
            "classification": args.classification, "action": ACTIONS[args.classification], "targets": targets}


def register(subs):
    change = subs.add_parser("change", help="OpenSpec change proposals with SEF impact")
    commands = change.add_subparsers(dest="change_command", required=True)
    proposal = commands.add_parser("propose")
    proposal.add_argument("name")
    proposal.add_argument("--repo", default=".")
    proposal.add_argument("--source", required=True, help="Project-relative file containing verbatim input")
    proposal.add_argument("--plan", required=True, help="Existing mapped plan to preserve")
    proposal.add_argument("--target", action="append", required=True, help="Affected graph reference; repeat as needed")
    proposal.add_argument("--classification", choices=tuple(ACTIONS), required=True)
    proposal.add_argument("--delta", required=True)
    proposal.add_argument("--compatibility", required=True)
    proposal.add_argument("--urgency", required=True)
