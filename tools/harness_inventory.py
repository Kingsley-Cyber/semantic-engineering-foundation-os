#!/usr/bin/env python3
"""Capture, copy, verify and grow the personal-harness source set.

P1 tools record and check the copy made before the link:
  capture, verify-sources, copy, verify-copies
Hub tools grow the harness after P1 (I-081, D-049):
  status              compare each binding with the live home: linked, external, same, differs, missing, new
  add HOME_PATH       copy a live item that the inventory does not hold into this checkout, and record it
  sync [HOME_PATH...] copy newer live files of unlinked bindings into this checkout, and record each change
  save -m MESSAGE     compile the graph, run check, and commit the harness and the generated files
After add, run install.py again: it links new bindings without an uninstall.
A home path that links into another repository stays with that repository: install.py skips it."""

import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys


REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "development/harness-inventory.json"
SOURCE_ROOTS = (
    ".claude/skills", ".codex/skills", ".agents/skills", ".claude/agents",
    ".claude/hooks", ".codex/hooks", ".claude/scripts", ".claude/helpers",
)
GLOBAL_FILES = (".claude/CLAUDE.md", ".codex/AGENTS.md")
EXCLUDED_TREES = {
    ".codex/skills/.system": "Codex-managed system skills; not personal source",
    ".claude/skills/synced": "Host-managed skill sync; manifest sources are anthropic, anthropic-example and plugin",
    ".claude/skills/powerapps-audit-workspace": "Skill-development evaluation workspace, frozen snapshots and generated outputs; active skill is powerapps-audit",
}
GENERATED = {".git", "__pycache__", "node_modules", ".venv", ".pytest_cache", ".DS_Store"}
# What save may commit: the harness copies, the inventory, and the files that compile writes.
HUB_PATHS = ("skills", "agents", "global", "scripts", "kernel/hooks", "development/harness-inventory.json")
COMPILED_PATHS = ("architecture/graph/graph.json", "architecture/views", "architecture/registries")
AUTHORITY = "D-049"
SYNC_REASONS = {
    "added": "Added to the live harness after its record; copied into the hub before linking (I-081).",
    "changed": "Changed in the live harness after its record; copied into the hub before linking (I-081).",
    "removed": "Removed from the live harness after its record; removed from the hub before linking (I-081).",
}
STATES = ("linked", "external", "same", "differs", "missing", "new")
STATES_TO_FIX = ("differs", "missing", "new")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mode(path):
    return stat.S_IMODE(path.stat().st_mode)


def excluded_reason(path, home):
    """Why capture leaves a path out, or None."""
    reason = EXCLUDED_TREES.get(path.relative_to(home).as_posix())
    if path.name in GENERATED or path.suffix == ".pyc":
        reason = "Generated cache, environment or filesystem metadata"
    if ".bak" in path.name or path.name.endswith("~"):
        reason = "Backup; current source is inventoried instead"
    return reason


def enumerate_tree(path, home, exclusions, missing, ancestors=()):
    reason = excluded_reason(path, home)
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


def destination_for(root, entry):
    """The repository path for a direct child of a source root, or for a host instruction file."""
    if root.endswith("/skills"):
        return "skills/" + entry.name
    if root.endswith("/agents"):
        return "agents/" + entry.name
    if root.endswith("/scripts"):
        return "scripts/" + entry.name
    if root == "global":
        return "global/" + entry.name
    # The two hosts use byte-identical graft wrappers at different paths.
    if entry.name == "graft-hooks.cjs":
        return "kernel/hooks/graft/graft-hooks.cjs"
    return "kernel/hooks/" + entry.name


