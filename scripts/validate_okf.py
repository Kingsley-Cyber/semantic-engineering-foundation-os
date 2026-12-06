#!/usr/bin/env python3
"""Closed-world OKF v0.3 validator. Stdlib only (PyYAML used if installed)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Allow running as a file from any cwd.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _okf import ValidationReport, validate_bundle  # noqa: E402
from _paths import find_repo_root  # noqa: E402


def default_bundle(start: Path | None = None) -> Path:
    root = find_repo_root(start)
    return root / "knowledge"


def format_text(report: ValidationReport) -> str:
    lines = [
        f"OKF bundle: {report.bundle}",
        f"Files checked: {report.files_checked}",
        f"Errors: {len(report.errors)}  Warnings: {len(report.warnings)}  Stubs: {report.stub_count}",
        f"Result: {'PASS' if report.ok else 'FAIL'}",
    ]
    for issue in report.errors:
        lines.append(f"  ERROR  {issue.path}: [{issue.code}] {issue.message}")
    for issue in report.warnings:
        lines.append(f"  WARN   {issue.path}: [{issue.code}] {issue.message}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an OKF v0.3 knowledge bundle (closed-world).")
    parser.add_argument(
        "bundle",
        nargs="?",
        default=None,
        help="Path to the OKF bundle (default: <repo>/knowledge)",
    )
    parser.add_argument("--json", action="store_true", help="Print a JSON report")
    parser.add_argument("--root", default=None, help="Repo root used to locate the default bundle")
    args = parser.parse_args(argv)

    bundle = Path(args.bundle).expanduser() if args.bundle else default_bundle(Path(args.root) if args.root else None)
    report = validate_bundle(bundle)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(format_text(report))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
