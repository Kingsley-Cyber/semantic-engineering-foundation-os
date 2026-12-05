#!/usr/bin/env python3
"""verify_wiki.py — run every page's VERIFY block against live code, and flag drift.

A bug wiki is only trustworthy if its claims are checkable. This runner walks a generated
wiki, extracts each ```verify fenced block, and runs every assertion (a shell command) from
the repo root. Any non-zero exit = the page no longer matches the code (drift). It also warns
on `bare-invariant` pages: an INVARIANT line with no assertion is an unfalsifiable claim.

Usage:
  verify_wiki.py <wiki_dir> [--repo REPO_ROOT] [--json] [--timeout SECS]

Exit code: 0 if all assertions pass, 1 if any fail (use as a pre-refactor / CI gate).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

_FENCE = re.compile(r"^\s*(`{3,}|~{3,})\s*([A-Za-z0-9_-]*)\s*$")
_INVARIANT = re.compile(r"^\s*INVARIANT\s*:", re.IGNORECASE)


def _extract(md_text: str):
    """Return (verify_commands, invariant_count) for one markdown page.

    verify_commands: list of shell command strings from ```verify fenced blocks.
    A command line is any non-blank line that does not start with '#'. Trailing
    inline '# comments' are left intact for the shell to handle.
    """
    commands: list[str] = []
    invariants = 0
    in_verify = False
    fence_marker = ""
    for line in md_text.splitlines():
        if _INVARIANT.match(line):
            invariants += 1
        m = _FENCE.match(line)
        if m:
            marker, info = m.group(1), m.group(2).lower()
            if not in_verify and info == "verify":
                in_verify, fence_marker = True, marker
                continue
            # A closing fence uses the same fence char family; end the block.
            if in_verify and line.strip().startswith(fence_marker[0] * 3):
                in_verify = False
                continue
        if in_verify:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                commands.append(stripped)
    return commands, invariants


def main() -> int:
    ap = argparse.ArgumentParser(description="Run bug-wiki VERIFY blocks against code.")
    ap.add_argument("wiki_dir", help="Path to the generated wiki (e.g. <repo>/.bugwiki)")
    ap.add_argument("--repo", default=".", help="Repo root the assertions run against (default: cwd)")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    ap.add_argument("--timeout", type=float, default=30.0, help="Per-assertion timeout seconds")
    args = ap.parse_args()

    wiki = Path(args.wiki_dir).expanduser()
    repo = Path(args.repo).expanduser().resolve()
    if not wiki.exists():
        print(f"error: wiki dir not found: {wiki}", file=sys.stderr)
        return 2

    pages = sorted(wiki.rglob("*.md"))
    results = []
    total = passed = failed = 0
    bare = []

    for page in pages:
        rel = page.relative_to(wiki).as_posix()
        try:
            commands, inv_count = _extract(page.read_text(encoding="utf-8", errors="replace"))
        except OSError as exc:
            results.append({"page": rel, "error": str(exc)})
            continue
        if inv_count > 0 and not commands:
            bare.append(rel)
        for cmd in commands:
            total += 1
            try:
                proc = subprocess.run(
                    cmd, shell=True, cwd=str(repo),
                    capture_output=True, text=True, timeout=args.timeout,
                )
                ok = proc.returncode == 0
            except subprocess.TimeoutExpired:
                ok, proc = False, None
            if ok:
                passed += 1
            else:
                failed += 1
            results.append({
                "page": rel,
                "cmd": cmd,
                "ok": ok,
                "code": (proc.returncode if proc is not None else "timeout"),
            })

    summary = {
        "pages": len(pages),
        "assertions": total,
        "passed": passed,
        "failed": failed,
        "bare_invariant_pages": bare,
    }

    if args.json:
        print(json.dumps({"summary": summary, "results": results}, indent=2))
    else:
        for r in results:
            if "error" in r:
                print(f"  ⚠ {r['page']}: read error: {r['error']}")
            elif not r["ok"]:
                print(f"  ✗ FAIL [{r['page']}]  (exit {r['code']})  {r['cmd']}")
        for b in bare:
            print(f"  ⚠ bare-invariant (no VERIFY assertion): {b}")
        print(f"\n{passed}/{total} assertions passed across {len(pages)} pages"
              f"{'  — ' + str(failed) + ' FAILED' if failed else '  — all green'}")
        if bare:
            print(f"{len(bare)} page(s) have unfalsifiable INVARIANT lines")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