def records_for(home, root, entry, files, destinations, collisions, target=None):
    """The binding and file records for one source entry, exactly as capture writes them.
    destinations maps each repository destination already taken to its payload, and is updated.
    A given target keeps a recorded destination (sync) and skips collision handling."""
    consumer = "claude" if ".claude" in entry.parts else "codex"
    payload = []
    for file in files:
        suffix = file.relative_to(entry).as_posix() if entry.is_dir() else ""
        payload.append((suffix, digest(file), mode(file)))
    if target is None:
        target = destination_for(root, entry)
        if target in destinations and destinations[target] != payload:
            alternate = target + "-" + consumer
            collisions.append({"source": str(entry), "destination": target,
                               "resolution": alternate, "reason": "Different bytes or modes; retain host variant"})
            target = alternate
        if target in destinations and destinations[target] != payload:
            raise ValueError("Unresolved destination collision: " + target)
        destinations[target] = payload
    binding = {"home_path": entry.relative_to(home).as_posix(), "destination": target, "host_consumers": [consumer],
               "source_symlink": str(entry.readlink()) if entry.is_symlink() else None,
               "kind": "directory" if entry.is_dir() else "file"}
    records = []
    for file, (suffix, sha, permissions) in zip(files, payload):
        destination = str(Path(target) / suffix) if suffix else target
        records.append({"source": str(file), "canonical_source": str(file.resolve()),
                        "destination": destination, "sha256": sha, "mode": permissions,
                        "executable": bool(permissions & 0o111), "host_consumers": [consumer],
                        "disposition": "copy", "binding": binding["home_path"]})
    return binding, records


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
    for rel in GLOBAL_FILES:
        groups.append(("global", home / rel))
    for root, entry in groups:
        files = enumerate_tree(entry, home, excluded, missing)
        if not files:
            continue
        binding, records = records_for(home, root, entry, files, destinations, result["collisions"])
        result["bindings"].append(binding)
        result["files"].extend(records)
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


# Hub tools (I-081, D-049).

def load_manifest():
    return json.loads(MANIFEST.read_text())


def write_manifest(manifest):
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")


def installer():
    """install.py, which owns the rule for home paths that another repository keeps."""
    spec = importlib.util.spec_from_file_location("sef_install", str(REPO / "install.py"))
    module = importlib.util.module_from_spec(spec)
    # Loading must not leave a bytecode cache in the checkout root.
    previous, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


