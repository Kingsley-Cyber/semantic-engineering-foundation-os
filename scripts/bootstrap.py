#!/usr/bin/env python3
"""Install or refresh claude-kr-kit into a target repository (macOS / Linux / Windows)."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _paths import now_rfc3339, resolve_python  # noqa: E402

HOOK_SCRIPTS = {
    "SessionStart": "session_start.py",
    "PreToolUse": "pre_tool_guard.py",
    "Stop": "stop_gate.py",
}

PRE_TOOL_MATCHER = "Bash|Read|Edit|Write"

COPY_CLAUDE_SUBDIRS = ("hooks", "scripts", "agents", "skills")


def detect_kit_root(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit.expanduser().resolve()
    import os

    env = os.environ.get("CLAUDE_KR_KIT_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    here = Path(__file__).resolve()
    # .claude/scripts/bootstrap.py → walk up until template/ and .claude/ exist.
    for candidate in [here.parent, *here.parents]:
        if (candidate / "template").is_dir() and (candidate / ".claude").is_dir():
            return candidate
        # Installed copy: kit root is the repo itself (template already consumed).
    # Fallback: parent of .claude
    if here.parent.name == "scripts" and here.parent.parent.name == ".claude":
        return here.parent.parent.parent
    return here.parent


def is_empty(path: Path) -> bool:
    if not path.exists():
        return True
    if path.is_dir():
        try:
            next(path.iterdir())
            return False
        except StopIteration:
            return True
    if path.is_file():
        return path.stat().st_size == 0 or not path.read_text(encoding="utf-8").strip()
    return False


def copy_file(src: Path, dest: Path, *, dry_run: bool, force: bool, log: list[str]) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True) if not dry_run else None
    if dest.exists() and not force and not is_empty(dest):
        log.append(f"keep     {dest}")
        return "kept"
    if dry_run:
        log.append(f"{'replace' if dest.exists() else 'create'}  {dest}")
        return "dry"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.is_file():
        shutil.copy2(src, dest)
    log.append(f"wrote    {dest}")
    return "wrote"


def copy_tree(src: Path, dest: Path, *, dry_run: bool, force: bool, log: list[str]) -> None:
    if not src.exists():
        log.append(f"skip     missing source {src}")
        return
    for path in src.rglob("*"):
        if path.is_dir():
            continue
        if path.name == ".DS_Store" or path.suffix == ".pyc" or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(src)
        copy_file(path, dest / rel, dry_run=dry_run, force=force, log=log)


def hook_entry(python: str, script_name: str, timeout: int) -> dict[str, Any]:
    return {
        "type": "command",
        "command": python,
        "args": [f"${{CLAUDE_PROJECT_DIR}}/.claude/hooks/{script_name}"],
        "timeout": timeout,
    }


def is_our_hook(handler: dict[str, Any], script_name: str) -> bool:
    args = handler.get("args") or []
    command = str(handler.get("command") or "")
    haystack = " ".join(str(a) for a in args) + " " + command
    return script_name in haystack


def build_hooks_block(python: str) -> dict[str, Any]:
    return {
        "SessionStart": [
            {
                "hooks": [hook_entry(python, "session_start.py", 60)],
            }
        ],
        "PreToolUse": [
            {
                "matcher": PRE_TOOL_MATCHER,
                "hooks": [hook_entry(python, "pre_tool_guard.py", 10)],
            }
        ],
        "Stop": [
            {
                "hooks": [hook_entry(python, "stop_gate.py", 30)],
            }
        ],
    }


def merge_settings(existing: dict[str, Any] | None, python: str) -> dict[str, Any]:
    settings = dict(existing or {})
    hooks = dict(settings.get("hooks") or {})
    desired = build_hooks_block(python)

    def merge_event(event: str, groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
        script = HOOK_SCRIPTS[event]
        current = list(hooks.get(event) or [])
        replaced = False
        new_groups = []
        for group in current:
            handlers = list(group.get("hooks") or [])
            kept = [h for h in handlers if not is_our_hook(h, script)]
            ours_here = any(is_our_hook(h, script) for h in handlers)
            if ours_here:
                # Replace our handler(s) with the freshly wired one; keep others.
                kept.extend(desired[event][0]["hooks"])
                new_group = dict(group)
                new_group["hooks"] = kept
                if event == "PreToolUse":
                    new_group["matcher"] = group.get("matcher") or PRE_TOOL_MATCHER
                new_groups.append(new_group)
                replaced = True
            else:
                new_groups.append(group)
        if not replaced:
            new_groups.extend(desired[event])
        return new_groups

    for event in ("SessionStart", "PreToolUse", "Stop"):
        hooks[event] = merge_event(event, desired[event])
    settings["hooks"] = hooks
    return settings


def load_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file() or is_empty(path):
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    return data


def write_settings(dest: Path, python: str, *, dry_run: bool, log: list[str]) -> None:
    existing = load_json(dest)
    backup_needed = dest.exists() and existing is None
    merged = merge_settings(existing, python)
    text = json.dumps(merged, indent=2) + "\n"
    if dry_run:
        log.append(f"write    {dest} (python={python})")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if backup_needed:
        bak = dest.with_suffix(dest.suffix + ".bak")
        shutil.copy2(dest, bak)
        log.append(f"backed up unreadable settings to {bak}")
    dest.write_text(text, encoding="utf-8")
    log.append(f"wrote    {dest} (hooks use {python})")


def maybe_write_claude_md(kit: Path, target: Path, *, dry_run: bool, force: bool, log: list[str]) -> None:
    src = kit / "CLAUDE.md"
    dest = target / "CLAUDE.md"
    if not src.is_file():
        log.append("skip     kit CLAUDE.md missing")
        return
    if dest.exists() and not force and not is_empty(dest):
        alt = target / "CLAUDE.kit.md"
        if not dry_run:
            shutil.copy2(src, alt)
        log.append(
            f"kept     {dest} (existing CLAUDE.md preserved). "
            f"Wrote kit copy to {alt}. Diff with: "
            f"git diff --no-index -- CLAUDE.md CLAUDE.kit.md"
        )
        return
    copy_file(src, dest, dry_run=dry_run, force=force, log=log)


def copy_templates(kit: Path, target: Path, *, dry_run: bool, force: bool, log: list[str]) -> None:
    template = kit / "template"
    if not template.is_dir():
        log.append("skip     no template/ directory in kit")
        return
    mapping = [
        (template / "README.md", target / "README.md"),
        (template / ".gitattributes", target / ".gitattributes"),
    ]
    docs_src = template / "docs"
    if docs_src.is_dir():
        for path in docs_src.rglob("*"):
            if path.is_file():
                mapping.append((path, target / "docs" / path.relative_to(docs_src)))
    knowledge_src = template / "knowledge"
    if knowledge_src.is_dir():
        for path in knowledge_src.rglob("*"):
            if path.is_file():
                mapping.append((path, target / "knowledge" / path.relative_to(knowledge_src)))
    for src, dest in mapping:
        copy_file(src, dest, dry_run=dry_run, force=force, log=log)


def ensure_dirs(target: Path, *, dry_run: bool, log: list[str]) -> None:
    for rel in (
        ".claude/logs",
        ".claude/graph",
        "docs/decisions",
        "docs/research",
        "knowledge/_canon",
        "knowledge/_drafts",
    ):
        path = target / rel
        if path.is_dir():
            continue
        if dry_run:
            log.append(f"mkdir    {path}")
        else:
            path.mkdir(parents=True, exist_ok=True)
            gitkeep = path / ".gitkeep"
            if not any(path.iterdir()) and not gitkeep.exists():
                gitkeep.write_text("", encoding="utf-8")
            log.append(f"mkdir    {path}")


def inspect_target(target: Path) -> dict[str, Any]:
    import platform

    readme = target / "README.md"
    claude = target / "CLAUDE.md"
    git = target / ".git"
    return {
        "target": str(target),
        "platform": platform.platform(),
        "system": platform.system(),
        "python": sys.version.split()[0],
        "has_git": git.exists(),
        "has_readme": readme.is_file() and not is_empty(readme),
        "has_claude_md": claude.is_file() and not is_empty(claude),
        "has_docs": (target / "docs").is_dir(),
        "has_knowledge": (target / "knowledge").is_dir(),
        "has_dot_claude": (target / ".claude").is_dir(),
        "inspected_at": now_rfc3339(),
    }


def run_initial_snapshot(target: Path, python: str, *, dry_run: bool, log: list[str]) -> None:
    script = target / ".claude" / "scripts" / "snapshot_graph.py"
    if dry_run:
        log.append(f"would run {python} {script} --phase start --lite --root {target}")
        return
    if not script.is_file():
        log.append("skip     snapshot_graph.py not installed yet")
        return
    import subprocess

    proc = subprocess.run(
        [python, str(script), "--phase", "start", "--lite", "--root", str(target)],
        cwd=str(target),
        capture_output=True,
        text=True,
        check=False,
    )
    log.append((proc.stdout or proc.stderr or "").strip() or f"snapshot exit {proc.returncode}")


def bootstrap(
    target: Path,
    *,
    kit_root: Path,
    dry_run: bool = False,
    force: bool = False,
    python: str | None = None,
    snapshot: bool = True,
) -> list[str]:
    log: list[str] = []
    target = target.expanduser().resolve()
    kit_root = kit_root.expanduser().resolve()
    if not target.exists():
        if dry_run:
            log.append(f"would mkdir {target}")
        else:
            target.mkdir(parents=True, exist_ok=True)
    py = resolve_python(python)
    info = inspect_target(target)
    log.append("inspect  " + json.dumps(info, sort_keys=True))
    log.append(f"python   {py}")

    # Copy .claude payload (never copy graph/logs caches).
    src_claude = kit_root / ".claude"
    dest_claude = target / ".claude"
    for sub in COPY_CLAUDE_SUBDIRS:
        copy_tree(src_claude / sub, dest_claude / sub, dry_run=dry_run, force=True if sub in {"hooks", "scripts"} else force, log=log)
        # hooks/scripts should stay in sync with the kit; agents/skills respect --force for existing files.
        # Wait: I used force=True for hooks/scripts always so updates work. That's correct.
    # For agents/skills I passed `force` from the flag. But I used a ternary inside the loop incorrectly
    # because I already passed force=True if hooks/scripts. Good.

    ensure_dirs(target, dry_run=dry_run, log=log)
    write_settings(dest_claude / "settings.json", py, dry_run=dry_run, log=log)
    maybe_write_claude_md(kit_root, target, dry_run=dry_run, force=force, log=log)
    copy_templates(kit_root, target, dry_run=dry_run, force=force, log=log)

    if snapshot:
        run_initial_snapshot(target, py, dry_run=dry_run, log=log)
    return log


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Install claude-kr-kit into a target repository without clobbering existing files."
    )
    parser.add_argument("--target", required=True, help="Destination repository root")
    parser.add_argument("--kit-root", default=None, help="Path to the claude-kr-kit folder")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overwrite existing non-empty files")
    parser.add_argument("--python", default=None, help="Python executable to wire into hooks")
    parser.add_argument("--no-snapshot", action="store_true", help="Skip the initial graph snapshot")
    parser.add_argument("--refresh-hooks", action="store_true", help="Only rewrite hook Python paths in settings.json")
    args = parser.parse_args(argv)

    target = Path(args.target).expanduser().resolve()
    kit = detect_kit_root(Path(args.kit_root) if args.kit_root else None)
    py = resolve_python(args.python)

    if args.refresh_hooks:
        log: list[str] = []
        write_settings(target / ".claude" / "settings.json", py, dry_run=args.dry_run, log=log)
        print("\n".join(log))
        return 0

    log = bootstrap(
        target,
        kit_root=kit,
        dry_run=args.dry_run,
        force=args.force,
        python=py,
        snapshot=not args.no_snapshot,
    )
    print("\n".join(log))
    if not args.dry_run:
        print("")
        print(f"Installed claude-kr-kit into {target}")
        print(f"Hooks will run with: {py}")
        if (target / "CLAUDE.kit.md").is_file() and (target / "CLAUDE.md").is_file():
            print("Existing CLAUDE.md was preserved. Review CLAUDE.kit.md and merge any new rules.")
        print("Next: validate with  python .claude/scripts/validate_okf.py")
        print("      update tree    python .claude/scripts/update_tree.py --root .")
    return 0


if __name__ == "__main__":
    sys.exit(main())
