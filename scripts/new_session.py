#!/usr/bin/env python3
"""Open and close dated Claude Code session logs with a canonical schema."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _paths import find_repo_root, now_rfc3339  # noqa: E402

CANONICAL_FIELDS = (
    "session_id",
    "started",
    "ended",
    "task",
    "intent",
    "gap_analysis",
    "stack_decisions",
    "external_repos",
    "subagents",
    "knowledge_updates",
    "changes",
    "verification",
    "assumptions",
    "open_items",
)

SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(text: str, fallback: str = "session") -> str:
    slug = SLUG_RE.sub("-", text.strip().lower()).strip("-")
    slug = slug[:60] or fallback
    return slug


def logs_root(repo: Path) -> Path:
    return repo / ".claude" / "logs"


def index_path(repo: Path) -> Path:
    return repo / ".claude" / "sessions_index.md"


def session_template(session_id: str, started: str, task: str, slug: str) -> str:
    return f"""---
session_id: {session_id}
started: {started}
ended:
task: {task}
intent: ""
---

# {session_id}

## intent

<!-- Distilled goal (1-2 sentences). -->

## gap_analysis

- Current state:
- Target state:
- Gaps:

## stack_decisions

<!-- Choices and rejected alternatives; link ADRs in docs/decisions/. -->

## external_repos

| name | url | license | category | why |
| --- | --- | --- | --- | --- |
|  |  |  | managerial \\| operational |  |

## subagents

| role | skills_loaded | brief_summary | verification_method |
| --- | --- | --- | --- |
|  |  |  |  |

## knowledge_updates

<!-- OKF concepts, edges, schemas, vocabularies. -->

## changes

<!-- Files touched and why. -->

## verification

<!-- Exact commands run and actual results. -->

## assumptions

<!-- Decisions made autonomously. -->

## open_items

<!-- One consolidated list: blockers, untested platforms, follow-up questions. -->
"""


def prepend_index(repo: Path, rel_link: str, started_label: str, slug: str, status: str) -> None:
    path = index_path(repo)
    path.parent.mkdir(parents=True, exist_ok=True)
    heading = "# Session index\n\n"
    entry = f"- [{started_label}]({rel_link}) — {slug} — {status}\n"
    if not path.is_file():
        path.write_text(heading + entry, encoding="utf-8")
        return
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    if not any(line.startswith("#") for line in lines):
        path.write_text(heading + entry + text)
        return
    rebuilt: list[str] = []
    placed = False
    i = 0
    while i < len(lines):
        line = lines[i]
        rebuilt.append(line)
        if not placed and line.startswith("#"):
            i += 1
            if i < len(lines) and lines[i].strip() == "":
                rebuilt.append(lines[i])
                i += 1
            else:
                rebuilt.append("\n")
            rebuilt.append(entry)
            rebuilt.extend(lines[i:])
            placed = True
            break
        i += 1
    if not placed:
        rebuilt = [heading, entry] + lines
    path.write_text("".join(rebuilt), encoding="utf-8")


def update_index_status(repo: Path, rel_link: str, status: str) -> None:
    path = index_path(repo)
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    new_lines = []
    for line in lines:
        if f"]({rel_link})" in line:
            line = re.sub(r"—\s+\w+\s*$", f"— {status}", line.rstrip()) + "\n"
        new_lines.append(line)
    path.write_text("".join(new_lines), encoding="utf-8")


def open_session(repo: Path, slug: str, task: str) -> Path:
    from datetime import datetime

    now = datetime.now().astimezone()
    day = now.strftime("%Y-%m-%d")
    hm = now.strftime("%H%M")
    slug = slugify(slug or task or "session")
    session_id = f"{day}_{hm}_{slug}"
    started = now_rfc3339()
    folder = logs_root(repo) / day
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{hm}_{slug}.md"
    # Avoid clobbering an existing log from the same minute.
    if path.exists():
        suffix = 2
        while True:
            alt = folder / f"{hm}_{slug}-{suffix}.md"
            if not alt.exists():
                path = alt
                session_id = f"{day}_{hm}_{slug}-{suffix}"
                break
            suffix += 1
    path.write_text(session_template(session_id, started, task.replace("\n", " ").strip(), slug), encoding="utf-8")
    rel = path.relative_to(repo / ".claude").as_posix()
    label = now.strftime("%Y-%m-%d %H:%M")
    prepend_index(repo, rel, label, slug, "open")
    return path


def _set_frontmatter_field(text: str, key: str, value: str) -> str:
    # Only match the rest of the *same* line. Do not let \s consume a newline
    # after an empty "ended:" field, or the next key would be overwritten.
    pattern = re.compile(rf"^{re.escape(key)}:[ \t]*.*$", re.MULTILINE)
    if pattern.search(text):
        return pattern.sub(f"{key}: {value}", text, count=1)
    # Insert before closing --- if possible
    if text.startswith("---"):
        close = text.find("\n---", 3)
        if close != -1:
            return text[:close] + f"\n{key}: {value}" + text[close:]
    return f"{key}: {value}\n" + text


def _section_replace_or_append(text: str, heading: str, body: str) -> str:
    pattern = re.compile(
        rf"(^## {re.escape(heading)}\s*\n)(.*?)(?=^## |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    replacement = f"## {heading}\n\n{body.rstrip()}\n\n"

    def _sub(match: re.Match[str]) -> str:
        return replacement

    if pattern.search(text):
        return pattern.sub(_sub, text, count=1)
    return text.rstrip() + "\n\n" + replacement


def close_session(path: Path, verification: str | None = None) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"Session log not found: {path}")
    text = path.read_text(encoding="utf-8")
    ended = now_rfc3339()
    text = _set_frontmatter_field(text, "ended", ended)
    if verification:
        text = _section_replace_or_append(text, "verification", verification)
    elif re.search(r"^## verification\s*$", text, re.MULTILINE):
        # Leave existing section; ensure it is not empty after close if already filled.
        pass
    path.write_text(text, encoding="utf-8")
    # Update index status if we can find the repo root
    repo = find_repo_root(path)
    try:
        rel = path.resolve().relative_to((repo / ".claude").resolve()).as_posix()
        update_index_status(repo, rel, "closed")
    except ValueError:
        pass
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Open or close a dated session log.")
    parser.add_argument("--root", default=None, help="Repo root (default: auto-detect)")
    parser.add_argument("--slug", default="", help="Short slug for the log filename")
    parser.add_argument("--task", default="", help="User request / task line")
    parser.add_argument("--close", default=None, metavar="PATH", help="Close an existing session log")
    parser.add_argument("--verification", default="", help="Verification notes written on --close")
    args = parser.parse_args(argv)

    if args.close:
        path = Path(args.close).expanduser()
        if not path.is_absolute():
            root = find_repo_root(Path(args.root) if args.root else None)
            candidate = (root / path).resolve()
            if candidate.is_file():
                path = candidate
            else:
                path = Path(args.close).expanduser().resolve()
        closed = close_session(path, args.verification or None)
        print(f"Closed session log: {closed}")
        return 0

    root = find_repo_root(Path(args.root) if args.root else None)
    path = open_session(root, args.slug, args.task)
    print(f"Opened session log: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
