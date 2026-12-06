# Codebase Intent Gap Analysis

**Verdict:** CONCERNS
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-06-complete-cycle.md
**Revision:** 3ab757d plus owner-supplied D-042 and acceptance handoff
**Audited at:** 2026-12-06T00:41:20.530984+00:00

## Intent Contract

Prove the authored A9 requirement-to-recovery cycle and A10 mid-slice reconciliation through public commands.
Preserve unrelated work, prior plans, original tests, frozen criteria and every unsuccessful evaluation.
Owner decision D-042 accepts P6 with partial A9 and authorizes the P7 handoff without another recovery evaluation.
The handoff records that acceptance, queues the revision-number limitation, and makes EP-07 the sole active plan.
Full A9 proof remains absent. Acceptance does not change the frozen criteria or their results.

## Actual Runtime

`sef` dispatches through `kernel.sef.main`; init renders the Copier baseline and shared recovery skill.
`kernel.change.propose` delegates change structure to OpenSpec and impact to the existing graph adapter.
The mapped records retain authority. `.sef/local/graph.sqlite` remains the sole derived code/document index.
`resume` exposes mapped roles, plan records and real snapshot refs independently of HEAD.
The frozen recovery task forbids external-repository commands. Round 3 uses the documented Git fallback and reads local records.
Its report recovers governing mappings and snapshot provenance, but omits the prior revision number.
The prior plan is revision 1; both inspected plan records expose that fact.
This run changes evidence and planning state only. No runtime code or shared recovery instructions change.
`development.codex_build.active_plan` reads ExecPlan frontmatter and selects exactly one active plan for the next run.
The launcher and all original tests remain unchanged; the current run remains on `codex/EP-06`.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Public proposal plus impact | OpenSpec change preserves source, plan and impact | entrypoint: sef change propose; wiring: kernel.sef.main to kernel.change.propose; outcome: source, prior plan and impact files; verification:PASS cycle-round3/commands.json and round3-input-audit.json | WORKING | A10 adapter works | OpenSpec and graph | None; public adapter is proven | python3 development/evidence/ep06/audit_round3.py |
| REQ-002 | A9 complete cycle with correct fresh recovery | Real application receipts, source-linked chain and complete fresh report | recovery-round3-review.md finds criterion 2 partial: prior revision 1 is omitted. Five of six criteria pass. D-042 accepts P6 with that limitation. | PARTIAL | Complete A9 remains unproven; P7 may start | OS-16 retains the limitation | None authorized in this handoff; no fourth round | Frozen criteria and all three archived answers |
| REQ-003 | A10 reconciliation and preservation | Classified change, affected paths, prior/current plans and preserved unrelated bytes | entrypoint: sef change propose; wiring: OpenSpec adapter plus graph impact; outcome: revisions 1/2, unchanged health.py and original tests; verification:PASS unchanged cycle evaluator via audit_round3.py | WORKING | Authored preservation proven | REQ-001 | None; owner judgment stays separate | python3 development/evidence/ep06/audit_round3.py |
| REQ-004 | Discoverable recovery anchors | Resume exposes snapshot and mapped plans | entrypoint: sef resume/preflight; wiring: kernel.sef.main to resume; outcome: refs independent of HEAD and mapped current/prior records; verification:PASS 24 unchanged kernel/recovery checks and cycle-round3/commands.json | WORKING | Mechanism available | Git refs and role map | None; semantic reporting remains REQ-002 | tools.test_recovery_surface |

## Directory Contract

`kernel/sef.py` owns continuity dispatch; `kernel/change.py` owns the OpenSpec boundary.
Mapped files own requirements and plans. The graph stores derived relationships, not a second task authority.
`skills/session-recovery/SKILL.md` owns shared recovery procedure; baseline rendering copies it without scenario-specific substitutions.
`development/evidence/ep06` owns receipts, source identities and builder reviews. Scratch projects remain under `/tmp/sef-ep06`.
Original tests, drivers, criteria and historical evidence remain immutable. No new parser or grading heuristic is admitted.

## Remediation Order

1. Record supplied D-042 without changing its bytes or regrading archived evidence.
2. Close EP-06 and OS-15; retain OS-16; refine and activate EP-07 for its next bounded run.
3. Verify launcher selection, preserved sources and unchanged gates; deliver the handoff through draft PR #7.
4. Execute P7 only in its own run. It cannot claim to fix A9 or authorize another recovery trial.

Rollback: revert this handoff if needed; preserve every archived evaluation. No live project or host change is required.

## Verification Record

Current handoff gates exit 0: 48 prototype, 24 kernel/recovery and seven graph/proposal checks.
Commands match EP-07 frontmatter, except its knowledge gate, which starts when that bundle exists.
Both existing OKF bundles, the report validator, graph compile/check and history secret scan pass.
No runtime or test bytes changed, so these suites need no second local execution for the prose handoff.
The baseline owner gate flags D-022, D-024 through D-028, and owner-supplied D-042.
Preserving those flags keeps owner approval separate from implementation checks.

EV-ep06-owner-handoff exits 0: EP-06 is done, EP-07 is sole active, OS-16 persists, and D-042 remains unchanged.
It also verifies 402 unchanged tracked paths, hooks and security-relevant Git configuration.
Commit e7afdba passes every implementation job on push 47589137529 and PR 47589143210.
The owner-acceptance log matches all seven supplied decision flags, including D-042. OS-1 retains merging.
EV-ep06-owner-handoff-ci binds those results to the unchanged decision, owner-step and EP-07 files.
These observations prove the accepted handoff. They do not supply the missing A9 revision report.

Historical round-3 verification follows; its receipts remain unchanged.

Baseline graph check exits 0: no errors, warnings or stale generated files; 63 historical evidence records remain stale.
Unchanged local suites pass: 48 prototype, 24 kernel/recovery and seven graph/proposal checks. Both OKF bundles pass.
`round3-review-gates.json` preserves exact commands, exits, timestamps and output.
`audit_recovery_round3.py` checks copied bytes, unchanged original evidence/tests/launcher, prompt substitution and answer assembly.
`audit_round3.py` checks prior archives, source identities and all working/snapshot bytes using the unchanged cycle evaluator.
Those audits establish artifact integrity, not semantic success. `recovery-round3-review.md` records the actual semantic review.
The provider exits zero, with an answer and usage. Criterion 2 remains partial despite successful execution.
Local GPU extraction returned HTTP 500; direct inspection supplied this review. No local-model success is claimed.

## Residual Unknowns

A9 remains partial after three failed semantic rounds. No fourth round is authorized by the repository or active ExecPlan.
The omitted prior revision number was already identified in round 1. This review adds no criterion.
The generic skill correction directs reporting toward criterion 2. The final review discloses that influence.
No product code, plan snapshot, frozen driver, prompt template, criterion or original test changes in this run.
OS-14 execution and review are complete. D-042 supplies owner acceptance for OS-11 and OS-15 while retaining partial A9.
OS-16 remains open. A dedicated revision summary is a proposed improvement, not an evaluated correction.
Live adoption and independent review remain unproven by these authored scenarios.
All earlier owner outcomes remain open. EP-06 is done under D-042; EP-07 is active for the next bounded run.
