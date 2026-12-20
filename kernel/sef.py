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
import shlex
import subprocess
import sys
import time
import tempfile
import uuid
from datetime import datetime, timezone
import tomllib

STATE_SECTIONS = (
    "Owner task", "Authority", "Constraints", "Decisions", "Rationale", "Assumptions",
    "Completed work and evidence", "Remaining gaps", "Current phase", "Next action", "Stop conditions",
)
DEFAULT_ROLES = {
    "authority": ["GOALS.md", "governance", "ACCEPTANCE_CRITERIA.md", "SOURCE_AUTHORITY.md"],
    "plan": ["development/PLANS.md", "development/active"],
    "decisions": ["development/DECISIONS.md"],
    "traceability": ["development/TRACEABILITY.md"],
    "evidence": ["development/evidence", "evidence"],
    "checklist": ["governance/CHECKLIST.md", "CHECKLIST.md"],
    "failures": ["development/FAILURES.md"],
}
CONTINUITY_POLICY_ID = "POL-continuity-thresholds"
CONTINUITY_POLICY_KEYS = (
    "stop_changed_files",
    "snapshot_retention",
    "codex_session_end_timeout_sec",
    "bypass_prefix",
    "block_mode",
    "enforce_observed_runs",
)
# Used only when a project has no continuity policy card.
CONTINUITY_FALLBACK = {
    "stop_changed_files": 3,  # D-019
    "snapshot_retention": 20,
    "codex_session_end_timeout_sec": 3,
    "bypass_prefix": "SEF trivial:",
    "block_mode": "block_once",
    "enforce_observed_runs": True,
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


def continuity_policy(root: Path) -> dict:
    """Load continuity thresholds from the live canon policy card.

    A brand-new project with no policy card uses CONTINUITY_FALLBACK.
    A present but invalid or stale card fails closed.
    """
    from kernel.knowledge import load_concepts, resolve_bundle

    bundle = resolve_bundle(root)
    if not bundle.is_dir():
        return dict(CONTINUITY_FALLBACK)
    records = load_concepts(root, concept_type="EngineeringPolicy")
    record = records.get(CONTINUITY_POLICY_ID)
    if record is None:
        for candidate in records.values():
            if candidate.get("data", {}).get("domain") == "continuity":
                record = candidate
                break
    if record is None:
        return dict(CONTINUITY_FALLBACK)
    data = record.get("data") or {}
    missing = [key for key in CONTINUITY_POLICY_KEYS if key not in data]
    if missing:
        raise KernelError(
            f"Continuity policy {record.get('id', CONTINUITY_POLICY_ID)} is missing: " + ", ".join(missing)
        )
    policy = {key: data[key] for key in CONTINUITY_POLICY_KEYS}
    if not isinstance(policy["stop_changed_files"], int) or isinstance(policy["stop_changed_files"], bool) or policy["stop_changed_files"] < 1:
        raise KernelError("Policy stop_changed_files must be a positive integer")
    if not isinstance(policy["snapshot_retention"], int) or isinstance(policy["snapshot_retention"], bool) or policy["snapshot_retention"] < 1:
        raise KernelError("Policy snapshot_retention must be a positive integer")
    if not isinstance(policy["codex_session_end_timeout_sec"], int) or isinstance(policy["codex_session_end_timeout_sec"], bool) or policy["codex_session_end_timeout_sec"] < 1:
        raise KernelError("Policy codex_session_end_timeout_sec must be a positive integer")
    if not isinstance(policy["bypass_prefix"], str) or not policy["bypass_prefix"]:
        raise KernelError("Policy bypass_prefix must be a non-empty string")
    if policy["block_mode"] not in {"block_once", "block_always", "warn_only"}:
        raise KernelError("Policy block_mode must be block_once, block_always or warn_only")
    if not isinstance(policy["enforce_observed_runs"], bool):
        raise KernelError("Policy enforce_observed_runs must be a boolean")
    policy["id"] = record.get("id", CONTINUITY_POLICY_ID)
    policy["source"] = record.get("path")
    return policy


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


def init(root: Path, state: str | None = None, modules=None, mappings=None, overrides=None) -> str:
    manifest = project_path(root, "foundation.toml")
    if manifest.exists():
        doc = load_manifest(root)
        if state and state != doc["roles"]["state"]:
            raise KernelError("Existing manifest owns the state mapping; edit it explicitly to change authority.")
        if modules is not None and sorted(modules) != sorted(doc.get("foundation", {}).get("adopted_modules", [])):
            raise KernelError("Existing manifest owns modules; use a reviewed migration to change them.")
        if mappings or overrides:
            raise KernelError("Existing manifest owns roles and overrides; edit it explicitly after review.")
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
    project_path(root, ".gitignore")
    roles = {"state": state}
    for role, paths in DEFAULT_ROLES.items():
        found = [p for p in paths if (root / p).exists()]
        if found:
            roles[role] = found
    if (root / ".claude/logs").is_dir():
        roles["journal"] = [".claude/logs"]
    from baseline.render import generate
    try:
        generate(root, roles, modules, mappings or [], overrides or [])
    except (ValueError, RuntimeError) as exc:
        raise KernelError(str(exc)) from exc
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
    refs = git(root, "for-each-ref", "--sort=-refname", "--format=%(refname) %(objectname)",
               "refs/sef/snapshots/").stdout.decode().splitlines()
    anchor = ("Latest recovery snapshot (independent of HEAD; compare with current sources): " + refs[0]
              if refs else "Recovery snapshot: none recorded under refs/sef/snapshots/.")
    plans = []
    for name in role_paths(doc, "plan"):
        mapped = project_path(root, name)
        plans.extend(sorted(mapped.rglob("*.md")) if mapped.is_dir() else [mapped])
    records = []
    for plan in dict.fromkeys(plans):
        name = plan.relative_to(root).as_posix()
        plan = project_path(root, name)
        records.extend([f"Mapped plan record ({name}):", plan.read_text() if plan.is_file() else "Missing mapped plan."])
    for name in role_paths(doc, "changes"):
        mapped = project_path(root, name)
        for prior in sorted(mapped.rglob("previous-plan.md")) if mapped.is_dir() else []:
            name = prior.relative_to(root).as_posix()
            prior = project_path(root, name)
            records.extend([f"Preserved prior plan ({name}; historical, not current authority):", prior.read_text()])
    semantic_lines = []
    try:
        from kernel.semantic import resume_report
        report = resume_report(root)
        if report:
            semantic_lines = [report]
    except ImportError:
        pass
    return "\n".join([f"Next action ({doc['roles']['state']}):", action,
                      f"State age: {age:.0f} seconds", "Changed since state write: " + (", ".join(changed) or "none"),
                      "Role pointers:", *pointers, *existing_systems(root), anchor, *records, *semantic_lines,
                      "Recorded state:", text])


def local_dir(root: Path) -> Path:
    local = root / ".sef/local"
    if not local.resolve().is_relative_to(root):
        raise KernelError(".sef/local escapes project")
    local.mkdir(parents=True, exist_ok=True)
    return local


def write_json(path: Path, value: dict) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as file:
        temp = Path(file.name)
        try:
            json.dump(value, file, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def snapshot(root: Path) -> dict:
    load_manifest(root)
    local = local_dir(root)
    head = git(root, "rev-parse", "--verify", "HEAD", check=False).stdout.decode().strip()
    limit = git(root, "config", "--int", "--get", "core.bigFileThreshold", check=False)
    if limit.returncode not in (0, 1):
        raise KernelError(limit.stderr.decode())
    # Git's documented default definition of a big file, not a new SEF quota.
    big = int(limit.stdout) if limit.returncode == 0 else 512 * 1024 * 1024
    paths = sorted(set(p for p in git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z").stdout.split(b"\0") if p))
    ignored = git(root, "ls-files", "--others", "--ignored", "--exclude-standard", "-z").stdout.split(b"\0")
    excluded = [{"path": os.fsdecode(p), "reason": "gitignore"} for p in ignored if p and not p.startswith(b".sef/local/")]
    with tempfile.TemporaryDirectory(dir=local) as directory:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(directory) / "index"))
        git(root, "read-tree", "--empty", env=env)
        entries = []
        for raw in paths:
            name = os.fsdecode(raw)
            path = root / name
            if name.startswith(".sef/local/"):
                continue
            if path.is_symlink():
                data = os.fsencode(os.readlink(path))
                oid = git(root, "hash-object", "-w", "--stdin", data=data).stdout.strip()
                mode = b"120000"
            elif not path.exists():
                continue
            elif not path.is_file():
                raise KernelError(f"Snapshot cannot capture directory/gitlink {name}; no snapshot ref created")
            elif path.stat().st_size > big:
                excluded.append({"path": name, "reason": "core.bigFileThreshold", "bytes": path.stat().st_size})
                continue
            else:
                oid = git(root, "hash-object", "-w", "--no-filters", "--", name).stdout.strip()
                mode = b"100755" if path.stat().st_mode & 0o111 else b"100644"
            entries.append(mode + b" " + oid + b"\t" + raw + b"\0")
        git(root, "update-index", "-z", "--index-info", env=env, data=b"".join(entries))
        tree = git(root, "write-tree", env=env).stdout.decode().strip()
        identity = dict(env, GIT_AUTHOR_NAME="SEF snapshot", GIT_AUTHOR_EMAIL="sef@localhost",
                        GIT_COMMITTER_NAME="SEF snapshot", GIT_COMMITTER_EMAIL="sef@localhost")
        parents = ["-p", head] if head else []
        commit = git(root, "commit-tree", tree, *parents, "-m", "SEF local recovery snapshot", env=identity).stdout.decode().strip()
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex
        ref = "refs/sef/snapshots/" + stamp
        git(root, "update-ref", ref, commit)
    refs = git(root, "for-each-ref", "--sort=refname", "--format=%(refname)", "refs/sef/snapshots/").stdout.decode().splitlines()
    retention = continuity_policy(root)["snapshot_retention"]
    for old in refs[:-retention]:
        git(root, "update-ref", "-d", old)
    result = {"ref": ref, "commit": commit, "head": head or None, "excluded": excluded,
              "large_file_policy": {"source": "git core.bigFileThreshold", "bytes": big}}
    path = local / ("snapshot-" + stamp + ".json")
    write_json(path, result)
    result["metadata"] = str(path)
    return result


def transcript_prompts(path: str | None) -> list[str]:
    if not path:
        return []
    prompts = []
    with Path(path).open() as file:
        for number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise KernelError(f"Invalid transcript JSON at line {number}: {path}") from exc
            if row.get("type") == "user":
                content = row.get("message", {}).get("content", "")
                if isinstance(content, str):
                    prompts.append(content)
                elif isinstance(content, list):
                    prompts.extend(x["text"] for x in content if x.get("type") == "text" and isinstance(x.get("text"), str))
            elif row.get("type") == "event_msg" and row.get("payload", {}).get("type") == "user_message":
                prompts.append(row["payload"]["message"])
    return prompts


def checkpoint(root: Path, transcript: str | None = None) -> dict:
    doc = load_manifest(root)
    state, _ = state_text(root, doc)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    path = local_dir(root) / ("capture-" + stamp + ".json")
    result = {"at": stamp, "transcript_path": transcript, "status": "incomplete"}
    write_json(path, result)
    try:
        result.update(head=git(root, "rev-parse", "--verify", "HEAD", check=False).stdout.decode().strip() or None,
                      dirty=git(root, "status", "--porcelain=v1", "-z").stdout.decode().split("\0"),
                      changed_since_state=changed_paths(root, state), user_prompts=transcript_prompts(transcript))
        result["snapshot"] = snapshot(root)
        result["status"] = "complete"
        try:
            from kernel.semantic import emit_lifecycle
            receipt = emit_lifecycle(root, "checkpoint", result)
            if receipt is not None:
                result["provenance"] = str(receipt)
        except ImportError:
            pass
    except (KernelError, OSError, ValueError) as exc:
        result["error"] = str(exc)
        write_json(path, result)
        raise KernelError(f"Checkpoint incomplete: {path}: {exc}") from exc
    write_json(path, result)
    return dict(result, capture=str(path))


def cell_paths(cell: str) -> list[str]:
    links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", cell)
    codes = re.findall(r"`([^`]+)`", re.sub(r"\[[^\]]*\]\([^)]+\)", "", cell))
    if links or codes:
        return links + codes
    return [x.strip() for x in re.split(r"[,;]", cell) if x.strip() not in {"", "-", "—", "None", "none"}]


def check(root: Path) -> list[str]:
    doc = load_manifest(root)
    state, text = state_text(root, doc)
    errors = []
    required = doc.get("check", {}).get("required_sections", list(STATE_SECTIONS))
    if not isinstance(required, list) or not all(isinstance(s, str) for s in required):
        raise KernelError("check.required_sections must be a list of headings")
    bodies = sections(text)
    for heading in required:
        if not bodies.get(heading.casefold()):
            errors.append(f"{doc['roles']['state']}: missing or empty section {heading}")
    for role in doc["roles"]:
        for name in role_paths(doc, role):
            if not project_path(root, name).exists():
                errors.append(f"Missing {role} path: {name}")
    for name in role_paths(doc, "traceability"):
        path = project_path(root, name)
        if not path.is_file():
            continue
        header = None
        for line in path.read_text().splitlines():
            if not line.startswith("|"):
                header = None
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if header is None:
                header = [c.casefold() for c in cells]
                continue
            if all(re.fullmatch(r"[-: ]*", c) for c in cells):
                continue
            if len(cells) != len(header):
                errors.append(f"{name}: malformed traceability row")
                continue
            row = dict(zip(header, cells))
            evidence = cell_paths(row.get("evidence", ""))
            if row.get("status", "").strip("`*") == "VERIFIED" and not evidence:
                errors.append(f"{name}: VERIFIED row has no evidence: {cells[0]}")
            if row.get("status", "").strip("`*") == "VERIFIED" and "observed runs" in row:
                if continuity_policy(root)["enforce_observed_runs"]:
                    from kernel.observed import check_runs
                    errors.extend(f"{name}: VERIFIED {cells[0]}: {error}"
                                  for error in check_runs(root, cell_paths(row["observed runs"])))
            for column in ("implemented by (paths)", "contracts", "evidence"):
                for target in cell_paths(row.get(column, "")):
                    target = target.split("#")[0]
                    try:
                        exists = project_path(root, target).exists()
                    except KernelError:
                        exists = False
                    if not exists:
                        errors.append(f"{name}: missing {column} target {target}")
    readme = root / "README.md"
    if readme.is_file():
        text = readme.read_text()
        start, end = "<!-- REPO_TREE_START -->", "<!-- REPO_TREE_END -->"
        if start in text or end in text:
            from scripts.update_tree import build_tree
            if start not in text or end not in text or text.index(start) >= text.index(end):
                errors.append("README.md: malformed repository tree markers")
            elif text.split(start, 1)[1].split(end, 1)[0].strip() != build_tree(root).strip():
                errors.append("README.md: stale repository tree; run scripts/update_tree.py")
    if (root / "architecture/graph/evidence.yaml").is_file():
        tool = Path(__file__).resolve().parents[1] / "tools/sef_graph.py"
        proc = subprocess.run([sys.executable, str(tool), "--root", str(root), "check"], capture_output=True, text=True)
        if proc.returncode:
            errors.append("Graph/evidence check failed:\n" + proc.stdout + proc.stderr)
    try:
        from kernel.semantic import drift_errors
        errors.extend(drift_errors(root))
    except ImportError:
        pass
    return errors


def file_identities(root: Path) -> dict:
    names = set(os.fsdecode(p) for p in git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z").stdout.split(b"\0") if p)
    result = {}
    for name in sorted(names):
        if name.startswith(".sef/local/"):
            continue
        path = root / name
        if path.is_symlink():
            digest = hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
        elif path.is_file():
            with path.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
        elif not path.exists():
            continue
        else:
            digest = git(path, "rev-parse", "HEAD").stdout.decode().strip()
        result[name] = {"sha256": digest, "mode": path.lstat().st_mode}
    return result


def observe_changes(root: Path, doc: dict) -> tuple[list[str], dict, Path]:
    state, text = state_text(root, doc)
    identity = {"path": doc["roles"]["state"], "sha256": hashlib.sha256(text.encode()).hexdigest(),
                "mtime_ns": state.stat().st_mtime_ns}
    current = file_identities(root)
    current.pop(doc["roles"]["state"], None)
    path = local_dir(root) / "observation.json"
    previous = json.loads(path.read_text()) if path.exists() else {}
    if previous.get("state") != identity:
        baseline = dict(current)
        for name in changed_paths(root, state):
            baseline[name] = {"unknown_previous": True}  # Includes deletions with unknown prior bytes.
        previous = {"state": identity, "baseline": baseline, "blocked": []}
    baseline = previous["baseline"]
    changed = sorted(n for n in current.keys() | baseline.keys() if current.get(n) != baseline.get(n))
    write_json(path, previous)
    return changed, previous, path


def hook(payload: dict, host: str) -> dict:
    root = Path(payload.get("cwd") or Path.cwd()).resolve()
    event = payload.get("hook_event_name")
    if not (root / "foundation.toml").is_file():
        if event == "SessionStart":
            pointers = existing_systems(root)
            message = "SEF: run sef init to map project continuity." + (" " + " ".join(pointers) if pointers else "")
            return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
        return {}
    doc = load_manifest(root)
    output = {}
    if event == "SessionStart":
        changed, _, _ = observe_changes(root, doc)
        message = resume(root) + "\nChanged by identity: " + (", ".join(changed) or "none")
        if payload.get("source") == "compact":
            message = "Compaction occurred. Re-anchor to the role files before continuing.\n" + message
        output = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": message}}
    elif event in {"Stop", "UserPromptSubmit"}:
        active = payload.get("stop_hook_active")
        if event == "Stop" and (active is True or (isinstance(active, str) and active.lower() == "true")):
            output = {}
        else:
            changed, observation, path = observe_changes(root, doc)
            if event == "UserPromptSubmit" and changed:
                output = {"hookSpecificOutput": {"hookEventName": event, "additionalContext":
                          f"SEF: state is behind {len(changed)} changed files; update {doc['roles']['state']}."}}
            elif event == "Stop":
                policy = continuity_policy(root)
                threshold = doc.get("hooks", {}).get("stop_changed_files", policy["stop_changed_files"])
                if not isinstance(threshold, int) or isinstance(threshold, bool) or threshold < 1:
                    raise KernelError("hooks.stop_changed_files must be a positive integer")
                current = file_identities(root)
                signature = hashlib.sha256(json.dumps({p: current.get(p) for p in changed}, sort_keys=True).encode()).hexdigest()
                already_blocked = signature in observation["blocked"]
                should_block = len(changed) >= threshold and (
                    policy["block_mode"] == "block_always" or not already_blocked
                )
                if should_block:
                    if policy["block_mode"] != "block_always":
                        observation["blocked"].append(signature)
                    message = payload.get("last_assistant_message", "").strip()
                    prefix = policy["bypass_prefix"]
                    trivial = message.startswith(prefix) and "\n" not in message and bool(message[len(prefix):].strip())
                    if trivial:
                        observation["trivial_explanation"] = message
                    elif policy["block_mode"] == "warn_only":
                        output = {"hookSpecificOutput": {"hookEventName": event, "additionalContext":
                                  f"SEF: {len(changed)} files changed since state. Update {doc['roles']['state']}."}}
                    else:
                        once = " This change set blocks once." if policy["block_mode"] == "block_once" else ""
                        output = {"decision": "block", "reason":
                                  f"SEF: {len(changed)} files changed since state. Update {doc['roles']['state']} "
                                  f"or reply with one line '{prefix} <reason>'.{once}"}
                    write_json(path, observation)
    elif event in {"PreCompact", "SessionEnd"}:
        checkpoint(root, payload.get("transcript_path"))
    local = local_dir(root)
    log = local / "events.jsonl"
    if log.is_symlink():
        raise KernelError("Event log must not be a symlink")
    # Record only kernel-relevant fields; do not copy unrelated conversation or credentials.
    event_record = {"at": datetime.now(timezone.utc).isoformat(), "host": host,
                    "event": event, "source": payload.get("source"),
                    "session_id": payload.get("session_id"), "stop_hook_active": payload.get("stop_hook_active"),
                    "output": output}
    with log.open("a") as file:
        file.write(json.dumps(event_record) + "\n")
    return output


def hook_configuration(host: str, root: Path | None = None) -> dict:
    adapter = Path(__file__).resolve().parent / "hooks/continuity.py"
    argv = [sys.executable, str(adapter), "--host", host]
    command = subprocess.list2cmdline(argv) if os.name == "nt" else shlex.join(argv)
    policy = continuity_policy(Path(root or Path.cwd()).resolve())
    hooks = {}
    for event in ("SessionStart", "UserPromptSubmit", "Stop", "PreCompact", "SessionEnd"):
        handler = {"type": "command", "command": command}
        if host == "codex" and event == "SessionEnd":
            handler["timeout"] = policy["codex_session_end_timeout_sec"]
        hooks[event] = [{"hooks": [handler]}]
    return {"hooks": hooks}


def main(argv=None) -> int:
    from kernel import change, graph, knowledge, observed, semantic
    from baseline import audit, upgrade

    parser = argparse.ArgumentParser(
        prog="sef", description="SEF continuity kernel: keep a project's development state on disk. "
        "Graph, knowledge, change, observation, semantic, audit and upgrade commands are optional modules.")
    subs = parser.add_subparsers(dest="command", required=True)
    graph.register(subs)
    knowledge.register(subs)
    observed.register(subs)
    change.register(subs)
    semantic.register(subs)
    audit.register(subs)
    upgrade.register(subs)
    core = {
        "init": "Initialize a project: foundation.toml, the session state and the baseline modules",
        "resume": "Print the next action, state age, changes since the state write, role pointers and plans",
        "preflight": "Print the same report as resume; run it before work starts",
        "check": "Check the state sections, mapped role paths and traceability rows; exit 1 on a problem",
        "checkpoint": "Write a capture record to .sef/local/: time, HEAD, uncommitted paths and transcript",
        "snapshot": "Save the working tree as a commit under refs/sef/snapshots/ without moving HEAD",
        "hooks": "Print the hook settings for Claude Code or Codex as JSON",
    }
    for command, text in core.items():
        sub = subs.add_parser(command, help=text, description=text + ".")
        sub.add_argument("--repo", default=".", help="Project root (default: the current folder)")
        if command == "init":
            sub.add_argument("--state", help="Relative path of the session state file, when several exist")
            sub.add_argument("--modules", help="Comma-separated modules, or 'none' for the continuity core")
            sub.add_argument("--role", action="append", default=[], help="Existing role mapping ROLE=PATH; repeat for multiple paths")
            sub.add_argument("--override", action="append", default=[], help="Record a project customization")
        if command == "hooks":
            sub.add_argument("--host", required=True, choices=("claude", "codex"), help="Host to configure")
        if command == "checkpoint":
            sub.add_argument("--transcript", help="Path of the host transcript to record")
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve()
    try:
        if not root.is_dir():
            raise KernelError(f"Repository directory does not exist: {root}")
        if args.command in observed.COMMANDS:
            result, exit_code = observed.dispatch(args, root)
            if args.command == "observe":
                try:
                    semantic.emit_lifecycle(root, "observe", result if isinstance(result, dict) else {"result": result})
                except (ImportError, KernelError):
                    pass
            print(graph.encode(result))
            return exit_code
        if args.command in knowledge.COMMANDS:
            result, exit_code = knowledge.dispatch(args, root)
            print(json.dumps(result, indent=2))
            return exit_code
        if args.command == "upgrade":
            result, exit_code = upgrade.dispatch(args, root)
            print(json.dumps(result, indent=2))
            return exit_code
        if args.command == "audit":
            result, exit_code = audit.run(args, root)
            print(json.dumps(result, indent=2))
            return exit_code
        if args.command in semantic.COMMANDS:
            result, exit_code = semantic.dispatch(args, root)
            if isinstance(result, str):
                print(result)
            else:
                print(json.dumps(result, indent=2))
            return exit_code
        if args.command == "change":
            receipt = change.propose(args, root)
            try:
                semantic.emit_lifecycle(root, "change-propose", receipt)
            except (ImportError, KernelError):
                pass
            print(graph.encode(receipt))
            return 0
        if args.command in graph.COMMANDS:
            result, exit_code = graph.dispatch(args, root)
            encoded = graph.encode(result)
            output_path = getattr(args, "output", None)
            if output_path:
                Path(output_path).write_text(encoded + "\n")
                print(f"Wrote {output_path}")
            else:
                print(encoded)
            return exit_code
        if args.command == "hooks":
            output = json.dumps(hook_configuration(args.host, root), indent=2)
        elif args.command == "init":
            modules = None if args.modules is None else ([] if args.modules == "none" else args.modules.split(","))
            output = init(root, args.state, modules, args.role, args.override)
        elif args.command == "check":
            errors = check(root)
            print("\n".join(errors) if errors else "OK: structural checks passed")
            return int(bool(errors))
        elif args.command == "snapshot":
            output = json.dumps(snapshot(root), indent=2)
        elif args.command == "checkpoint":
            output = json.dumps(checkpoint(root, args.transcript), indent=2)
        else:
            output = resume(root)
        print(output)
        return 0
    except ModuleNotFoundError as exc:
        missing = exc.name or str(exc)
        print(f"sef: missing dependency {missing}. Run ./sef so uv supplies declared packages, "
              "or install the optional package named in kernel/README.md.", file=sys.stderr)
        return 1
    except (KernelError, OSError, ValueError) as exc:
        print(f"sef: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
