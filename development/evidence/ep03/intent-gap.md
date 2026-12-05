# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-03-baseline-v1.md
**Revision:** 81b84b5 plus new-state ordering repair
**Audited at:** 2026-12-05T09:28:17Z

## Intent Contract

Create baseline 1.0.0 through Copier and the public `sef init` command.
Preserve existing roles, owner files, overrides and recovery behavior.
Generate selected modules, shared skills and OpenSpec change guidance.
Exercise initialization and fresh recovery through both real hosts.
Deliver verified commits and one PR. Queue genuine owner actions under D-026.
Original tests remain immutable. The language repository remains read-only.

## Actual Runtime

`sef` calls `kernel.sef.main`, which dispatches initialization to `kernel.sef.init`.
The inherited handler wrote a minimal manifest and state file, preserving existing state and competing continuity systems.
`resume` reads the mapped next action. `check` validates structural sections and role paths.
The draft `init` now calls `baseline.render.generate`, which stages files through Copier 9.19.1.
Five new public tests pass. The freshness repair passes all nine hook and baseline tests; capture compatibility remains blocked.
Copier and OpenSpec remain isolated dependencies; no global installation occurred.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-301 | Copier baseline and selected modules | Public initialization creates required files | entrypoint: `sef init`; wiring: `kernel.sef.init` calls `baseline.render.generate`; outcome: real scratch foundation and selected modules; verification:PASS `tools.test_baseline` | WORKING | Generation works within tested scope | D-019 | None for generated-file behavior | Public CLI contract tests |
| REQ-302 | Preserve mappings and owner files | Repeat init preserves bytes; original recovery tests pass | EV-ep03-state-order passes all nine hook and baseline tests; the original capture test still conflicts with the traceability mapping | BLOCKED | Compatibility contract is unmet | REQ-301 | Resolve OS-4 without changing any assertion | Original and new CLI tests |
| REQ-303 | Governance, universal skills and OpenSpec | Generated procedures use shared authority | Required template content and universal wrappers exist; OpenSpec init exercised, complete change flow untested | PARTIAL | Procedure behavior is not fully proven | REQ-301 | Exercise OpenSpec and real hosts after conflict resolution | Generated file inspection and OpenSpec CLI |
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

1. Await the OS-4 decision for the original capture setup. No tests changed.
2. New state now follows generated content; EV-ep03-state-order proves the repair and preservation.
3. Complete OpenSpec and real-host exercises, preserving genuine access boundaries.
4. Verify compatibility, deliver passing evidence, and activate EP-04 only after in-repo acceptance.

## Verification Record

Baseline graph check: exit 0; zero errors, warnings or stale generated files; thirteen historical evidence records are stale.
Original Python 3.9 suite: exit 0; 48 tests including evidence replay.
Python 3.11 kernel suite: exit 0; 16 tests.
Both OKF checks: exit 0. Gitleaks: exit 0; no leaks.
Copier 9.19.1 `run_copy` rendered a real local template: exit 0.
OpenSpec 2.3.0 `init --tools none --scope project --profile core --no-animation` created its schema configuration: exit 0.
Node v26.13.1 satisfies OpenSpec's published requirement, Node 22.20.0 or newer.
Draft `tools.test_baseline`: exit 0; five public contract tests pass through real Copier.
Draft original kernel suite: exit 1; duplicate TOML traceability key and stale initialization cause two failures.
EV-ep03-state-order: exit 0; nine original hook and baseline tests pass after the new-state ordering repair.
No original test or assertion changed. CI now installs pinned Copier and adds the existing baseline tests.
The inherited CI kernel job failed because Copier and uv were absent; original CI commands remain intact.

## Residual Unknowns

P3 host behavior remains untested. Run the exact initialization prompt with isolated configuration.
OpenSpec change creation, instructions and validation against the generated baseline remain untested.
OS-4 blocks full compatibility acceptance. The reactivated plan permits independent work.
Claude authentication may remain unavailable; record the actual P3 result before classifying that boundary.
Windows execution remains untested. This run does not claim Windows acceptance.
