"""Deterministic project continuity.

sef-implements: C-kernel
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tomllib

STATE_SECTIONS = (
    "Owner task", "Authority", "Constraints", "Decisions", "Rationale", "Assumptions",
    "Completed work and evidence", "Remaining gaps", "Current phase", "Next action", "Stop conditions",
)
DEFAULT_ROLES = {
    "authority": ["GOALS.md", "governance"],
    "plan": ["development/PLANS.md", "development/active"],
    "decisions": ["development/DECISIONS.md"],
    "traceability": ["development/TRACEABILITY.md"],
    "evidence": ["development/evidence"],
    "checklist": ["governance/CHECKLIST.md"],
    "failures": ["development/FAILURES.md"],
}


class KernelError(Exception):
    pass


def project_path(root: Path, name: str) -> Path:
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or not name or path == Path("."):
        raise KernelError(f"Expected a project-relative path: {name!r}")
    result = root / path
    if not result.resolve().is_relative_to(root):
        raise KernelError(f"Path escapes project: {name}")
    if path.parts[0] in {".git", ".sef"}:
        raise KernelError(f"Role cannot use local or Git metadata: {name}")
    return result


def git(root: Path, *args: str, env=None, data=None, check=True):
    proc = subprocess.run(["git", "-C", str(root), *args], input=data,
                          capture_output=True, env=env)
    if check and proc.returncode:
        raise KernelError(proc.stderr.decode(errors="replace").strip())
    return proc


def load_manifest(root: Path) -> dict:
    path = project_path(root, "foundation.toml")
    if not path.is_file():
        raise KernelError("No foundation.toml; run sef init.")
    doc = tomllib.loads(path.read_text())
    if doc.get("version") != 1:
        raise KernelError("foundation.toml requires version = 1")
    roles = doc.get("roles", {})
    if not isinstance(roles, dict) or not isinstance(roles.get("state"), str):
        raise KernelError("roles.state must name one authoritative file")
    for role, paths in roles.items():
        paths = [paths] if isinstance(paths, str) else paths
        if not isinstance(paths, list) or not paths or not all(isinstance(x, str) for x in paths):
            raise KernelError(f"Invalid role mapping: {role}")
        for name in paths:
            project_path(root, name)
    return doc


def role_paths(doc: dict, role: str) -> list[str]:
    value = doc["roles"].get(role, [])
    return [value] if isinstance(value, str) else value


def sections(text: str) -> dict[str, str]:
    result = {}
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", text, re.M))
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = re.sub(r"<!--.*?-->", "", text[match.end():end], flags=re.S).strip()
        result[match[1].casefold()] = body
    return result


def existing_systems(root: Path) -> list[str]:
    pointers = []
    if (root / ".control").is_dir():
        pointers.append("URCP .control/: use harness handoff and harness checkpoint.")
    if (root / ".claude/logs").is_dir():
        pointers.append("claude-kr-kit journal: .claude/logs/")
    if (root / "control.py").is_file():
        pointers.append("CPCS control.py: preserve its work log and control workflow.")
    for p in sorted(root.glob("CONTINUITY-REPORT*")):
        if p.is_file():
            pointers.append(f"polymath continuity: {p.name}")
    return pointers


def init(root: Path, state: str | None = None) -> str:
    manifest = project_path(root, "foundation.toml")
    if manifest.exists():
        doc = load_manifest(root)
        if state and state != doc["roles"]["state"]:
            raise KernelError("Existing manifest owns the state mapping; edit it explicitly to change authority.")
        return f"Preserved foundation.toml; state: {doc['roles']['state']}"
    pointers = existing_systems(root)
    if (root / ".control").is_dir() and not state:
        return "\n".join(pointers)
    candidates = [p for p in ("development/SESSION_STATE.md", "context/SESSION_STATE.md", "SESSION_STATE.md",
                               "WORK_LOG.md", "WORKLOG.md", "work-log.md") if (root / p).is_file()]
    candidates += [p.name for p in sorted(root.glob("CONTINUITY-REPORT*")) if p.is_file()]
    if state is None and len(candidates) > 1:
        raise KernelError("Conflicting state files: " + ", ".join(candidates) + "; use init --state PATH")
    if state is None and (root / "control.py").is_file() and not candidates:
        raise KernelError("CPCS control.py exists; use init --state PATH for its existing work log")
    state = state or (candidates[0] if candidates else "development/SESSION_STATE.md")
    path = project_path(root, state)
    if path.exists() and not path.is_file():
        raise KernelError(f"State is not a file: {state}")
    ignore = project_path(root, ".gitignore")
    ignore_text = ignore.read_text() if ignore.exists() else ""
    roles = {"state": state}
    for role, paths in DEFAULT_ROLES.items():
        found = [p for p in paths if (root / p).exists()]
        if found:
            roles[role] = found
    if (root / ".claude/logs").is_dir():
        roles["journal"] = [".claude/logs"]
    content = "version = 1\n\n[roles]\n" + "".join(f"{k} = {json.dumps(v)}\n" for k, v in roles.items())
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        bodies = {"Owner task": "Not recorded; request the owner's task before implementation.",
                  "Current phase": "Initialization", "Next action": "Record the owner's task and authorized next action.",
                  "Stop conditions": "Stop when authority is missing or requirements conflict."}
        path.write_text("# Session state\n\n" + "\n\n".join(
            f"## {name}\n\n{bodies.get(name, 'Not recorded.')}" for name in STATE_SECTIONS) + "\n")
    if "/.sef/local/" not in ignore_text.splitlines():
        ignore.write_text(ignore_text + ("\n" if ignore_text and not ignore_text.endswith("\n") else "") + "/.sef/local/\n")
    manifest.write_text(content)
    return f"Initialized foundation.toml; state: {state}" + ("\n" + "\n".join(pointers) if pointers else "")


def state_text(root: Path, doc: dict) -> tuple[Path, str]:
    path = project_path(root, doc["roles"]["state"])
    if not path.is_file():
        raise KernelError(f"Missing state file: {doc['roles']['state']}")
    return path, path.read_text()


def changed_paths(root: Path, state: Path) -> list[str]:
    # First observation has no content baseline. Use write times conservatively, including deletions.
    proc = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    paths = set(os.fsdecode(p) for p in proc.stdout.split(b"\0") if p)
    changed = []
    for name in sorted(paths):
        p = root / name
        if p == state or name.startswith(".sef/local/"):
            continue
        if not p.exists() or p.lstat().st_mtime_ns > state.stat().st_mtime_ns:
            changed.append(name)
    return changed


def resume(root: Path) -> str:
    doc = load_manifest(root)
    path, text = state_text(root, doc)
    action = sections(text).get("next action", "")
    if not action:
        raise KernelError(f"Missing or empty Next action in {doc['roles']['state']}")
    age = max(0, time.time() - path.stat().st_mtime)
    changed = changed_paths(root, path)
    pointers = [f"{role}: {', '.join(role_paths(doc, role))}" for role in doc["roles"]]
    return "\n".join([f"Next action ({doc['roles']['state']}):", action,
                      f"State age: {age:.0f} seconds", "Changed since state write: " + (", ".join(changed) or "none"),
                      "Role pointers:", *pointers, *existing_systems(root), "Recorded state:", text])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="sef")
    subs = parser.add_subparsers(dest="command", required=True)
    for command in ("init", "resume", "preflight"):
        sub = subs.add_parser(command)
        sub.add_argument("--repo", default=".")
        if command == "init":
            sub.add_argument("--state")
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve()
    try:
        if not root.is_dir():
            raise KernelError(f"Repository directory does not exist: {root}")
        output = init(root, args.state) if args.command == "init" else resume(root)
        print(output)
        return 0
    except (KernelError, OSError, ValueError) as exc:
        print(f"sef: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
