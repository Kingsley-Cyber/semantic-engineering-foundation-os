#!/usr/bin/env python3
"""Self-tests for the deterministic skill scripts."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from inventory import build_inventory
from validate_report import validate


GOOD_REPORT = """# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /tmp/repo
**Plan:** supplied text
**Revision:** abc123 dirty
**Audited at:** 2026-07-22T00:00:00Z

## Intent Contract
One real runtime path.

## Actual Runtime
The API is disconnected.

## Gap Matrix
| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Run work | API to artifact | `rg` found no consumer | MISSING | No output | Runtime | Connect one handler | `pytest tests/e2e` |

## Directory Contract
One owner is required.

## Remediation Order
Connect the runtime.

## Verification Record
`rg` exited 1.

## Residual Unknowns
None outside scope.
"""


class ScriptTests(unittest.TestCase):
    def test_good_report_validates(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(GOOD_REPORT, encoding="utf-8")
            self.assertEqual(validate(path), [])

    def test_numeric_readiness_score_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(GOOD_REPORT + "\nReadiness score 80%\n", encoding="utf-8")
            self.assertTrue(any("scoring is forbidden" in item for item in validate(path)))

    def test_inventory_does_not_read_env_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            (repo / ".env").write_text("SECRET=TODO\n", encoding="utf-8")
            (repo / "app.py").write_text('if __name__ == "__main__":\n    pass\n', encoding="utf-8")
            result = build_inventory(repo, None)
            self.assertEqual(result["implementation_markers"].get("TODO", 0), 0)
            self.assertEqual(result["entrypoint_candidates"][0]["path"], "app.py")

    def test_inventory_separates_document_markers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            (repo / "docs").mkdir()
            (repo / "docs" / "plan.md").write_text("PLACEHOLDER TODO\n", encoding="utf-8")
            (repo / "service.py").write_text("raise NotImplementedError\n", encoding="utf-8")
            result = build_inventory(repo, None)
            self.assertEqual(result["implementation_markers"], {"NotImplementedError": 1})
            self.assertEqual(result["marker_counts_by_scope"]["docs"], {"TODO": 1, "PLACEHOLDER": 1})

    def test_table_parser_honors_pipe_inside_inline_code(self) -> None:
        report = GOOD_REPORT.replace(
            "`rg` found no consumer",
            "`entrypoint | consumer` not found",
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(report, encoding="utf-8")
            self.assertEqual(validate(path), [])

    def test_missing_metadata_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(GOOD_REPORT.replace("**Repository:** /tmp/repo\n", ""), encoding="utf-8")
            self.assertTrue(any("metadata: Repository" in item for item in validate(path)))

    def test_working_row_requires_structured_proof(self) -> None:
        report = GOOD_REPORT.replace("| MISSING |", "| WORKING |").replace("**Verdict:** FAIL", "**Verdict:** PASS")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(report, encoding="utf-8")
            self.assertTrue(any("structured proof tags" in item for item in validate(path)))

    def test_concerns_rejects_missing_requirement(self) -> None:
        report = GOOD_REPORT.replace("**Verdict:** FAIL", "**Verdict:** CONCERNS")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.md"
            path.write_text(report, encoding="utf-8")
            self.assertTrue(any("CONCERNS verdict" in item for item in validate(path)))

    def test_inventory_scopes_relative_to_repository(self) -> None:
        with tempfile.TemporaryDirectory(prefix="tests-parent-") as directory:
            repo = Path(directory) / "repo"
            repo.mkdir()
            (repo / "service.py").write_text("TODO = 1\n", encoding="utf-8")
            result = build_inventory(repo, None)
            self.assertEqual(result["test_files"], [])
            self.assertEqual(result["implementation_markers"], {"TODO": 1})


if __name__ == "__main__":
    unittest.main()
