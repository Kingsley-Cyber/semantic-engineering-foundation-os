#!/usr/bin/env python3
"""Safely migrate ~/.claude to the merged OKF/KR setup without losing existing files."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path


def resolve_python_cmd() -> str:
    exe = sys.executable
    if exe and Path(exe).exists():
        return exe
    for name in ("python3", "python"):
        found = shutil.which(name)
        if found:
            return found
    return "python3"


def quote_cmd_part(part: str) -> str:
    if any(ch.isspace() for ch in part):
        return f'"{part}"'
    return part


def build_global_hooks(claude_dir: Path, py_cmd: str) -> dict:
    py_q = quote_cmd_part(py_cmd)
    hooks_dir = claude_dir / "hooks"
    return {
        "SessionStart": [
            {
                "matcher": "startup|resume|compact",
                "hooks": [
                    {
                        "type": "command",
                        "command": f"{py_q} {quote_cmd_part(str(hooks_dir / 'session_start.py'))}",
                        "timeout": 60,
                    }
                ],
            }
        ],
        "PreToolUse": [
            {
                "matcher": "Bash|Read|Edit|Write|PowerShell|WSL",
                "hooks": [
                    {
                        "type": "command",
                        "command": f"{py_q} {quote_cmd_part(str(hooks_dir / 'pre_tool_guard.py'))}",
                        "timeout": 15,
                    }
                ],
            }
        ],
        "Stop": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": f"{py_q} {quote_cmd_part(str(hooks_dir / 'stop_gate.py'))}",
                        "timeout": 30,
                    }
                ]
            }
        ],
    }


def copy_tree_preserve(src: Path, dst: Path, overwrite_files: set[str], dry_run: bool, actions: list[str]) -> None:
    if not src.exists():
        return
    for item in sorted(src.rglob("*")):
        rel = item.relative_to(src)
        target = dst / rel
        if item.is_dir():
            if not target.exists():
                actions.append(f"mkdir {target}")
                if not dry_run:
                    target.mkdir(parents=True, exist_ok=True)
            continue
        if target.exists() and rel.as_posix() not in overwrite_files:
            actions.append(f"keep existing {target}")
            continue
        actions.append(f"{'update' if target.exists() else 'write'} {target}")
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def migrate(kit_root: Path, claude_dir: Path, dry_run: bool = False) -> list[str]:
    actions: list[str] = []
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backups_dir = claude_dir / "backups" / f"migration-{stamp}"

    if not dry_run:
        claude_dir.mkdir(parents=True, exist_ok=True)
        backups_dir.mkdir(parents=True, exist_ok=True)

    # 1. Back up and replace CLAUDE.md with CLAUDE.global.md
    claude_md = claude_dir / "CLAUDE.md"
    if claude_md.exists():
        actions.append(f"backup {claude_md} -> {backups_dir / 'CLAUDE.md'}")
        if not dry_run:
            shutil.copy2(claude_md, backups_dir / "CLAUDE.md")
    actions.append(f"write {claude_md} (merged global CLAUDE.md)")
    if not dry_run:
        shutil.copy2(kit_root / "CLAUDE.global.md", claude_md)

    # 2. Copy kit hooks, scripts, skills, agents without overwriting user's custom files
    #    (kit-owned hook/script files are updated; existing non-kit skills/agents/hooks stay intact)
    kit_claude = kit_root / ".claude"
    kit_owned_hooks = {"session_start.py", "pre_tool_guard.py", "stop_gate.py"}
    kit_owned_scripts = {"_okf.py", "bootstrap.py", "migrate_global.py", "new_session.py", "snapshot_graph.py", "update_tree.py", "validate_okf.py"}
    kit_owned_agents = {"kr-librarian.md", "verifier.md", "oss-scout.md", "builder.md"}
    kit_owned_skills = {
        "okf-authoring/SKILL.md",
        "kr-modeling/SKILL.md",
        "session-ops/SKILL.md",
        "github-oss-radar/SKILL.md",
        "retrieval-eval/SKILL.md",
    }

    copy_tree_preserve(kit_claude / "hooks", claude_dir / "hooks", kit_owned_hooks, dry_run, actions)
    copy_tree_preserve(kit_claude / "scripts", claude_dir / "scripts", kit_owned_scripts, dry_run, actions)
    copy_tree_preserve(kit_claude / "agents", claude_dir / "agents", kit_owned_agents, dry_run, actions)
    copy_tree_preserve(kit_claude / "skills", claude_dir / "skills", kit_owned_skills, dry_run, actions)

    # 3. Merge hooks into settings.json, preserving all existing settings
    settings_path = claude_dir / "settings.json"
    existing: dict = {}
    if settings_path.exists():
        actions.append(f"backup {settings_path} -> {backups_dir / 'settings.json'}")
        if not dry_run:
            shutil.copy2(settings_path, backups_dir / "settings.json")
        existing = json.loads(settings_path.read_text(encoding="utf-8"))

    py_cmd = resolve_python_cmd()
    existing_hooks = existing.get("hooks") if isinstance(existing.get("hooks"), dict) else {}
    new_hooks = build_global_hooks(claude_dir, py_cmd)
    merged_hooks = dict(existing_hooks)
    for event_name, entries in new_hooks.items():
        current = merged_hooks.get(event_name)
        if not isinstance(current, list):
            merged_hooks[event_name] = entries
            continue
        # Remove prior claude-kr-kit hook entries if re-running, keep user's custom hooks (e.g. laban-notation)
        filtered = [
            entry
            for entry in current
            if not any(
                any(tag in str(h.get("command", "")) for tag in ("session_start.py", "pre_tool_guard.py", "stop_gate.py"))
                for h in (entry.get("hooks") or [])
                if isinstance(h, dict)
            )
        ]
        merged_hooks[event_name] = filtered + entries

    existing["hooks"] = merged_hooks
    actions.append(f"merge hooks into {settings_path} (python={py_cmd})")
    if not dry_run:
        settings_path.write_text(json.dumps(existing, indent=2) + "\n", encoding="utf-8")

    return actions


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate ~/.claude to merged KR/OKF setup.")
    parser.add_argument("--claude-dir", default=str(Path.home() / ".claude"), help="Target .claude directory")
    parser.add_argument("--kit-root", default=str(Path(__file__).resolve().parents[2]), help="Path to claude-kr-kit")
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing")
    args = parser.parse_args()

    actions = migrate(Path(args.kit_root).resolve(), Path(args.claude_dir).expanduser().resolve(), dry_run=args.dry_run)
    for line in actions:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