def inside(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def root_of(home_path):
    """The source root of a binding's home path, 'global' for a host instruction file, or None."""
    if home_path in GLOBAL_FILES:
        return "global"
    parent = PurePosixPath(home_path).parent.as_posix()
    return parent if parent in SOURCE_ROOTS else None


def order_key(home_path):
    """Capture order: source roots in SOURCE_ROOTS order, entries sorted by name, then the host instruction files."""
    root = root_of(home_path)
    if root == "global":
        return (len(SOURCE_ROOTS) + GLOBAL_FILES.index(home_path), "")
    return (SOURCE_ROOTS.index(root), PurePosixPath(home_path).name)


def reorder(manifest):
    """Put the bindings, and the file records grouped by binding, in capture order."""
    manifest["bindings"].sort(key=lambda binding: order_key(binding["home_path"]))
    grouped = {}
    for record in manifest["files"]:
        grouped.setdefault(record["binding"], []).append(record)
    manifest["files"] = [record for binding in manifest["bindings"]
                         for record in grouped.pop(binding["home_path"], [])]
    if grouped:
        raise ValueError("File records without a binding: " + ", ".join(sorted(grouped)))


def relative_item(home, item):
    """A home path relative to home, from a relative, absolute or ~ path. Links are not followed."""
    path = Path(os.path.expanduser(str(item)))
    if path.is_absolute():
        for base in (home, home.resolve()):
            if inside(path, base):
                path = path.relative_to(base)
                break
        else:
            raise ValueError("{} is not inside {}".format(item, home))
    rel = PurePosixPath(path.as_posix())
    if not rel.parts or ".." in rel.parts:
        raise ValueError("Invalid home path: " + str(item))
    return rel.as_posix()


def suffix_of(binding, record):
    if record["destination"] == binding["destination"]:
        return ""
    return PurePosixPath(record["destination"]).relative_to(binding["destination"]).as_posix()


def records_by_binding(manifest):
    grouped = {}
    for record in manifest["files"]:
        grouped.setdefault(record["binding"], []).append(record)
    return grouped


def live_payload(path, home):
    """(suffix, sha256, executable) for each file under a live home path, as capture enumerates it."""
    return [((f.relative_to(path).as_posix() if path.is_dir() else ""), digest(f), bool(mode(f) & 0o111))
            for f in enumerate_tree(path, home, [], [])]


def repo_payload(binding, adapted):
    """The same view of a binding's copy in this checkout. An adapted file reports the live source it was
    adapted from, so an unchanged live file compares equal (git keeps bytes and the executable bit)."""
    target = REPO / binding["destination"]
    if not (target.exists() or target.is_symlink()):
        return []
    result = []
    for f in enumerate_tree(target, REPO, [], []):
        rel, sha = f.relative_to(REPO).as_posix(), digest(f)
        if rel in adapted and sha == adapted[rel]["sha256"]:
            sha = adapted[rel]["original_sha256"]
        result.append(((f.relative_to(target).as_posix() if target.is_dir() else ""), sha, bool(mode(f) & 0o111)))
    return result


def describe(live, repo):
    live_map = {suffix: rest for suffix, *rest in live}
    repo_map = {suffix: rest for suffix, *rest in repo}
    groups = (("live only", sorted(set(live_map) - set(repo_map))),
              ("hub only", sorted(set(repo_map) - set(live_map))),
              ("changed", sorted(s for s in set(live_map) & set(repo_map) if live_map[s] != repo_map[s])))
    parts = []
    for label, names in groups:
        if names:
            shown = ", ".join(name or "(the file)" for name in names[:3])
            parts.append("{} {}: {}{}".format(len(names), label, shown, ", ..." if len(names) > 3 else ""))
    return "; ".join(parts)


def new_item(inst, home, entry, rel):
    owner = inst.external_owner(home, entry)
    if owner is not None:
        return ("external", rel, "links to {}; not in the hub".format(owner))
    if not entry.exists():
        return ("missing", rel, "dangling link; not in the hub")
    return ("new", rel, "not in the hub: python3 tools/harness_inventory.py add " + rel)


def status(manifest, home):
    """One (state, home path, detail) row per binding and per live item that the inventory does not hold."""
    inst = installer()
    adapted = {a["destination"]: a for a in manifest.get("adaptations", [])}
    rows, bound = [], set()
    for binding in manifest["bindings"]:
        rel = binding["home_path"]
        bound.add(rel)
        dest, target = home / rel, REPO / binding["destination"]
        owner = inst.external_owner(home, dest)
        if dest.is_symlink() and os.readlink(dest) == str(target):
            rows.append(("linked", rel, ""))
        elif owner is not None:
            rows.append(("external", rel, "links to " + owner))
        elif not dest.exists():
            rows.append(("missing", rel, "dangling link" if dest.is_symlink() else ""))
        else:
            live, repo = live_payload(dest, home), repo_payload(binding, adapted)
            rows.append(("same", rel, "") if live == repo else ("differs", rel, describe(live, repo)))
    for root in SOURCE_ROOTS:
        parent = home / root
        if not parent.is_dir():
            continue
        for entry in sorted(parent.iterdir()):
            rel = entry.relative_to(home).as_posix()
            if rel not in bound and not excluded_reason(entry, home):
                rows.append(new_item(inst, home, entry, rel))
    for rel in GLOBAL_FILES:
        entry = home / rel
        if rel not in bound and (entry.exists() or entry.is_symlink()):
            rows.append(new_item(inst, home, entry, rel))
    return rows


def print_status(rows, show_all):
    print("Hub checkout: " + str(REPO))
    for state, rel, detail in rows:
        if show_all or state != "linked":
            print("{:<9} {}{}".format(state, rel, "  " + detail if detail else ""))
    counts = Counter(state for state, _, _ in rows)
    print(", ".join("{} {}".format(counts[state], state) for state in STATES if counts[state]) or "no bindings")


def add(manifest, home, item):
    """Copy one live item that the inventory does not hold into this checkout, and record it in capture order."""
    rel = relative_item(home, item)
    root = root_of(rel)
    if root is None:
        raise ValueError("Add a direct child of a source root ({}) or a host instruction file ({}): {}".format(
            ", ".join(SOURCE_ROOTS), ", ".join(GLOBAL_FILES), rel))
    bindings = manifest["bindings"]
    if rel in {binding["home_path"] for binding in bindings}:
        raise ValueError("Already in the hub: " + rel)
    entry = home / rel
    if not (entry.exists() or entry.is_symlink()):
        raise ValueError("No live item at " + str(entry))
    reason = excluded_reason(entry, home)
    if reason:
        raise ValueError("Capture excludes {}: {}".format(rel, reason))
    if entry.is_symlink() and inside(entry.resolve(), REPO):
        raise ValueError(rel + " already links into this checkout")
    owner = installer().external_owner(home, entry)
    if owner is not None:
        raise ValueError("{} links to {}; that repository keeps it".format(rel, owner))
    files = enumerate_tree(entry, home, [], [])
    if not files:
        raise ValueError("No files to add under " + rel)
    grouped = records_by_binding(manifest)
    destinations = {binding["destination"]: [(suffix_of(binding, r), r["sha256"], r["mode"])
                                             for r in grouped.get(binding["home_path"], [])]
                    for binding in bindings}
    collisions = []
    binding, records = records_for(home, root, entry, files, destinations, collisions)
    shared = any(b["destination"] == binding["destination"] for b in bindings)
    target = REPO / binding["destination"]
    if not shared and (target.exists() or target.is_symlink()):
        raise ValueError(binding["destination"] + " exists in this checkout, but no binding records it")
    for record in records:
        copy = REPO / record["destination"]
        if (copy.exists() or copy.is_symlink()) and (copy.is_symlink() or digest(copy) != record["sha256"]):
            raise ValueError("Refusing to overwrite: " + str(copy))
    for record in records:
        copy = REPO / record["destination"]
        if not copy.exists():
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(record["source"], copy)
            copy.chmod(record["mode"])
    manifest.setdefault("collisions", []).extend(collisions)
    bindings.append(binding)
    manifest["files"].extend(records)
    reorder(manifest)
    return binding, records


def sync(manifest, home, items=()):
    """Copy newer live files of unlinked bindings into this checkout and record each change in source_updates.
    Linked and external bindings are skipped. Nothing is written when a repository copy or an adapted file
    changed on both sides, or when two bindings share the changed destination."""
    inst = installer()
    bindings = manifest["bindings"]
    chosen = {relative_item(home, item) for item in items}
    unknown = chosen - {binding["home_path"] for binding in bindings}
    if unknown:
        raise ValueError("Not in the hub: " + ", ".join(sorted(unknown)))
    adapted = {a["destination"]: a for a in manifest.get("adaptations", [])}
    grouped = records_by_binding(manifest)
    plans, notes = [], []
    for binding in bindings:
        rel = binding["home_path"]
        if chosen and rel not in chosen:
            continue
        dest, target = home / rel, REPO / binding["destination"]
        if dest.is_symlink() and os.readlink(dest) == str(target):
            notes.append("linked    {}: the hub is the live copy".format(rel))
            continue
        owner = inst.external_owner(home, dest)
        if owner is not None:
            notes.append("external  {}: {} keeps it".format(rel, owner))
            continue
        if not dest.exists():
            notes.append("missing   " + rel)
            continue
        records = {suffix_of(binding, r): r for r in grouped.get(rel, [])}
        for record in records.values():
            copy = REPO / record["destination"]
            expected = adapted.get(record["destination"], {}).get("sha256", record["sha256"])
            if not copy.is_file() or copy.is_symlink() or digest(copy) != expected:
                raise ValueError("The copy in this checkout changed after its record; merge by hand: "
                                 + record["destination"])
        files = enumerate_tree(dest, home, [], [])
        live = {(f.relative_to(dest).as_posix() if dest.is_dir() else ""): f for f in files}
        changes = []
        for suffix, source in live.items():
            sha = digest(source)
            destination = str(Path(binding["destination"]) / suffix) if suffix else binding["destination"]
            record = records.get(suffix)
            if destination in adapted:
                if sha != adapted[destination]["original_sha256"]:
                    raise ValueError("The live file changed after its recorded adaptation; merge by hand: " + destination)
                continue
            if record is None:
                changes.append(("added", destination, source, None, sha))
            elif (record["sha256"], record["mode"]) != (sha, mode(source)):
                changes.append(("changed", destination, source, record["sha256"], sha))
        for suffix, record in records.items():
            if suffix not in live:
                changes.append(("removed", record["destination"], None, record["sha256"], None))
        if changes:
            if any(other is not binding and other["destination"] == binding["destination"] for other in bindings):
                raise ValueError("Two bindings share {}; sync it by hand".format(binding["destination"]))
            plans.append((binding, dest, files, changes))
    updates = manifest.setdefault("source_updates", [])
    for binding, dest, files, changes in plans:
        for kind, destination, source, previous, sha in changes:
            copy = REPO / destination
            if source is None:
                copy.unlink()
            else:
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, copy)
                copy.chmod(mode(source))
            updates.append({"destination": destination, "previous_sha256": previous, "sha256": sha,
                            "authority": AUTHORITY, "reason": SYNC_REASONS[kind]})
        rebuilt, records = records_for(home, root_of(binding["home_path"]), dest, files, {}, [],
                                       target=binding["destination"])
        binding.update(rebuilt)
        manifest["files"] = [r for r in manifest["files"] if r["binding"] != binding["home_path"]] + records
    if plans:
        reorder(manifest)
    return plans, notes


