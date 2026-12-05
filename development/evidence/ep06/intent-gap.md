# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-06-complete-cycle.md
**Revision:** f342858 plus permitted-recovery archive, failed builder review and handoff changes
**Audited at:** 2026-12-05T23:34:17.774681+00:00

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
The initial search found no dispatcher. `kernel.sef.main` now calls `kernel.change.propose`.
OpenSpec creates schema metadata; the adapter preserves source, plan and graph impact in that change directory.
Internal directory aliases retain link-byte identities. Canonical sources remain the sole content authority.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Public proposal plus impact | OpenSpec creation with source, plan and fresh impact receipts | entrypoint: sef change propose; wiring: kernel.sef.main to kernel.change.propose; outcome: OpenSpec source, prior plan and impact files; verification:PASS EV-ep06-graph-proposal-final | WORKING | A10 adapter available | Existing graph and OpenSpec | None; adapter is proven | Public CLI with real pinned OpenSpec |
| REQ-002 | A9 complete cycle | Application outputs, graph links, native verification and fresh recovery | cycle-audit.json confirms 52 files and one alias match working and checkpoint bytes. Public outputs pass. recovery-permitted/ contains an actual answer; recovery-review.md records missing checkpoint/revision detail and false snapshot provenance. A local resumption fails before startup. | BLOCKED | Fresh recovery unproven | Permitted model runtime | Use OS-12 for remaining bounded evaluation from a permitted runtime; retain every result against frozen criteria | recovery-criteria.md and preserved host events |
| REQ-003 | A10 reconciliation | Mid-slice source, classification, affected work, unchanged unrelated hashes, revised plan | entrypoint: sef change propose; wiring: kernel.change.propose and existing graph impact; outcome: OpenSpec change, plan revisions 1 and 2, unchanged health and original tests; verification:PASS audit_cycle.py and cycle-integrated/commands.json | WORKING | Authored scenario proves mechanical preservation | REQ-001 | None; owner review remains separate | python3 development/evidence/ep06/audit_cycle.py |

## Directory Contract

`kernel/sef.py` owns dispatch; `kernel/change.py` adapts OpenSpec and existing graph impact.
OpenSpec owns `openspec/changes`; mapped repository files retain plan and requirement authority.
`kernel/graph.py` retains the sole derived index. No task database or classifier service is admitted.
`tools/test_change_cli.py` owns adapter checks; `development/evidence/ep06` owns the authored cycle and receipts.
Scratch projects and dependency caches stay under `/tmp/sef-ep06`.

## Remediation Order

1. Completed: public proposal capture and authored mechanical cycle with source and checkpoint receipts.
2. Completed: archive the permitted answer and review every criterion. The answer fails; retain P7 as draft.
3. Use OS-12 for remaining bounded evaluation from a permitted runtime. Preserve all results before judging A9.

Rollback: revert the adapter commit or discard its isolated scratch project. Live projects and host configuration remain untouched.

## Verification Record

`python3 tools/sef_graph.py check`: exit 0; no errors, warnings or stale generated files.
Frontmatter prototype suite: exit 0, 48 tests. Kernel suite: exit 0, 22 tests. Graph suite: exit 0, five tests.
Both OKF bundles and history secret scan pass. Baseline logs are adjacent to this report.
Pinned OpenSpec `new change --help` exposes name, schema and JSON options.
GPU extraction failed twice with HTTP 500; the alternate model also failed. No generated extraction exists.

## Residual Unknowns

The permitted answer has real usage and preserved events. It omits the reconciliation checkpoint and misstates snapshot provenance.
It also omits the prior revision number and manifest role relationships. recovery-review.md records the complete builder judgment.
The unchanged driver still exits 1 before app-server initialization here: Operation not permitted. Local GPU startup returns HTTP 500.
OS-12 supplies a permitted-runtime procedure. No acceptance can be claimed from the current answer.
Owner review remains separate from execution. Neither authored scenarios nor builder review prove live adoption.

Current checks: all 48 original prototype tests, 22 kernel checks and five graph checks pass.
The new proposal and directory-alias checks pass with real providers. No original assertion changed.
The authored native suite passes before and after reconciliation; OpenSpec validate passes.
Public default and extended totals are 375 and 400; invalid fee exits 2.
Audit: 52 source files and one directory link match both working bytes and the checkpoint commit.

Delivery: draft PR #7. d1ca3d5 passes implementation CI on push 47581945673 and PR 47581965596.
EV-ep06-implementation-ci matches 435 implementation/proof subjects to that tested commit.
The separate owner-acceptance job fails on inherited accepted decisions; its raw log remains beside this report.
P7 stays draft. OS-10 execution is complete; OS-12 records the current runtime prerequisite. OS-11 retains owner review.
Archive audit: both outputs match recorded hashes; prompts and criteria remain unchanged. This proves provenance, not semantic recovery.
