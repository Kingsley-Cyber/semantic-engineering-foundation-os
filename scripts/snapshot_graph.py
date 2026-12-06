#!/usr/bin/env python3
"""Deterministic AST / import / Markdown-link graph snapshot, plus optional graft/graphify."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _okf import split_frontmatter  # noqa: E402
from _paths import file_id, find_repo_root, iter_files, now_rfc3339, rel_posix  # noqa: E402

PY_SUFFIXES = {".py"}
JS_SUFFIXES = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts"}
MD_SUFFIXES = {".md", ".mdx"}

IMPORT_RE = re.compile(
    r"""(?x)
    (?:
        import\s+(?:type\s+)?(?:[^'"\n]+?\s+from\s+)?['"]([^'"]+)['"]
      | import\s*\(\s*['"]([^'"]+)['"]\s*\)
      | (?:const|let|var)\s+.+\s*=\s*require\(\s*['"]([^'"]+)['"]\s*\)
      | export\s+(?:type\s+)?(?:\{[^}]*\}|\*\s+as\s+\w+|\w+)\s+from\s+['"]([^'"]+)['"]
    )
    """
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")

ID_POLICY = (
    "Namespaced IDs only: file:<posix-relpath> is the canonical file ID shared by "
    "AST and OKF layers. Symbol and concept IDs are prefixed (py:, js:, okf:, heading:). "
    "Link AST symbols to OKF concepts through explicit entity resolution / ir_map, "
    "never through accidental bare-name collisions."
)


def _run_optional(cmd: list[str], cwd: Path, timeout: int = 120) -> dict[str, Any]:
    executable = shutil.which(cmd[0])
    record: dict[str, Any] = {
        "command": cmd,
        "available": bool(executable),
        "ran": False,
        "exit_code": None,
        "output": "",
        "error": "",
    }
    if not executable:
        return record
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        record["ran"] = True
        record["exit_code"] = proc.returncode
        record["output"] = (proc.stdout or "")[-4000:]
        record["error"] = (proc.stderr or "")[-2000:]
    except (OSError, subprocess.TimeoutExpired) as exc:
        record["ran"] = True
        record["error"] = str(exc)
    return record


def _resolve_code_import(source: Path, spec: str, root: Path) -> str | None:
    if spec.startswith("."):
        base = source.parent / spec
        for suffix in ("", ".py", ".pyi", ".js", ".ts", ".tsx", ".jsx", ".mjs"):
            candidate = Path(str(base) + suffix)
            if candidate.is_file():
                return file_id(candidate, root)
        if base.is_dir():
            for index in ("__init__.py", "index.ts", "index.js", "index.tsx", "index.mjs"):
                candidate = base / index
                if candidate.is_file():
                    return file_id(candidate, root)
        return None
    # Absolute or bare module: do not invent a path. Record as an external node later.
    return None



def _existing_module_file(root: Path, parts: list[str]) -> Path | None:
    if not parts:
        return None
    base = root.joinpath(*parts)
    if base.with_suffix(".py").is_file():
        return base.with_suffix(".py")
    if (base / "__init__.py").is_file():
        return base / "__init__.py"
    return None


def _resolve_python_import(source: Path, module: str, level: int, names: list[str], root: Path) -> list[str]:
    """Return canonical file IDs (or mod: names) for an import statement."""
    targets: list[str] = []
    if level:
        base = source.parent
        for _ in range(level - 1):
            base = base.parent
        try:
            prefix_parts = list(base.resolve().relative_to(root.resolve()).parts)
        except ValueError:
            prefix_parts = []
        module_parts = prefix_parts + ([p for p in module.split(".") if p] if module else [])
    else:
        module_parts = [p for p in module.split(".") if p] if module else []

    # from pkg import helper → prefer pkg/helper.py, then pkg/__init__.py
    if names and module_parts:
        for name in names:
            found = _existing_module_file(root, module_parts + [name])
            if found:
                targets.append(file_id(found, root))
        found_pkg = _existing_module_file(root, module_parts)
        if found_pkg and not targets:
            targets.append(file_id(found_pkg, root))
        elif found_pkg and file_id(found_pkg, root) not in targets:
            # Also record the package itself when members were resolved.
            targets.append(file_id(found_pkg, root))
        if not targets:
            targets.append("mod:" + ".".join(module_parts))
        return targets

    if module_parts:
        found = _existing_module_file(root, module_parts)
        if found:
            return [file_id(found, root)]
        return ["mod:" + ".".join(module_parts)]
    return []


def _parse_python(path: Path, root: Path, nodes: list[dict], edges: list[dict]) -> None:
    rel = rel_posix(path, root)
    fid = file_id(path, root)
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except (OSError, SyntaxError) as exc:
        nodes.append(
            {
                "id": fid,
                "kind": "file",
                "path": rel,
                "language": "python",
                "parse_error": str(exc),
            }
        )
        return
    nodes.append({"id": fid, "kind": "file", "path": rel, "language": "python"})

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = node.name
            # Best-effort qualified name: use the def name; parent walk is heavy, keep simple.
            sid = f"py:{rel}:{name}"
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            nodes.append(
                {
                    "id": sid,
                    "kind": kind,
                    "name": name,
                    "path": rel,
                    "lineno": getattr(node, "lineno", None),
                    "language": "python",
                }
            )
            edges.append({"from": fid, "to": sid, "rel": "defines"})
        elif isinstance(node, ast.Import):
            for alias in node.names:
                ids = _resolve_python_import(path, alias.name, 0, [], root)
                for to_id in ids:
                    if to_id.startswith("mod:"):
                        nodes.append({"id": to_id, "kind": "module", "name": alias.name, "external": True})
                    edges.append({"from": fid, "to": to_id, "rel": "imports"})
        elif isinstance(node, ast.ImportFrom):
            names = [alias.name for alias in node.names if alias.name != "*"]
            ids = _resolve_python_import(path, node.module or "", node.level or 0, names, root)
            if not ids:
                to_id = f"mod:{node.module or '.' * (node.level or 0)}"
                ids = [to_id]
            for to_id in ids:
                if to_id.startswith("mod:"):
                    nodes.append({"id": to_id, "kind": "module", "name": node.module or to_id, "external": True})
                edges.append({"from": fid, "to": to_id, "rel": "imports"})


def _parse_js(path: Path, root: Path, nodes: list[dict], edges: list[dict]) -> None:
    rel = rel_posix(path, root)
    fid = file_id(path, root)
    try:
        source = path.read_text(encoding="utf-8")
    except OSError as exc:
        nodes.append({"id": fid, "kind": "file", "path": rel, "language": "javascript", "parse_error": str(exc)})
        return
    nodes.append({"id": fid, "kind": "file", "path": rel, "language": "javascript"})
    for match in IMPORT_RE.finditer(source):
        spec = next((g for g in match.groups() if g), None)
        if not spec:
            continue
        target = _resolve_code_import(path, spec, root)
        to_id = target or f"mod:{spec}"
        if target is None:
            nodes.append({"id": to_id, "kind": "module", "name": spec, "external": True})
        edges.append({"from": fid, "to": to_id, "rel": "imports"})


def _parse_markdown(path: Path, root: Path, nodes: list[dict], edges: list[dict], ir_map: list[dict]) -> None:
    rel = rel_posix(path, root)
    fid = file_id(path, root)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        nodes.append({"id": fid, "kind": "file", "path": rel, "language": "markdown", "parse_error": str(exc)})
        return
    meta, body, err = split_frontmatter(text)
    node: dict[str, Any] = {"id": fid, "kind": "file", "path": rel, "language": "markdown"}
    okf_id = None
    if meta is not None:
        okf_id = f"okf:{rel}"
        node["okf"] = {
            "type": meta.get("type"),
            "title": meta.get("title"),
            "status": meta.get("status"),
            "tags": meta.get("tags") or [],
        }
        nodes.append(
            {
                "id": okf_id,
                "kind": "okf_document",
                "path": rel,
                "type": meta.get("type"),
                "title": meta.get("title"),
                "status": meta.get("status"),
            }
        )
        edges.append({"from": fid, "to": okf_id, "rel": "describes"})
        ir_map.append(
            {
                "from": fid,
                "to": okf_id,
                "method": "entity_resolution",
                "note": "Same underlying file; do not collapse IDs.",
            }
        )
    if err:
        node["parse_error"] = err
    nodes.append(node)

    content = body if meta is not None else text
    for match in HEADING_RE.finditer(content):
        title = match.group(2).strip()
        hid = f"heading:{rel}:{title}"
        nodes.append({"id": hid, "kind": "heading", "title": title, "path": rel, "level": len(match.group(1))})
        edges.append({"from": okf_id or fid, "to": hid, "rel": "has_section"})

    for match in MD_LINK_RE.finditer(content):
        href = match.group(2).strip()
        if re.match(r"^(https?://|mailto:|#)", href):
            if href.startswith(("http://", "https://", "mailto:")):
                ext = f"ext:{href}"
                nodes.append({"id": ext, "kind": "external", "url": href})
                edges.append({"from": okf_id or fid, "to": ext, "rel": "references", "label": match.group(1)})
            continue
        path_part = href.split("#", 1)[0]
        if not path_part:
            continue
        target_path = (path.parent / path_part).resolve()
        if target_path.is_file():
            tid = file_id(target_path, root)
            edges.append({"from": okf_id or fid, "to": tid, "rel": "links_to", "label": match.group(1)})
        else:
            stub = f"stub:{rel_posix(target_path, root) if _is_relative_to(target_path, root) else path_part}"
            nodes.append({"id": stub, "kind": "stub", "href": href, "unresolved": True})
            edges.append({"from": okf_id or fid, "to": stub, "rel": "links_to", "label": match.group(1)})


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _dedupe_nodes(nodes: list[dict]) -> list[dict]:
    seen: dict[str, dict] = {}
    for node in nodes:
        nid = node["id"]
        if nid not in seen:
            seen[nid] = node
        else:
            merged = {**seen[nid], **{k: v for k, v in node.items() if v not in (None, [], "", {})}}
            seen[nid] = merged
    return list(seen.values())


def _dedupe_edges(edges: list[dict]) -> list[dict]:
    seen = set()
    out = []
    for edge in edges:
        key = (edge.get("from"), edge.get("to"), edge.get("rel"), edge.get("label"))
        if key in seen:
            continue
        seen.add(key)
        out.append(edge)
    return out


def build_snapshot(root: Path, phase: str, lite: bool = False) -> dict[str, Any]:
    root = root.resolve()
    nodes: list[dict] = []
    edges: list[dict] = []
    ir_map: list[dict] = []

    for path in iter_files(root):
        suffix = path.suffix.lower()
        if suffix in PY_SUFFIXES:
            _parse_python(path, root, nodes, edges)
        elif suffix in JS_SUFFIXES:
            _parse_js(path, root, nodes, edges)
        elif suffix in MD_SUFFIXES:
            _parse_markdown(path, root, nodes, edges, ir_map)

    tooling: dict[str, Any] = {
        "graft": {"available": bool(shutil.which("graft")), "ran": False, "skipped": lite},
        "graphify": {"available": bool(shutil.which("graphify")), "ran": False, "skipped": lite},
    }
    if not lite:
        if tooling["graft"]["available"]:
            tooling["graft"] = _run_optional(["graft", "build"], root)
        if tooling["graphify"]["available"]:
            tooling["graphify"] = _run_optional(
                ["graphify", "extract", "--code-only", "--no-cluster"],
                root,
            )

    snapshot = {
        "schema": "claude-kr-kit.graph.v1",
        "phase": phase,
        "created": now_rfc3339(),
        "root": str(root),
        "id_policy": ID_POLICY,
        "tooling": tooling,
        "nodes": _dedupe_nodes(nodes),
        "edges": _dedupe_edges(edges),
        "ir_map": ir_map,
        "fingerprint": "",
    }
    snapshot["fingerprint"] = _fingerprint(snapshot)
    return snapshot


def _fingerprint(snapshot: dict[str, Any]) -> str:
    payload = {
        "nodes": sorted((n.get("id") for n in snapshot["nodes"])),
        "edges": sorted(
            f"{e.get('from')}|{e.get('rel')}|{e.get('to')}|{e.get('label') or ''}" for e in snapshot["edges"]
        ),
    }
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def diff_snapshots(current: dict[str, Any], previous: dict[str, Any]) -> dict[str, Any]:
    cur_nodes = {n["id"] for n in current.get("nodes", [])}
    prev_nodes = {n["id"] for n in previous.get("nodes", [])}
    cur_edges = {f"{e.get('from')}|{e.get('rel')}|{e.get('to')}" for e in current.get("edges", [])}
    prev_edges = {f"{e.get('from')}|{e.get('rel')}|{e.get('to')}" for e in previous.get("edges", [])}
    return {
        "against_created": previous.get("created"),
        "against_phase": previous.get("phase"),
        "against_fingerprint": previous.get("fingerprint"),
        "added_nodes": sorted(cur_nodes - prev_nodes),
        "removed_nodes": sorted(prev_nodes - cur_nodes),
        "added_edges": sorted(cur_edges - prev_edges),
        "removed_edges": sorted(prev_edges - cur_edges),
    }


def load_snapshot(path: Path) -> dict[str, Any]:
    if path.is_dir():
        path = path / "graph.json"
    return json.loads(path.read_text(encoding="utf-8"))


def write_snapshot(root: Path, phase: str, snapshot: dict[str, Any], stamp: str | None = None) -> Path:
    stamp = stamp or datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
    out_dir = root / ".claude" / "graph" / f"{phase}_{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "graph.json"
    out.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Snapshot AST, imports, and OKF Markdown links.")
    parser.add_argument("--root", default=None, help="Repo root (default: auto-detect)")
    parser.add_argument("--phase", choices=("start", "end"), default="start")
    parser.add_argument("--diff-against", default=None, metavar="DIR", help="Previous snapshot dir or graph.json")
    parser.add_argument("--lite", action="store_true", help="Skip graft/graphify (fast SessionStart path)")
    parser.add_argument("--stdout", action="store_true", help="Print JSON instead of writing")
    args = parser.parse_args(argv)

    root = find_repo_root(Path(args.root) if args.root else None)
    snapshot = build_snapshot(root, args.phase, lite=args.lite)
    if args.diff_against:
        previous = load_snapshot(Path(args.diff_against).expanduser())
        snapshot["diff"] = diff_snapshots(snapshot, previous)
    if args.stdout:
        print(json.dumps(snapshot, indent=2, ensure_ascii=False))
        return 0
    path = write_snapshot(root, args.phase, snapshot)
    print(f"Wrote graph snapshot: {path}")
    if "diff" in snapshot:
        d = snapshot["diff"]
        print(
            "Diff: "
            f"+{len(d['added_nodes'])} nodes / -{len(d['removed_nodes'])} nodes, "
            f"+{len(d['added_edges'])} edges / -{len(d['removed_edges'])} edges"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
