#!/usr/bin/env python3
"""Link the inventoried harness into an explicit home, retaining reversible backups."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


REPO = Path(__file__).resolve().parent
STATE_DIR = ".sef-install"
# A home path that links outside these host folders, and outside this checkout, belongs to another repository.
HOST_DIRS = (".claude", ".codex", ".agents")


def present(path):
    return path.exists() or path.is_symlink()


def fingerprint(path):
    if not present(path):
        return None
    if path.is_symlink():
        return ["link", os.readlink(path)]
    mode = stat.S_IMODE(path.stat().st_mode)
    if path.is_file():
        return ["file", mode, hashlib.sha256(path.read_bytes()).hexdigest()]
    if path.is_dir():
        return ["dir", mode, [[p.name, fingerprint(p)] for p in sorted(path.iterdir())]]
    raise ValueError("Unsupported destination: " + str(path))


def safe_path(home, relative):
    rel = Path(relative)
    if rel.is_absolute() or ".." in rel.parts or not rel.parts:
        raise ValueError("Invalid relative path: " + relative)
    path = home / rel
    for parent in path.parents:
        if parent == home:
            break
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise ValueError("Destination parent must be a real directory: " + str(parent))
    return path


def installed(path, target):
    return path.is_symlink() and os.readlink(path) == target


def inside(path, parent):
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def external_owner(home, dest):
    """The real path of a home link that points outside the host folders and this checkout, else None.
    Another repository keeps such a path, so the installer leaves it alone (D-049)."""
    if not dest.is_symlink():
        return None
    try:
        target = dest.resolve()
    except (OSError, RuntimeError):
        return None
    if inside(target, REPO) or any(inside(target, (home / name).resolve()) for name in HOST_DIRS):
        return None
    return str(target)


def depth(relative):
    return (len(Path(relative).parts), relative)


def save(state_dir, record):
    temporary = state_dir / "state.json.tmp"
    temporary.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    temporary.replace(state_dir / "state.json")


def plan(home, known=()):
    """Entries for the inventory bindings not in known. A binding whose home path links into another repository
    is skipped and reported, never recorded."""
    manifest = json.loads((REPO / "development/harness-inventory.json").read_text())
    entries, parents, skipped = [], set(), []
    for binding in manifest["bindings"]:
        if binding["home_path"] in known:
            continue
        dest = safe_path(home, binding["home_path"])
        owner = external_owner(home, dest)
        if owner is not None:
            skipped.append((binding["home_path"], owner))
            continue
        target = REPO / binding["destination"]
        if not target.exists():
            raise ValueError("Missing harness source: " + str(target))
        entries.append({"path": binding["home_path"], "target": str(target),
                        "original": fingerprint(dest)})
        for parent in dest.parents:
            if parent == home:
                break
            if not parent.exists():
                parents.add(parent.relative_to(home).as_posix())
    record = {"version": 1, "repo": str(REPO), "operation": "install", "entries": entries,
              "created_dirs": sorted(parents, key=depth), "created_home": not home.exists()}
    return record, skipped


def verify_state(home, state_dir, record, uninstall):
    if record["version"] != 1 or record["repo"] != str(REPO):
        raise ValueError("Installation belongs to another version or checkout; use its original installer")
    if record["operation"] == "uninstall" and not uninstall:
        raise ValueError("Removal is in progress; resume with --uninstall")
    for number, entry in enumerate(record["entries"]):
        dest = safe_path(home, entry["path"])
        backup = state_dir / "backups" / str(number)
        original = entry["original"]
        if present(backup):
            if original is None:
                raise ValueError("Unexpected backup; refusing overwrite: " + str(backup))
            valid = not present(dest) or installed(dest, entry["target"])
        elif original is not None:
            valid = fingerprint(dest) == original
        else:
            valid = not present(dest) or installed(dest, entry["target"])
        if not valid:
            raise ValueError("Destination changed; preserve it and repair the link before retrying: " + str(dest))
        if not uninstall and not Path(entry["target"]).exists():
            raise ValueError("Missing harness source: " + entry["target"])


def apply_install(home, state_dir, record):
    for relative in record["created_dirs"]:
        safe_path(home, relative).mkdir(exist_ok=True)
    for number, entry in enumerate(record["entries"]):
        dest = safe_path(home, entry["path"])
        backup = state_dir / "backups" / str(number)
        if entry["original"] is not None and not present(backup):
            dest.rename(backup)
        if not present(dest):
            dest.symlink_to(entry["target"], target_is_directory=Path(entry["target"]).is_dir())
    print("Installed {} bindings; originals retained in {}".format(len(record["entries"]), state_dir))


def apply_uninstall(home, state_dir, record):
    record["operation"] = "uninstall"
    save(state_dir, record)
    for number, entry in enumerate(record["entries"]):
        dest = safe_path(home, entry["path"])
        backup = state_dir / "backups" / str(number)
        if present(backup):
            if installed(dest, entry["target"]):
                dest.unlink()
            backup.rename(dest)
        elif entry["original"] is None and installed(dest, entry["target"]):
            dest.unlink()
    # Empty directories created by this installer may now contain unrelated user files.
    for relative in reversed(record["created_dirs"]):
        parent = safe_path(home, relative)
        if parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
    if (state_dir / "backups").exists():
        (state_dir / "backups").rmdir()
    temporary = state_dir / "state.json.tmp"
    if temporary.exists():
        temporary.unlink()
    (state_dir / "state.json").unlink()
    state_dir.rmdir()
    if record["created_home"] and not any(home.iterdir()):
        home.rmdir()
    print("Uninstalled; original destinations restored")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--dry-run", action="store_true")
    action.add_argument("--uninstall", action="store_true")
    args = parser.parse_args(argv)
    home = args.home.expanduser().resolve()
    state_dir = home / STATE_DIR
    try:
        if home.exists() and not home.is_dir():
            raise ValueError("Home must be a directory")
        if state_dir.is_symlink():
            raise ValueError("Installation state must not be a symlink")
        if state_dir.is_dir() and not (state_dir / "state.json").exists():
            # A stop before the first journal rename or after final journal removal
            # leaves no moved originals. Never infer this if any backup survives.
            backups = state_dir / "backups"
            allowed = {"backups", "state.json.tmp"}
            if (any(p.name not in allowed for p in state_dir.iterdir()) or
                    backups.is_symlink() or (backups.exists() and
                    (not backups.is_dir() or any(backups.iterdir()))) or
                    (state_dir / "state.json.tmp").is_dir()):
                raise ValueError("Missing journal with retained data; preserve state for manual recovery")
            if args.dry_run:
                print("Dry run; empty interrupted state can be recovered; no files changed")
                return 0
            temporary = state_dir / "state.json.tmp"
            if present(temporary):
                temporary.unlink()
            if backups.exists():
                backups.rmdir()
            state_dir.rmdir()
        new, skipped = [], []
        if state_dir.exists():
            record = json.loads((state_dir / "state.json").read_text(encoding="utf-8"))
            verify_state(home, state_dir, record, args.uninstall)
            if not args.uninstall:
                # Bindings added to the inventory after this installation are linked without an uninstall.
                extra, skipped = plan(home, known={entry["path"] for entry in record["entries"]})
                new = extra["entries"]
                record["entries"].extend(new)
                record["created_dirs"] = sorted(set(record["created_dirs"]) | set(extra["created_dirs"]), key=depth)
        elif args.uninstall:
            print("No installation record; nothing changed")
            return 0
        else:
            record, skipped = plan(home)
            new = record["entries"]
        for path, owner in skipped:
            print("Skipped {}: it links to {}, so that repository keeps it".format(home / path, owner))
        if args.dry_run:
            for entry in record["entries"]:
                print("{} -> {}".format(home / entry["path"], entry["target"]))
            print("Dry run; no files changed")
        elif args.uninstall:
            apply_uninstall(home, state_dir, record)
        else:
            if not state_dir.exists():
                home.mkdir(parents=True, exist_ok=True)
                state_dir.mkdir(mode=0o700)
                (state_dir / "backups").mkdir()
                save(state_dir, record)
            elif new:
                save(state_dir, record)  # Journal the new entries before any original moves.
            apply_install(home, state_dir, record)
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print("Install error: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
