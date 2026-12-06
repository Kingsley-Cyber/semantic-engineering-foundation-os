# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-06-complete-cycle.md
**Revision:** 14b1347 plus round-2 review and generic recovery-report correction
**Audited at:** 2026-12-06T00:02:25.412391+00:00

## Intent Contract

Prove the authored A9 requirement-to-recovery cycle and A10 mid-slice reconciliation through public commands.
Preserve unrelated work, prior plans, original tests, frozen criteria and every unsuccessful evaluation.
Owner review remains separate. Deliver the verified branch and activate P7 only after executable acceptance passes.

## Actual Runtime

`sef` dispatches through `kernel.sef.main`; init renders the Copier baseline and shared recovery skill.
`kernel.change.propose` delegates change structure to OpenSpec and impact to the existing graph adapter.
The mapped records retain authority. `.sef/local/graph.sqlite` remains the sole derived code/document index.
`resume` exposes mapped roles, plan records and real snapshot refs independently of HEAD.
The frozen recovery task forbids external-repository commands. Round 2 uses the documented Git fallback and reads local records.
Its answer fixes revisions and snapshot provenance, but does not report the manifest's governing relationships.
The only admitted behavior change adds generic role/path reporting to `skills/session-recovery/SKILL.md`.
The unchanged cycle driver copies that skill through public baseline initialization into the new scratch project.
The final-round driver fails before app-server initialization here. It produces no answer or usage.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Public proposal plus impact | OpenSpec change preserves source, plan and impact | entrypoint: sef change propose; wiring: kernel.sef.main to kernel.change.propose; outcome: source, prior plan and impact files; verification:PASS cycle-round3/commands.json and round3-input-audit.json | WORKING | A10 adapter works | OpenSpec and graph | None; public adapter is proven | python3 development/evidence/ep06/audit_round3.py |
| REQ-002 | A9 complete cycle with correct fresh recovery | Real application receipts, source-linked chain and complete fresh report | recovery-round2-review.md finds criterion 2 partial. Other frozen criteria pass. recovery-round3-local/receipt.json records exit 1, no answer, no usage. | BLOCKED | A9 remains unproven | Permitted fresh runtime | Execute OS-14, archive output and review every frozen criterion | Unchanged recover.py and recovery-criteria.md |
| REQ-003 | A10 reconciliation and preservation | Classified change, affected paths, prior/current plans and preserved unrelated bytes | entrypoint: sef change propose; wiring: OpenSpec adapter plus graph impact; outcome: revisions 1/2, unchanged health.py and original tests; verification:PASS unchanged cycle evaluator via audit_round3.py | WORKING | Authored preservation proven | REQ-001 | None; owner judgment stays separate | python3 development/evidence/ep06/audit_round3.py |
| REQ-004 | Discoverable recovery anchors | Resume exposes snapshot and mapped plans | entrypoint: sef resume/preflight; wiring: kernel.sef.main to resume; outcome: refs independent of HEAD and mapped current/prior records; verification:PASS 24 unchanged kernel/recovery checks and cycle-round3/commands.json | WORKING | Mechanism available | Git refs and role map | None; semantic reporting remains REQ-002 | tools.test_recovery_surface |

## Directory Contract

`kernel/sef.py` owns continuity dispatch; `kernel/change.py` owns the OpenSpec boundary.
Mapped files own requirements and plans. The graph stores derived relationships, not a second task authority.
`skills/session-recovery/SKILL.md` owns shared recovery procedure; baseline rendering copies it without scenario-specific substitutions.
`development/evidence/ep06` owns receipts, source identities and builder reviews. Scratch projects remain under `/tmp/sef-ep06`.
Original tests, drivers, criteria and historical evidence remain immutable. No new parser or grading heuristic is admitted.

## Remediation Order

1. Completed: preserve round 2 byte-for-byte and review every criterion against inspected sources.
2. Completed: require generic role/path reporting, regenerate the isolated cycle and audit its working/snapshot bytes.
3. Blocked: execute the final semantic round from a permitted runtime using OS-14.
4. After actual review passes, finish EP-06 and activate P7 for the next bounded run.

Rollback: revert only the skill correction; retain all historical evidence. No live repository or host configuration changes are required.

## Verification Record

Baseline graph check: exit 0; no errors, warnings or stale generated files. Historical stale evidence remains visible.
Unchanged suites: 48 prototype, 24 kernel/recovery and seven graph/proposal checks pass. Both OKF bundles pass.
`python3 development/evidence/ep06/audit_recovery_round2.py`: exit 0; five archived files and 82 frozen files match.
`python3 development/evidence/ep06/audit_round3.py`: exit 0; 90 frozen files remain intact.
The unchanged cycle evaluator verifies 52 source files and one alias against working and snapshot bytes.
`quick_validate.py skills/session-recovery`: exit 0. This validates skill structure, not semantic recovery.
`recover.py` on cycle-p8qxea5p: exit 1 before app-server initialization; Operation not permitted.
Both local GPU models returned upstream HTTP 500. No local-model extraction or draft was produced.

## Residual Unknowns

The role-reporting correction has no successful fresh-session observation yet. A9 remains unproven.
Two semantic rounds failed. The repository permits one more; startup failures do not consume a semantic round.
Round 2's remaining omission existed in round 1. This review adds no new criteria or implementation requirements.
Round 3 changes only the generic skill plus regenerated names, interpreter paths, timing receipts and source hashes.
The product code, both plan revisions, frozen driver, prompt template and criteria remain identical.
OS-14 owns permitted execution. OS-11 retains owner review; earlier owner outcomes remain open.
Live adoption, independent review and owner acceptance are not proven by these authored scenarios.

Delivery: commit `5917562` passes every implementation job on push 47585951644 and PR 47585953518.
EV-ep06-finalround-ci binds current implementation and audit bytes to that tested commit.
The owner-acceptance job retains identical inherited failures; round3-owner-comparison.json and round3-owner-failure.log preserve them.
Secret scanning passes. No semantic recovery success is claimed; OS-14 remains the blocked next action.
