#!/usr/bin/env python3
"""Validate the structural and status integrity of a gap-analysis report."""

from __future__ import annotations

import argparse
import re
from pathlib import Path


SECTIONS = (
    "Intent Contract",
    "Actual Runtime",
    "Gap Matrix",
    "Directory Contract",
    "Remediation Order",
    "Verification Record",
    "Residual Unknowns",
)
STATUSES = {
    "WORKING",
    "PARTIAL",
    "TEST_ONLY",
    "PLACEHOLDER",
    "MISSING",
    "BLOCKED",
    "UNKNOWN",
    "SUPERSEDED",
}
VERDICTS = {"PASS", "CONCERNS", "FAIL", "BLOCKED"}
HEADER = (
    "| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | "
    "Dependency | Smallest remediation | Verifier |"
)
FORBIDDEN_SCORE = re.compile(r"\b(?:readiness|maturity|completeness)\s+(?:score\s*)?(?:of\s*)?\d+(?:\.\d+)?\s*(?:/\s*\d+|%)?", re.I)
METADATA = ("Repository", "Plan", "Revision", "Audited at")


def split_markdown_row(line: str) -> list[str]:
    """Split a Markdown table row while honoring escapes and inline code spans."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]

    cells: list[str] = []
    current: list[str] = []
    escaped = False
    in_code = False
    tick_count = 0
    index = 0
    while index < len(stripped):
        char = stripped[index]
        if escaped:
            current.append(char)
            escaped = False
            index += 1
            continue
        if char == "\\":
            current.append(char)
            escaped = True
            index += 1
            continue
        if char == "`":
            run_end = index
            while run_end < len(stripped) and stripped[run_end] == "`":
                run_end += 1
            run_count = run_end - index
            current.extend("`" * run_count)
            if not in_code:
                in_code = True
                tick_count = run_count
            elif run_count == tick_count:
                in_code = False
                tick_count = 0
            index = run_end
            continue
        if char == "|" and not in_code:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        index += 1
    cells.append("".join(current).strip())
    return cells


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if not text.startswith("# Codebase Intent Gap Analysis"):
        errors.append("report must start with '# Codebase Intent Gap Analysis'")
    section_positions: list[int] = []
    for section in SECTIONS:
        heading = f"## {section}"
        position = text.find(heading)
        if position < 0:
            errors.append(f"missing section: {section}")
        section_positions.append(position)
    present_positions = [position for position in section_positions if position >= 0]
    if present_positions != sorted(present_positions):
        errors.append("required sections are not in contract order")

    verdict_match = re.search(r"^\*\*Verdict:\*\*\s+([A-Z]+)\s*$", text, re.M)
    verdict = verdict_match.group(1) if verdict_match else None
    if verdict not in VERDICTS:
        errors.append("missing or invalid categorical Verdict metadata")
    for label in METADATA:
        if not re.search(rf"^\*\*{re.escape(label)}:\*\*\s+\S.+$", text, re.M):
            errors.append(f"missing or empty metadata: {label}")
    if HEADER not in text:
        errors.append("gap matrix header does not match the required contract")
    if FORBIDDEN_SCORE.search(text):
        errors.append("numeric readiness/maturity/completeness scoring is forbidden")

    matrix_rows = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not re.match(r"^\|\s*REQ-[A-Za-z0-9_-]+\s*\|", line):
            continue
        cells = split_markdown_row(line)
        if len(cells) != 9:
            errors.append(f"line {line_number}: expected 9 matrix cells, got {len(cells)}")
            continue
        matrix_rows.append(cells)
        status = cells[4]
        if status not in STATUSES:
            errors.append(f"line {line_number}: invalid status {status!r}")
        for index, label in ((1, "requirement"), (2, "expected evidence"), (3, "observed evidence"), (7, "remediation"), (8, "verifier")):
            if not cells[index] or cells[index].upper() in {"TBD", "N/A", "NONE"}:
                errors.append(f"line {line_number}: {label} must be concrete")
        if status == "WORKING":
            observed_lower = cells[3].lower()
            missing_tags = [
                tag for tag in ("entrypoint:", "wiring:", "outcome:", "verification:pass")
                if tag not in observed_lower
            ]
            if missing_tags:
                errors.append(
                    f"line {line_number}: WORKING evidence is missing structured proof tags: "
                    + ", ".join(missing_tags)
                )
    if not matrix_rows:
        errors.append("gap matrix has no REQ-* rows")
    elif verdict == "PASS" and any(
        row[4] not in {"WORKING", "SUPERSEDED"} for row in matrix_rows
    ):
        errors.append(
            "PASS verdict requires every matrix requirement to be WORKING or SUPERSEDED"
        )
    elif verdict == "FAIL" and not any(row[4] in {"MISSING", "PLACEHOLDER", "PARTIAL"} for row in matrix_rows):
        errors.append("FAIL verdict requires at least one MISSING, PLACEHOLDER, or PARTIAL requirement")
    elif verdict == "BLOCKED" and not any(row[4] in {"BLOCKED", "UNKNOWN"} for row in matrix_rows):
        errors.append("BLOCKED verdict requires at least one BLOCKED or UNKNOWN requirement")
    elif verdict == "CONCERNS":
        blocking = {"MISSING", "PLACEHOLDER", "BLOCKED", "UNKNOWN"}
        if any(row[4] in blocking for row in matrix_rows):
            errors.append("CONCERNS verdict cannot contain a blocking or unknown requirement")
        elif not any(row[4] in {"PARTIAL", "TEST_ONLY"} for row in matrix_rows):
            errors.append("CONCERNS verdict requires at least one material PARTIAL or TEST_ONLY gap")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    if not args.report.is_file():
        parser.error(f"report does not exist: {args.report}")
    errors = validate(args.report)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
