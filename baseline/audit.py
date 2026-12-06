"""Read-only fleet audit. sef-implements: C-baseline, OP-audit"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import tomllib
from urllib.request import urlopen

from kernel.sef import check, file_identities, load_manifest, project_path, state_text

ROOT = Path(__file__).resolve().parents[1]


def inspect_project(root):
    row = {"path": str(root), "issues": []}
    if not root.is_dir():
        row["issues"].append("Repository directory is missing")
        return row
    try:
        doc = load_manifest(root)
        answers = project_path(root, ".copier-answers.yml")
        if answers.is_file():
            try:
                import yaml
            except ImportError as exc:
                raise ValueError("Reading Copier answers requires PyYAML") from exc
            data = yaml.safe_load(answers.read_text())
            row["baseline_version"] = data.get("baseline_version") if isinstance(data, dict) else None
            if not row["baseline_version"]:
                row["issues"].append("Copier answers lack baseline_version")
        else:
            row["baseline_version"] = None
            row["issues"].append("Missing Copier adoption metadata")
        target = (ROOT / "baseline/BASELINE_VERSION").read_text().strip()
        row["target_version"] = target
        row["upgrade_available"] = None if row["baseline_version"] is None else row["baseline_version"] != target
        if "version" in doc.get("foundation", {}):
            row["issues"].append("Legacy duplicate foundation.version; reviewed migration required")
        row["check_errors"] = check(root)
        row["issues"].extend(row["check_errors"])
        state, text = state_text(root, doc)
        row["state_age_seconds"] = max(0, time.time() - state.stat().st_mtime)
        row["state_freshness"] = "unknown: no matching identity observation"
        observation = root / ".sef/local/observation.json"
        if not observation.resolve().is_relative_to(root):
            raise ValueError("Observation path escapes project")
        if observation.is_file():
            previous = json.loads(observation.read_text())
            identity = previous.get("state", {})
            if (identity.get("path") == doc["roles"]["state"] and
                    identity.get("sha256") == hashlib.sha256(text.encode()).hexdigest()):
                current = file_identities(root)
                current.pop(doc["roles"]["state"], None)
                baseline = previous["baseline"]
                row["changed_paths"] = sorted(n for n in current.keys() | baseline.keys()
                                               if current.get(n) != baseline.get(n))
                row["state_freshness"] = "stale" if row["changed_paths"] else "current"
        row["age_policy"] = "Age is informational; no age cutoff is configured"
    except Exception as exc:
        row["issues"].append(type(exc).__name__ + ": " + str(exc))
    return row


def upstream(offline):
    from kernel.change import OPENSPEC
    from kernel.graph import PROVIDER_VERSION
    import re
    pin = re.search(r'copier==([0-9.]+)', (ROOT / "baseline/render.py").read_text()).group(1)
    contracts = (("copier", pin, "https://pypi.org/pypi/copier/json"),
                 ("code-review-graph", PROVIDER_VERSION, "https://pypi.org/pypi/code-review-graph/json"),
                 ("openspec", OPENSPEC.rsplit("@", 1)[1], "https://registry.npmjs.org/@fission-ai%2fopenspec/latest"))
    rows = []
    for name, pinned, url in contracts:
        row = {"tool": name, "pinned": pinned, "source": url}
        if offline:
            row["lookup"] = "unavailable: explicitly offline"
        else:
            try:
                with urlopen(url) as response:
                    data = json.load(response)
                row["available"] = data["info"]["version"] if "info" in data else data["version"]
                row["differs_from_pin"] = row["available"] != pinned
                row["lookup"] = "observed"
            except Exception as exc:
                row["lookup"] = "unavailable: " + type(exc).__name__ + ": " + str(exc)
        rows.append(row)
    return rows


def run(args, root):
    if args.all:
        registry = Path(args.registry).resolve()
        document = tomllib.loads(registry.read_text())
        paths = document.get("repositories")
        if not isinstance(paths, list) or not paths or not all(isinstance(p, str) for p in paths):
            raise ValueError("registry.toml requires a nonempty repositories path list")
        roots = [(registry.parent / p).resolve() for p in paths]
    else:
        roots = [root]
    rows = [inspect_project(path) for path in roots]
    report = {"observed_at": datetime.now(timezone.utc).isoformat(), "repositories": rows,
              "upstream": upstream(args.offline), "read_only": True}
    failed = any(row["issues"] or row.get("upgrade_available") or row.get("state_freshness") == "stale" for row in rows)
    return report, int(failed)


def register(subs):
    parser = subs.add_parser("audit", help="Inspect registered projects without changing them")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--registry", default=str(ROOT / "registry.toml"))
    parser.add_argument("--offline", action="store_true", help="Report upstream lookup as unavailable")
