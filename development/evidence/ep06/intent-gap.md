# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-06-complete-cycle.md
**Revision:** f69bf1e55166f836779db435ba47e70c9789bf4f; clean baseline
**Audited at:** 2026-12-05T23:04:54Z

## Intent Contract

Prove A9 and A10 on an authored Python scratch project through public commands.
Connect requirement, contract, architecture, functioning code, source-backed index, observed verification and fresh recovery.
Capture a mid-slice requirement with OpenSpec plus SEF impact. Preserve unrelated work and prior plan bytes.
Classification remains proposed. Only authorized revisions change the active plan; no tool invents owner acceptance.
Retain failures and recovery output. Deliver a branch PR and prepare P7 only after executable acceptance passes.

## Actual Runtime

`sef` calls `kernel.sef.main`. `init` calls the pinned Copier renderer.
`kernel.graph.register` exposes index and impact; `Index.impact` traverses the existing vocabulary.
`index` joins declared document references with CRG 2.4.0 imports in `.sef/local/graph.sqlite`.
`resume` loads mapped state; `checkpoint` persists snapshots. OpenSpec baseline directories already exist.
Search: `rg -n 'change|openspec|add_parser' kernel/sef.py kernel/graph.py` finds no change dispatcher.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Public proposal plus impact | OpenSpec creation with source, plan and fresh impact receipts | entrypoint: sef change propose; wiring: kernel.sef.main to kernel.change.propose; outcome: OpenSpec source, prior plan and impact files; verification:PASS EV-ep06-proposal | WORKING | A10 adapter available | Existing graph and OpenSpec | Add one adapter and public dispatch | Public CLI with real pinned OpenSpec |
| REQ-002 | A9 complete cycle | Application outputs, graph links, native verification and fresh recovery | EP-06 not executed | MISSING | Cycle unproven | REQ-001 | Execute authored scratch scenario and preserve receipts | Public scenario verifier and actual fresh answer |
| REQ-003 | A10 reconciliation | Mid-slice source, classification, affected work, unchanged unrelated hashes, revised plan | EP-06 not executed | MISSING | Preservation unproven | REQ-001 | Reconcile a compatible extension at its checkpoint | Source hashes and public command receipts |

## Directory Contract

`kernel/sef.py` owns dispatch; `kernel/change.py` will adapt OpenSpec and existing graph impact.
OpenSpec owns `openspec/changes`; mapped repository files retain plan and requirement authority.
`kernel/graph.py` retains the sole derived index. No task database or classifier service is admitted.
`tools/test_change_cli.py` owns adapter checks; `development/evidence/ep06` owns the authored cycle and receipts.
Scratch projects and dependency caches stay under `/tmp/sef-ep06`.

## Remediation Order

1. Add proposal capture with fresh impact, required interpretation fields and duplicate rejection. Verify through the public CLI.
2. Execute the baseline-to-recovery scenario. Preserve source snapshots and compare unrelated bytes.
3. Record evidence, run unchanged gates, push the isolated branch and inspect implementation CI.

Rollback: revert the adapter commit or discard its isolated scratch project. Live projects and host configuration remain untouched.

## Verification Record

`python3 tools/sef_graph.py check`: exit 0; no errors, warnings or stale generated files.
Frontmatter prototype suite: exit 0, 48 tests. Kernel suite: exit 0, 22 tests. Graph suite: exit 0, five tests.
Both OKF bundles and history secret scan pass. Baseline logs are adjacent to this report.
Pinned OpenSpec `new change --help` exposes name, schema and JSON options.
GPU extraction failed twice with HTTP 500; the alternate model also failed. No generated extraction exists.

## Residual Unknowns

Fresh runtime availability requires an actual recovery attempt after scenario execution.
Owner review remains separate from execution. Neither authored scenarios nor builder review prove live adoption.
