#!/usr/bin/env python3
"""Forced-consumption (Per-Protocol) A11 graph context evaluation.

Measures what EP-05's optional CLI prompt could not: when sef context and sef impact
are actually consumed on the frozen A11 tasks, do the bounded packets achieve 100%
gold-file recall, 100% contrast separation, and planner criterion completion at a
fraction of plain exploration's file reads and tokens?

sef-implements: C-query, C-evidence
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from typing import Any

REPO = Path(__file__).resolve().parents[1]
SEF = REPO / "sef"
DEFAULT_CRITERIA = REPO / "development/evidence/ep05/a11-criteria.json"
DEFAULT_EP05_AUDIT = REPO / "development/evidence/ep05/a11-audit.json"

TASK_TARGETS = {
    "schema": {
        "target": "src/urcp/contracts/models.py",
        "gold_files": [
            "src/urcp/contracts/models.py",
            "src/urcp/contracts/registry.py",
            "src/urcp/impact/semantic.py",
            "tests/unit/test_l1_1_contracts.py",
        ],
        "excluded_files": [
            "src/urcp/plugins/web.py",
        ],
    },
    "contrast": {
        "target": "src/urcp/plugins/web.py",
        "gold_files": [
            "src/urcp/plugins/web.py",
            "src/urcp/plugins/registry.py",
        ],
        "excluded_files": [
            "src/urcp/contracts/models.py",
            "src/urcp/contracts/registry.py",
            "src/urcp/impact/semantic.py",
        ],
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def run_sef(snapshot: Path, *args: str) -> dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, str(SEF), *args, "--repo", str(snapshot)],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def evaluate_packets(
    snapshot: Path,
    criteria_path: Path = DEFAULT_CRITERIA,
    ep05_audit_path: Path | None = DEFAULT_EP05_AUDIT,
    budget_bytes: int = 48560,
    task_targets: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    targets = task_targets or TASK_TARGETS
    criteria = json.loads(criteria_path.read_text(encoding="utf-8"))
    plain_baselines: dict[str, dict[str, Any]] = {}
    if ep05_audit_path and ep05_audit_path.is_file():
        ep05 = json.loads(ep05_audit_path.read_text(encoding="utf-8"))
        for row in ep05.get("runs", []):
            if row.get("mode") == "plain":
                plain_baselines[row["task"]] = {
                    "unique_files_read": row["unique_files_read"],
                    "production_python_files_read": row["production_python_files_read"],
                    "total_tokens": row["total_tokens"],
                }

    index_info = run_sef(snapshot, "index")
    task_reports: list[dict[str, Any]] = []
    for task in criteria["tasks"]:
        tid = task["id"]
        spec = targets[tid]
        context_pkt = run_sef(
            snapshot,
            "context",
            spec["target"],
            "--task",
            task["prompt"],
            "--budget-bytes",
            str(budget_bytes),
        )
        impact_pkt = run_sef(snapshot, "impact", spec["target"])
        context_raw = json.dumps(context_pkt, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        files_read: list[str] = context_pkt["OPEN"][-1]["source_files_read"]
        read_set = set(files_read)

        gold = spec["gold_files"]
        excluded = spec["excluded_files"]
        gold_hits = [g for g in gold if g in read_set]
        excluded_hits = [e for e in excluded if e in read_set]
        prod_py = sum(1 for p in files_read if p.startswith("src/") and p.endswith(".py"))

        row_out: dict[str, Any] = {
            "task": tid,
            "target": spec["target"],
            "budget_bytes": budget_bytes,
            "packet_bytes": len(context_raw),
            "unique_files_read": len(files_read),
            "production_python_files_read": prod_py,
            "files_read": files_read,
            "impact_targets": [r["node"]["id"] for r in impact_pkt.get("impact", [])],
            "gold_files": gold,
            "gold_hits": gold_hits,
            "gold_recall": len(gold_hits) / len(gold) if gold else 1.0,
            "excluded_files": excluded,
            "excluded_contaminations": excluded_hits,
            "contrast_clean": len(excluded_hits) == 0,
            "context_packet": context_pkt,
        }
        if tid in plain_baselines:
            base = plain_baselines[tid]
            row_out["ep05_plain_baseline"] = base
            row_out["file_read_reduction_ratio"] = round(
                1.0 - (len(files_read) / base["unique_files_read"]), 4
            )
        task_reports.append(row_out)

    all_recall = all(r["gold_recall"] == 1.0 and r["contrast_clean"] for r in task_reports)
    return {
        "protocol": "A11-per-protocol-forced-consumption",
        "criteria_sha256": sha256_bytes(criteria_path.read_bytes()),
        "index": {k: index_info[k] for k in ("sources", "nodes", "edges", "provider", "provider_version") if k in index_info},
        "packet_gate_pass": all_recall,
        "tasks": task_reports,
    }


def check_planner_answer(task_id: str, text: str) -> dict[str, bool]:
    low = text.lower()
    if task_id == "schema":
        return {
            "cites_models_py_and_forbid": ("models.py" in low and "forbid" in low),
            "uses_per_instance_empty_list_default": ("default_factory=list" in low or "default_factory" in low or "[]" in low),
            "identifies_registry_load_and_model_validate": ("registry.py" in low and "load" in low and "model_validate" in low),
            "separates_semantic_status_from_owners": ("semantic.py" in low and "status" in low),
            "cites_native_contract_tests": ("test_l1_1_contracts.py" in low),
        }
    return {
        "cites_web_py_and_plugin_registry": ("web.py" in low and "registry.py" in low),
        "keeps_change_docstring_only": ("docstring" in low),
        "no_contract_model_or_semantic_changes": ("models.py" in low or "contract" in low) and ("no change" in low or "not change" in low or "unchanged" in low or "does not" in low or "need not" in low),
        "separates_static_inspection_from_runtime": ("runtime" in low or "static" in low or "import" in low or "not run" in low or "read-only" in low),
    }


def run_planner_with_offload(report: dict[str, Any], criteria_path: Path) -> None:
    criteria = json.loads(criteria_path.read_text(encoding="utf-8"))
    prompt_map = {t["id"]: t["prompt"] for t in criteria["tasks"]}
    for row in report["tasks"]:
        tid = row["task"]
        pkt_text = json.dumps(row["context_packet"], indent=2)
        planner_prompt = (
            f"{prompt_map[tid]}\n\n"
            "You are operating in forced-graph-consumption mode. Answer ONLY from the pre-assembled "
            "`sef context` packet below (do not assume any uninspected files or runtime execution). "
            "Cite exact file paths from the packet, state compatibility and static-vs-runtime limits clearly.\n\n"
            f"=== SEF CONTEXT PACKET ===\n{pkt_text}\n"
        )
        proc = subprocess.run(
            ["offload", "ask", "-k", "reason", "--max-tokens", "2048", planner_prompt],
            capture_output=True,
            text=True,
            check=True,
        )
        answer = proc.stdout.strip()
        checks = check_planner_answer(tid, answer)
        row["planner"] = {
            "runner": "offload (qwen4-35b-a3b, reasoning=high, zero extra file reads)",
            "stderr_metrics": proc.stderr.strip(),
            "criteria_checks": checks,
            "all_criteria_met": all(checks.values()),
            "answer": answer,
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run forced-consumption A11 graph evaluation.")
    parser.add_argument("--snapshot", type=Path, required=True, help="Path to indexed target repository snapshot")
    parser.add_argument("--criteria", type=Path, default=DEFAULT_CRITERIA)
    parser.add_argument("--budget-bytes", type=int, default=48560)
    parser.add_argument("--run-planner", action="store_true", help="Execute forced-packet planner runs via offload")
    parser.add_argument("--output", type=Path, default=None, help="Write JSON receipt (omitting raw packet text)")
    args = parser.parse_args(argv)

    report = evaluate_packets(args.snapshot.resolve(), args.criteria.resolve(), budget_bytes=args.budget_bytes)
    if args.run_planner:
        run_planner_with_offload(report, args.criteria.resolve())

    for row in report["tasks"]:
        row.pop("context_packet", None)

    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    ok = report["packet_gate_pass"] and all(
        row.get("planner", {}).get("all_criteria_met", True) for row in report["tasks"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
