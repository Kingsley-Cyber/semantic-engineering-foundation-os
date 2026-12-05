#!/usr/bin/env python3
"""Generate a cross-platform repo tree and splice it into README.md / docs/TREE.md."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _paths import EXCLUDE_DIR_NAMES, find_repo_root, should_skip_dir  # noqa: E402

START_MARKER = "<!-- REPO_TREE_START -->"
END_MARKER = "<!-- REPO_TREE_END -->"

TREE_SECTION = """## Repo Tree

<!-- REPO_TREE_START -->
{tree}
<!-- REPO_TREE_END -->
"""


def build_tree(root: Path) -> str:
    root = root.resolve()
    lines = [root.name + "/"]

    def walk(directory: Path, prefix: str, rel: str) -> None:
        try:
            entries = list(directory.iterdir())
        except OSError:
            return
        visible = []
        for entry in entries:
            name = entry.name
            child_rel = f"{rel}/{name}".lstrip("/") if rel else name
            if entry.is_dir() and should_skip_dir(name, child_rel):
                continue
            if name in {".DS_Store"} or name.endswith(".pyc"):
                continue
            if name in EXCLUDE_DIR_NAMES:
                continue
            visible.append(entry)
        visible.sort(key=lambda p: (not p.is_dir(), p.name.lower(), p.name))
        for i, entry in enumerate(visible):
            last = i == len(visible) - 1
            branch = "└── " if last else "├── "
            extension = "    " if last else "│   "
            suffix = "/" if entry.is_dir() else ""
            lines.append(f"{prefix}{branch}{entry.name}{suffix}")
            if entry.is_dir():
                child_rel = f"{rel}/{entry.name}".lstrip("/") if rel else entry.name
                walk(entry, prefix + extension, child_rel)

    walk(root, "", "")
    return "```\n" + "\n".join(lines) + "\n```"


def splice(text: str, tree: str, missing: str = "append") -> str:
    if START_MARKER in text and END_MARKER in text:
        start = text.index(START_MARKER) + len(START_MARKER)
        end = text.index(END_MARKER)
        # Preserve a newline after the start marker and before the end marker.
        return text[:start] + "\n" + tree + "\n" + text[end:]
    if missing == "append":
        block = "\n\n" + TREE_SECTION.format(tree=tree)
        return text.rstrip() + block + "\n"
    return text


def update_file(path: Path, tree: str, missing: str) -> bool:
    if not path.is_file():
        return False
    original = path.read_text(encoding="utf-8")
    updated = splice(original, tree, missing=missing)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        return True
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update README.md repo tree markers.")
    parser.add_argument("--root", default=None, help="Repo root (default: auto-detect)")
    parser.add_argument("--stdout", action="store_true", help="Print the tree instead of writing files")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    root = find_repo_root(Path(args.root) if args.root else None)
    tree = build_tree(root)
    if args.stdout:
        print(tree)
        return 0
    if args.dry_run:
        print(tree)
        return 0
    changed = []
    if (root / "README.md").is_file():
        if update_file(root / "README.md", tree, missing="append"):
            changed.append("README.md")
    tree_doc = root / "docs" / "TREE.md"
    if tree_doc.is_file():
        if update_file(tree_doc, tree, missing="append"):
            changed.append("docs/TREE.md")
    if changed:
        print("Updated: " + ", ".join(changed))
    else:
        print("Repo tree already up to date (or no README.md / docs/TREE.md found).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
