#!/usr/bin/env python3
"""Capture, copy and verify the P1 personal-harness source set without changing it."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat


REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "development/harness-inventory.json"
SOURCE_ROOTS = (
    ".claude/skills", ".codex/skills", ".agents/skills", ".claude/agents",
    ".claude/hooks", ".codex/hooks", ".claude/scripts", ".claude/helpers",
)
EXCLUDED_TREES = {
    ".codex/skills/.system": "Codex-managed system skills; not personal source",
    ".claude/skills/synced": "Host-managed skill sync; manifest sources are anthropic, anthropic-example and plugin",
    ".claude/skills/powerapps-audit-workspace": "Skill-development evaluation workspace, frozen snapshots and generated outputs; active skill is powerapps-audit",
}
GENERATED = {".git", "__pycache__", "node_modules", ".venv", ".pytest_cache", ".DS_Store"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mode(path):
    return stat.S_IMODE(path.stat().st_mode)


def enumerate_tree(path, home, exclusions, missing, ancestors=()):
    relative = path.relative_to(home).as_posix()
    reason = EXCLUDED_TREES.get(relative)
    if path.name in GENERATED or path.suffix == ".pyc":
        reason = "Generated cache, environment or filesystem metadata"
    if ".bak" in path.name or path.name.endswith("~"):
        reason = "Backup; current source is inventoried instead"
    if reason:
        exclusions.append({"source": str(path), "reason": reason})
        return []
    if not path.exists():
        missing.append({"source": str(path), "canonical_source": str(path.resolve()),
                        "reason": "Dangling symlink" if path.is_symlink() else "Source absent"})
        return []
    canonical = path.resolve()
    if canonical in ancestors:
        raise ValueError("Symlink cycle: " + str(path))
    if path.is_dir():
        result = []
        for child in sorted(path.iterdir()):
            result.extend(enumerate_tree(child, home, exclusions, missing, ancestors + (canonical,)))
        return result
    if not path.is_file():
        raise ValueError("Unsupported source type: " + str(path))
    return [path]


def capture(home):
    result = {"version": 1, "source_home": str(home), "source_roots": list(SOURCE_ROOTS),
              "files": [], "bindings": [], "exclusions": [], "missing_sources": [],
              "collisions": [], "external_dependencies": [], "adaptations": []}
    excluded, missing = result["exclusions"], result["missing_sources"]
    destinations = {}
    groups = []
    for root in SOURCE_ROOTS:
        parent = home / root
        if not parent.is_dir():
            missing.append({"source": str(parent), "reason": "Source directory absent"})
            continue
        for entry in sorted(parent.iterdir()):
            groups.append((root, entry))
    for rel in (".claude/CLAUDE.md", ".codex/AGENTS.md"):
        groups.append(("global", home / rel))
    for root, entry in groups:
        files = enumerate_tree(entry, home, excluded, missing)
        if not files:
            continue
        consumer = "claude" if ".claude" in entry.parts else "codex"
        if root.endswith("/skills"):
            target = "skills/" + entry.name
        elif root.endswith("/agents"):
            target = "agents/" + entry.name
        elif root.endswith("/scripts"):
            target = "scripts/" + entry.name
        elif root == "global":
            target = "global/" + entry.name
        else:
            target = "kernel/hooks/" + entry.name
            # The two hosts use byte-identical graft wrappers at different paths.
            if entry.name == "graft-hooks.cjs":
                target = "kernel/hooks/graft/graft-hooks.cjs"
        payload = []
        for file in files:
            suffix = file.relative_to(entry).as_posix() if entry.is_dir() else ""
            payload.append((suffix, digest(file), mode(file)))
        if target in destinations and destinations[target] != payload:
            alternate = target + "-" + consumer
            result["collisions"].append({"source": str(entry), "destination": target,
                                         "resolution": alternate, "reason": "Different bytes or modes; retain host variant"})
            target = alternate
        if target in destinations and destinations[target] != payload:
            raise ValueError("Unresolved destination collision: " + target)
        destinations[target] = payload
        result["bindings"].append({"home_path": entry.relative_to(home).as_posix(),
                                   "destination": target, "host_consumers": [consumer],
                                   "source_symlink": str(entry.readlink()) if entry.is_symlink() else None,
                                   "kind": "directory" if entry.is_dir() else "file"})
        for file, (suffix, sha, permissions) in zip(files, payload):
            destination = str(Path(target) / suffix) if suffix else target
            result["files"].append({"source": str(file), "canonical_source": str(file.resolve()),
                                    "destination": destination, "sha256": sha, "mode": permissions,
                                    "executable": bool(permissions & 0o111), "host_consumers": [consumer],
                                    "disposition": "copy", "binding": entry.relative_to(home).as_posix()})
    # Account for top-level host state without reading private state or credentials.
    admitted = {".claude": {"skills", "agents", "hooks", "scripts", "helpers", "CLAUDE.md"},
                ".codex": {"skills", "hooks", "AGENTS.md"}, ".agents": {"skills"}}
    for root, keep in admitted.items():
        for entry in sorted((home / root).iterdir()):
            if entry.name in keep:
                continue
            reason = "Host state, credentials, history, cache, vendor content or inactive archive; outside personal harness"
            if entry.name in {"settings.json", "settings.local.json", "hooks.json", "config.toml"}:
                reason = "Live host configuration; only hook/status-line registrations inspected, not copied"
            excluded.append({"source": str(entry), "reason": reason})
    # Detect overlapping group mappings, even when the group roots differ.
    seen = {}
    for entry in result["files"]:
        value = (entry["sha256"], entry["mode"])
        if entry["destination"] in seen and seen[entry["destination"]] != value:
            raise ValueError("File collision: " + entry["destination"])
        seen[entry["destination"]] = value
    return result


def verify_sources(manifest):
    current = capture(Path(manifest["source_home"]))
    for key in ("files", "bindings", "exclusions", "missing_sources", "collisions"):
        if current[key] != manifest[key]:
            raise ValueError("Source inventory changed: " + key)
    print("PASS: source coverage, canonical paths, SHA-256 and modes match; {} sources, {} unique destinations".format(
        len(manifest["files"]), len({f["destination"] for f in manifest["files"]})))


def copy_files(manifest):
    verify_sources(manifest)
    for entry in manifest["files"]:
        source, target = Path(entry["source"]), REPO / entry["destination"]
        if target.exists() or target.is_symlink():
            if target.is_symlink() or digest(target) != entry["sha256"] or mode(target) != entry["mode"]:
                raise ValueError("Refusing to overwrite: " + str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        target.chmod(entry["mode"])
    verify_copies(manifest)


def verify_copies(manifest):
    adapted = {a["destination"]: a for a in manifest["adaptations"]}
    for entry in manifest["files"]:
        target = REPO / entry["destination"]
        expected = adapted.get(entry["destination"], {}).get("sha256", entry["sha256"])
        if not target.is_file() or target.is_symlink() or digest(target) != expected or mode(target) != entry["mode"]:
            raise ValueError("Copy mismatch: " + str(target))
    print("PASS: all {} source records resolve to hash-verified copies with preserved modes".format(len(manifest["files"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("capture", "verify-sources", "copy", "verify-copies"))
    parser.add_argument("--source-home", type=Path)
    args = parser.parse_args()
    if args.action == "capture":
        if not args.source_home:
            parser.error("capture requires --source-home")
        if MANIFEST.exists():
            parser.error("inventory already exists; review source changes explicitly")
        manifest = capture(args.source_home.resolve())
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
        verify_sources(manifest)
    else:
        manifest = json.loads(MANIFEST.read_text())
        {"verify-sources": verify_sources, "copy": copy_files, "verify-copies": verify_copies}[args.action](manifest)


if __name__ == "__main__":
    main()