def git_paths(output):
    """Paths from `git status --porcelain=v1 -z`; a rename or copy also names its source."""
    fields, paths, index = output.split("\0"), [], 0
    while index < len(fields):
        entry = fields[index]
        index += 1
        if not entry:
            continue
        paths.append(entry[3:])
        if entry[0] in "RC":
            paths.append(fields[index])
            index += 1
    return paths


def save(message):
    """Compile the graph, run check, and commit the harness and the generated files.
    Other changes must be committed first, so the generated files describe exactly the committed tree."""
    allowed = HUB_PATHS + COMPILED_PATHS

    def changed():
        proc = subprocess.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"],
                              cwd=REPO, capture_output=True, text=True)
        if proc.returncode:
            raise OSError("git status failed: " + proc.stderr.strip())
        paths = git_paths(proc.stdout)
        ours = [p for p in paths if any(p == a or p.startswith(a + "/") for a in allowed)]
        return ours, sorted(set(paths) - set(ours))

    _, outside = changed()
    if outside:
        print("Commit or stash these first; save commits only the harness and the generated files:", file=sys.stderr)
        for path in outside:
            print("  " + path, file=sys.stderr)
        return 1
    for step in ("compile", "check"):
        proc = subprocess.run([sys.executable, str(REPO / "tools/sef_graph.py"), step],
                              cwd=REPO, capture_output=True, text=True)
        if proc.returncode:
            print(proc.stdout + proc.stderr, file=sys.stderr)
            print("save stopped: tools/sef_graph.py {} exited {}".format(step, proc.returncode), file=sys.stderr)
            return 1
    ours, outside = changed()
    if outside:
        print("compile changed files outside the harness; nothing committed: " + ", ".join(outside), file=sys.stderr)
        return 1
    if not ours:
        print("Nothing to save.")
        return 0
    for args in (["add", "-A", "--", *ours], ["commit", "-m", message]):
        proc = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
        print((proc.stdout + proc.stderr).strip())
        if proc.returncode:
            return proc.returncode
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=("capture", "verify-sources", "copy", "verify-copies",
                                           "status", "add", "sync", "save"))
    parser.add_argument("items", nargs="*", help="home paths: one for add; any for sync (none means every binding)")
    parser.add_argument("--source-home", type=Path, help="the home folder (default: the inventory's source_home)")
    parser.add_argument("-m", "--message", help="save: the commit message")
    parser.add_argument("--all", action="store_true", help="status: also list linked bindings")
    args = parser.parse_args(argv)
    if args.items and args.action not in ("add", "sync"):
        parser.error(args.action + " takes no home paths")
    if args.action == "capture":
        if not args.source_home:
            parser.error("capture requires --source-home")
        if MANIFEST.exists():
            parser.error("inventory already exists; review source changes explicitly (status, add, sync)")
        manifest = capture(args.source_home.resolve())
        write_manifest(manifest)
        verify_sources(manifest)
        return 0
    if args.action == "save":
        if not args.message:
            parser.error("save requires -m MESSAGE")
        try:
            return save(args.message)
        except OSError as exc:
            print("harness_inventory: " + str(exc), file=sys.stderr)
            return 1
    manifest = load_manifest()
    if args.action in ("verify-sources", "copy", "verify-copies"):
        {"verify-sources": verify_sources, "copy": copy_files, "verify-copies": verify_copies}[args.action](manifest)
        return 0
    home = (args.source_home or Path(manifest["source_home"])).expanduser().resolve()
    if args.action == "add" and len(args.items) != 1:
        parser.error("add takes exactly one home path")
    try:
        if args.action == "status":
            rows = status(manifest, home)
            print_status(rows, args.all)
            return 1 if any(state in STATES_TO_FIX for state, _, _ in rows) else 0
        if args.action == "add":
            binding, records = add(manifest, home, args.items[0])
            write_manifest(manifest)
            print("Added {} -> {} ({} file{}). Link it: python3 {} --home {}".format(
                binding["home_path"], binding["destination"], len(records), "" if len(records) == 1 else "s",
                REPO / "install.py", home))
            return 0
        plans, notes = sync(manifest, home, args.items)
        for note in notes:
            print(note)
        for binding, _, _, changes in plans:
            counts = Counter(kind for kind, *_ in changes)
            print("synced    {}: {}".format(binding["home_path"], ", ".join(
                "{} {}".format(counts[kind], kind) for kind in ("changed", "added", "removed") if counts[kind])))
        if plans:
            write_manifest(manifest)
        else:
            print("Nothing to sync.")
        return 0
    except (OSError, ValueError) as exc:
        print("harness_inventory: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
