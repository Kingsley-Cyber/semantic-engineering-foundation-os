#!/usr/bin/env python3
"""Install (or remove) the local-gpu-offload skill for every coding agent on this machine.

  python3 install.py              link the skill into each harness, put `offload` on PATH, add a short pointer
                                  to each harness's global instruction file
  python3 install.py --check      show what is installed, change nothing
  python3 install.py --uninstall  undo all of it

Idempotent. macOS, Linux, Windows (where symlinks are not allowed it copies, and writes offload.cmd).
The pointer block sits between markers, so re-running replaces it and --uninstall removes it exactly.
"""
from __future__ import annotations

import os
import pathlib
import shutil
import sys

SKILL = pathlib.Path(__file__).resolve().parent
NAME = SKILL.name
HOME = pathlib.Path.home()
WIN = os.name == "nt"

# Skill folders. Only harnesses whose home folder exists are touched. One copy per folder that a harness reads:
# ~/.claude/skills: Claude Code (OpenCode reads it too).
# ~/.agents/skills: the shared Agent Skills folder; Codex, Gemini CLI and OpenCode read it.
# Antigravity and Cursor have their own folders.
SKILL_DIRS = [
    (HOME / ".claude", HOME / ".claude" / "skills"),
    (HOME / ".agents", HOME / ".agents" / "skills"),
    (HOME / ".gemini" / "antigravity", HOME / ".gemini" / "antigravity" / "skills"),
    (HOME / ".cursor", HOME / ".cursor" / "skills"),
]
# Older install targets that made duplicate skills (Gemini CLI and OpenCode also read ~/.agents/skills).
STALE_DIRS = [HOME / ".gemini" / "skills", HOME / ".config" / "opencode" / "skills"]
# Global instruction files that every session of that harness reads.
POINTER_FILES = [
    (HOME / ".claude", HOME / ".claude" / "CLAUDE.md"),
    (HOME / ".codex", HOME / ".codex" / "AGENTS.md"),
    (HOME / ".gemini", HOME / ".gemini" / "GEMINI.md"),
    (HOME / ".config" / "opencode", HOME / ".config" / "opencode" / "AGENTS.md"),
]
BIN = HOME / ".local" / "bin"
START = f"<!-- {NAME}:start (managed by local-ai-stack/skills/{NAME}/install.py; edit there) -->"
END = f"<!-- {NAME}:end -->"
POINTER = f"""{START}
## Local GPU offload (free tokens): a rule, not a hint
The user has a free local GPU server (aibox, 96 GB: Qwen4 35B-A3B at about 230 tok/s, 262k context, vision).
Rule: when a task needs the same reading or judgment over more than 5 files or items, or more than about 30k
tokens of text (summarize, classify, label, extract, triage, describe images), your first step is `offload`
(`offload map` / `offload ask -f`), not reading the content yourself. Read the `{NAME}` skill for commands.
Then check the result with targeted checks (grep for the patterns that matter, run tests, read only the items
that look wrong): re-reading every input throws the saving away. Also offload drafts of fixtures, docstrings
and commit messages. Keep tool use, design decisions and final review yourself. If `offload status` exits 3,
the server is off: do the work yourself.
{END}"""


def link(src: pathlib.Path, dst: pathlib.Path):
    if dst.is_symlink() or dst.exists():
        if dst.is_symlink() and dst.resolve() == src.resolve():
            return "ok"
        if dst.is_symlink() or (dst / ".offload-copy").exists():
            remove(dst)
        else:
            return f"SKIPPED: {dst} exists and is not ours"
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        dst.symlink_to(src, target_is_directory=src.is_dir())
        return "linked"
    except OSError:  # Windows without symlink rights
        if src.is_dir():
            shutil.copytree(src, dst)
            (dst / ".offload-copy").write_text("copied by install.py; re-run install.py after changes\n")
        else:
            shutil.copy2(src, dst)
        return "copied"


def remove(p: pathlib.Path):
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)


def set_pointer(f: pathlib.Path, on: bool):
    text = f.read_text() if f.exists() else ""
    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        text = (text[:a].rstrip("\n") + "\n" + text[b:].lstrip("\n")) if not on else text[:a] + POINTER + text[b:]
        state = "updated" if on else "removed"
    elif on:
        text = text.rstrip("\n") + ("\n\n" if text.strip() else "") + POINTER + "\n"
        state = "added"
    else:
        return "absent"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text if text.strip() else "")
    return state


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--install"
    if mode not in ("--install", "--check", "--uninstall"):
        sys.exit(__doc__)
    report = []
    for home, d in SKILL_DIRS:
        if not home.exists():
            continue
        dst = d / NAME
        if mode == "--check":
            report.append((str(dst), "linked" if dst.is_symlink() else ("copy" if dst.exists() else "missing")))
        elif mode == "--install":
            report.append((str(dst), link(SKILL, dst)))
        elif dst.is_symlink() or (dst / ".offload-copy").exists():
            remove(dst)
            report.append((str(dst), "removed"))
    if mode != "--check":
        for d in STALE_DIRS:
            dst = d / NAME
            if dst.is_symlink() or (dst / ".offload-copy").exists():
                remove(dst)
                report.append((str(dst), "removed (dup)"))
    script = SKILL / "scripts" / "offload.py"
    shim = BIN / ("offload.cmd" if WIN else "offload")
    if mode == "--install":
        BIN.mkdir(parents=True, exist_ok=True)
        if WIN:
            shim.write_text(f'@echo off\r\npython "{script}" %*\r\n')
            report.append((str(shim), "written"))
        else:
            script.chmod(0o755)
            report.append((str(shim), link(script, shim)))
    elif mode == "--uninstall" and (shim.is_symlink() or shim.exists()):
        shim.unlink()
        report.append((str(shim), "removed"))
    else:
        report.append((str(shim), "present" if shim.exists() else "missing"))
    for home, f in POINTER_FILES:
        if not home.exists():
            continue
        if mode == "--check":
            report.append((str(f), "pointer present" if f.exists() and START in f.read_text() else "no pointer"))
        else:
            report.append((str(f), set_pointer(f, mode == "--install")))
    for path, state in report:
        print(f"{state:16s} {path}")
    if mode == "--install" and shutil.which("offload") is None:
        print(f"NOTE: {BIN} is not on PATH; add it, or call {script} directly.")


if __name__ == "__main__":
    main()
