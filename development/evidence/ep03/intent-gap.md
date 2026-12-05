# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-03-baseline-v1.md
**Revision:** 811d4a5be860561b91ba079e801ba1f5db26cd56; clean baseline
**Audited at:** 2026-12-05T09:15:00Z

## Intent Contract

Create baseline 1.0.0 through Copier and the public `sef init` command.
Preserve existing roles, owner files, overrides and recovery behavior.
Generate selected modules, shared skills and OpenSpec change guidance.
Exercise initialization and fresh recovery through both real hosts.
Deliver verified commits and one PR. Queue genuine owner actions under D-026.
Original tests remain immutable. The language repository remains read-only.

## Actual Runtime

`sef` calls `kernel.sef.main`, which dispatches initialization to `kernel.sef.init`.
That handler writes a minimal manifest and state file. It preserves existing state and competing continuity systems.
`resume` reads the mapped next action. `check` validates structural sections and role paths.
No `baseline/` directory or Copier call existed at the inspected revision.
Copier and OpenSpec were absent from PATH. Isolated package execution works.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-301 | Copier baseline and selected modules | Public initialization creates required files | `kernel/sef.py:init` only creates manifest and state; `git ls-files baseline` is empty | MISSING | New projects lack the foundation | D-019 | Add local Copier template and init adapter | Public CLI contract tests |
| REQ-302 | Preserve mappings and owner files | Repeat init preserves bytes; conflicts fail | `python -m unittest tools.test_kernel` passes existing mapping checks | PARTIAL | New baseline must retain that behavior | REQ-301 | Extend generation without overwriting owner files | Existing and new CLI tests |
| REQ-303 | Governance, universal skills and OpenSpec | Generated procedures use shared authority | PLAN sections 5.2 and 5.3 specify content; no baseline exists | MISSING | Agents lack portable procedures | REQ-301 | Reuse source contracts and author required wrappers | Generated file inspection and OpenSpec CLI |
| REQ-304 | Both-host initialization and fresh explanation | Real host output and generated files agree | EP-02 records Codex recovery and Claude authentication failure, not P3 initialization | UNKNOWN | Structural checks cannot prove understanding | REQ-303 | Run isolated host scenarios | Host transcripts and manual comparison |
| REQ-305 | Verified delivery and next plan | Fresh evidence, branch PR, observed CI, EP-04 | EP-03 branch created; delivery not attempted | MISSING | Work is not delivered | REQ-301 through REQ-304 | Record evidence, commit, push, observe CI, hand off | GitHub CI and active-plan inspection |

## Directory Contract

`baseline/` owns Copier source and pins. `kernel/sef.py` retains public initialization and recovery ownership.
`skills/` owns universal procedures; generated projects receive versioned copies under `.agents/skills/`.
`.claude/skills` points to that same project directory.
`foundation.toml` owns project roles, modules and overrides. Generated metadata records the authored baseline version.
OpenSpec owns change records. The existing graph recorder owns evidence.
`install.py`, live homes, existing tests and the protected launcher remain unchanged.

## Remediation Order

1. Admit the Copier initialization slice after baseline checks. Rollback uses the branch diff; scratch projects are disposable.
2. Add required module content and skills. Verify generated projects and original recovery paths.
3. Exercise real hosts. Preserve access failures and queue owner actions without claiming successful acceptance.
4. Record final proof, deliver the branch, and activate EP-04 after required checks.

## Verification Record

Baseline graph check: exit 0; zero errors, warnings or stale generated files; thirteen historical evidence records are stale.
Original Python 3.9 suite: exit 0; 48 tests including evidence replay.
Python 3.11 kernel suite: exit 0; 16 tests.
Both OKF checks: exit 0. Gitleaks: exit 0; no leaks.
Copier 9.19.1 `run_copy` rendered a real local template: exit 0.
OpenSpec 2.3.0 `init --tools none --scope project --profile core --no-animation` created its schema configuration: exit 0.
Node v26.13.1 satisfies OpenSpec's published requirement, Node 22.20.0 or newer.

## Residual Unknowns

P3 host behavior remains untested. Run the exact initialization prompt with isolated configuration.
Claude authentication may remain unavailable; record the actual P3 result before classifying that boundary.
Windows execution remains untested. This run does not claim Windows acceptance.
