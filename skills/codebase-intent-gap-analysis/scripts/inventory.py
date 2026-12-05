#!/usr/bin/env python3
"""Emit a read-only, secret-safe repository inventory as JSON."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path


MANIFEST_NAMES = {
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "docker-compose.yml",
    "docker-compose.yaml",
    "compose.yml",
    "compose.yaml",
    "Makefile",
}
INSTRUCTION_NAMES = {"AGENTS.md", "CLAUDE.md", "README.md"}
ENTRYPOINT_MARKERS = (
    "if __name__ == \"__main__\"",
    "if __name__ == '__main__'",
    "FastAPI(",
    "FastMCP(",
    "console_scripts",
    "[project.scripts]",
)
SKIP_PARTS = {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__"}


def run_git(repo: Path, *args: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def candidate_files(repo: Path) -> list[Path]:
    tracked = run_git(repo, "ls-files", "-co", "--exclude-standard")
    if tracked is not None:
        return sorted(
            (repo / line for line in tracked.splitlines() if line),
            key=lambda path: path.as_posix(),
        )
    return sorted(
        (path for path in repo.rglob("*") if path.is_file() and not SKIP_PARTS.intersection(path.parts)),
        key=lambda path: path.as_posix(),
    )


def is_safe_text(path: Path) -> bool:
    if path.name.startswith(".env") or path.suffix.lower() in {".key", ".pem", ".p12", ".pfx"}:
        return False
    try:
        return path.stat().st_size <= 1_000_000
    except OSError:
        return False


def rel(path: Path, repo: Path) -> str:
    try:
        return path.relative_to(repo).as_posix()
    except ValueError:
        return str(path)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def build_inventory(repo: Path, plan: Path | None) -> dict[str, object]:
    files = [path for path in candidate_files(repo) if path.exists() and path.is_file()]
    relative_paths = {path: Path(rel(path, repo)) for path in files}
    extensions = Counter(path.suffix.lower() or "[none]" for path in files)
    manifests = [rel(path, repo) for path in files if path.name in MANIFEST_NAMES]
    instructions = [rel(path, repo) for path in files if path.name in INSTRUCTION_NAMES or "docs/adr" in rel(path, repo)]
    tests = [
        rel(path, repo)
        for path in files
        if "tests" in relative_paths[path].parts or path.name.startswith("test_")
    ]
    schemas = [
        rel(path, repo)
        for path in files
        if "schema" in path.name.lower() or "schemas" in relative_paths[path].parts
    ]
    entrypoints: list[dict[str, object]] = []
    marker_counts_by_scope: dict[str, Counter[str]] = {
        "source": Counter(),
        "tests": Counter(),
        "docs": Counter(),
        "other": Counter(),
    }

    for path in files:
        if not is_safe_text(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        markers = [marker for marker in ENTRYPOINT_MARKERS if marker in text]
        relative_parts = relative_paths[path].parts
        is_test = "tests" in relative_parts or path.name.startswith("test_")
        if markers and not is_test:
            entrypoints.append({"path": rel(path, repo), "markers": markers})
        if is_test:
            marker_scope = "tests"
        elif path.suffix.lower() in {".md", ".rst", ".txt"} or "docs" in relative_parts:
            marker_scope = "docs"
        elif path.suffix.lower() in {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt"}:
            marker_scope = "source"
        else:
            marker_scope = "other"
        for marker in ("TODO", "FIXME", "NotImplementedError", "PLACEHOLDER"):
            marker_counts_by_scope[marker_scope][marker] += text.count(marker)

    status = run_git(repo, "status", "--short", "--branch")
    revision = run_git(repo, "rev-parse", "HEAD")
    branch = run_git(repo, "branch", "--show-current")
    plan_info: dict[str, str] | None = None
    if plan is not None:
        resolved = plan.resolve()
        if not resolved.is_file():
            raise FileNotFoundError(f"plan does not exist: {resolved}")
        plan_info = {"path": str(resolved), "content_hash": sha256(resolved)}

    return {
        "repository": str(repo),
        "git": {"branch": branch, "revision": revision, "status": status},
        "plan": plan_info,
        "counts": {"files": len(files), "tests": len(tests), "schemas": len(schemas)},
        "extensions": dict(extensions.most_common()),
        "manifests": sorted(manifests),
        "instructions_and_adrs": sorted(instructions),
        "entrypoint_candidates": entrypoints,
        "test_files": sorted(tests),
        "schema_files": sorted(schemas),
        "implementation_markers": {
            marker: count for marker, count in marker_counts_by_scope["source"].items() if count
        },
        "marker_counts_by_scope": {
            scope: {marker: count for marker, count in counts.items() if count}
            for scope, counts in marker_counts_by_scope.items()
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--plan", type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    if not repo.is_dir():
        parser.error(f"repository does not exist: {repo}")
    print(json.dumps(build_inventory(repo, args.plan), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
