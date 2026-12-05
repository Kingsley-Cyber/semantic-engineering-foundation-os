"""Cross-platform path helpers for claude-kr-kit (stdlib only, Python >= 3.10)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

EXCLUDE_DIR_NAMES = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".idea",
    ".vs",
    ".DS_Store",
}

# Directory *paths* (posix, relative) that should be skipped entirely.
EXCLUDE_REL_PREFIXES = (
    ".claude/graph",
    "graft",
    "graphify-out",
)


def env_project_dir() -> Path | None:
    raw = os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("CLAUDE_KR_ROOT")
    if raw:
        return Path(raw).expanduser().resolve()
    return None


def find_repo_root(start: Path | str | None = None) -> Path:
    """Walk upward looking for .claude, .git, or CLAUDE.md."""
    if start is not None:
        cur = Path(start).expanduser().resolve()
    else:
        env = env_project_dir()
        cur = env if env is not None else Path.cwd().resolve()
    if cur.is_file():
        cur = cur.parent
    for candidate in [cur, *cur.parents]:
        if (candidate / ".claude").is_dir() or (candidate / ".git").exists() or (
            candidate / "CLAUDE.md"
        ).is_file():
            return candidate
    return cur


def scripts_dir() -> Path:
    return Path(__file__).resolve().parent


def hooks_dir() -> Path:
    return scripts_dir().parent / "hooks"


def rel_posix(path: Path | str, root: Path) -> str:
    resolved = Path(path).resolve()
    try:
        return resolved.relative_to(root.resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def file_id(path: Path | str, root: Path) -> str:
    """Canonical shared ID for a file. AST and OKF layers must reuse this, then align symbols via ir_map."""
    return f"file:{rel_posix(path, root)}"


def should_skip_dir(name: str, rel_posix_path: str) -> bool:
    if name in EXCLUDE_DIR_NAMES:
        return True
    rel = rel_posix_path.strip("/")
    for prefix in EXCLUDE_REL_PREFIXES:
        if rel == prefix or rel.startswith(prefix + "/"):
            return True
    return False


def iter_files(root: Path, suffixes: tuple[str, ...] | None = None):
    """Walk a repo, skipping excluded directories. Yields resolved Paths."""
    root = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root):
        dpath = Path(dirpath)
        rel_dir = rel_posix(dpath, root)
        if rel_dir == ".":
            rel_dir = ""
        dirnames[:] = sorted(
            n
            for n in dirnames
            if not should_skip_dir(n, f"{rel_dir}/{n}".lstrip("/") if rel_dir else n)
        )
        for name in sorted(filenames):
            if name.endswith(".pyc") or name == ".DS_Store":
                continue
            path = dpath / name
            if suffixes and path.suffix.lower() not in suffixes and name not in suffixes:
                continue
            yield path


def resolve_python(preferred: str | None = None) -> str:
    """Return a verified local Python executable path (or a PATH name as last resort)."""
    import shutil

    candidates: list[str] = []
    if preferred:
        candidates.append(preferred)
    if sys.executable:
        candidates.append(sys.executable)
    for name in ("python3", "python"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    for raw in candidates:
        path = Path(raw).expanduser()
        # Use the invoked path (e.g. /usr/bin/python3) rather than the
        # versioned symlink target, so hooks and tests stay stable.
        if path.is_file():
            return str(path.absolute())
        which = shutil.which(raw)
        if which:
            return str(Path(which).expanduser().absolute())
    return sys.executable or "python3"


def now_rfc3339() -> str:
    from datetime import datetime, timezone

    stamp = datetime.now().astimezone()
    # Keep a colon in the offset (RFC-3339); Python's isoformat already does.
    text = stamp.isoformat(timespec="seconds")
    if text.endswith("+00:00"):
        # Prefer explicit local offset; only emit Z when truly UTC and that's the local zone.
        if stamp.tzinfo == timezone.utc or stamp.utcoffset() == timezone.utc.utcoffset(stamp):
            return text[:-6] + "Z"
    return text
