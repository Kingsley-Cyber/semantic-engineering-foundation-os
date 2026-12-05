---
id: EP-06
phase: P6
objective: "Prove the full requirement-to-recovery cycle and preserve unrelated work during a mid-slice change"
state: blocked
requirements: [REQ-repository-local-authority, REQ-design-implementation-observation-separation, REQ-evidence-verified-completion, REQ-bounded-graph-context]
authority: [D-015, D-016, D-017, D-018, D-019, D-020, D-022, D-026, D-028]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay
  - uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_graph_cli
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "Run frozen recovery from a permitted runtime, review the actual answer, and close A9 only if it passes"
x-documents: [C-query, C-kernel, C-evidence]
---

# EP-06: Complete cycle

This plan is blocked on fresh recovery after mechanical execution. Delivery continues with the missing observation explicit.

## Purpose / Big Picture

Deliver PLAN P6 and its A9/A10 acceptance through public commands on a scratch project.
Connect a requirement, semantic contract, architecture, code, graph, verification and fresh-session recovery.
Introduce a new requirement during implementation. Reconcile affected work while retaining unrelated progress.
Owner review remains separate from mechanical proof. Authored scenarios do not establish independent production adoption.

## Progress

- [x] 2026-12-05T23:04:54Z: Read the contract, traced public commands and recorded the passing baseline in evidence/ep06/intent-gap.md.
- [x] 2026-12-05T23:09:46.558850+00:00: Public proposal adapter passes real OpenSpec/CRG integration; EV-ep06-proposal records preservation and rejection checks.
- [x] 2026-12-05T23:13:36Z: Authored mechanical cycle passes; source snapshots, proposal impact, native checks and checkpoint preserved.
- [ ] Fresh recovery remains blocked: two Codex startup failures and a local GPU alternative produced no answer.
- [x] 2026-12-05T23:24:09.224216+00:00: Delivered draft PR #7. d1ca3d5 passes all implementation jobs on push 47581945673 and PR 47581965596. Owner-acceptance remains failed.
- [x] 2026-12-05T23:20:22.351024+00:00: Prepared EP-07 as draft; activation waits for actual EP-06 recovery.

## Surprises & Discoveries

EP-05 supplies optional graph queries and bounded context. Both A11 graph-enabled planners used plain exploration.
D-034 retains optional status because graph-assisted benefit remains unproven. Do not infer value from mechanical tests.
Earlier host authentication and sandbox failures remain recorded. Verify runtime availability before fresh-session acceptance.
No live project adoption or language recovery evaluation is authorized by this scratch-cycle plan.
The first cycle failed during optional-role CLI setup; the correction declares those roles after initialization.
The second exposed baseline directory aliases rejected by the graph. Link identities now retain their own hashes.
Every assertion remains unchanged; failed receipts remain under cycle/ and cycle-rerun/.
One evidence registration named a missing kernel/hooks.py subject. Its corrected path is kernel/hooks/continuity.py.
The failed registration ran no child test; gate-invocation-error.log preserves the correction.

## Decision Log

D-019 selects OpenSpec changes plus SEF impact analysis. Preserve that boundary rather than creating another task authority.
D-026 queues owner review without converting missing execution into a successful observation.
Record implementation judgments as assistant decisions. Never create an accepted row.
D-035 admits one proposal adapter. Interpretation fields remain explicitly proposed; reconciliation stays in the mapped plan.
D-036 records the setup correction and directory-alias integration. No assertion changed.
D-037 preserves the runtime blocker. Missing recovery is not an owner-review substitute.

## Outcomes & Retrospective

The authored cycle proves mechanical A10 reconciliation and preservation. A9 lacks an actual fresh answer.
All native and public checks pass; 52 files and one alias match working and checkpoint bytes.
Codex failed before app-server startup twice. The local GPU alternative failed before generation.
Draft PR #7 delivers the verified mechanics and preserved failures. P7 remains draft until A9 has actual recovery evidence.
EV-ep06-implementation-ci matches 435 implementation/proof subjects to tested commit d1ca3d5.
The separate owner-acceptance job fails on inherited accepted decisions; OS-1 retains review and merging.

## Context and Orientation

Read AGENTS.md, SESSION_STATE.md, PLAN sections 5.3, 5.5, 5.6, 9 and A9/A10.
Read S5 section 11, architecture/09-planning-ideation-knowledge-context.md, and baseline/README.md.
Trace root sef through kernel/sef.py, kernel/graph.py, and the existing baseline OpenSpec files.
Review EP-05's exact source/freshness limits and pending owner outcomes before choosing the scratch scenario.
Use the intent-gap skill and the existing source authority order. Preserve every original assertion.

## Plan of Work

Create the branch from current HEAD only after this plan becomes active.
Inventory existing public commands and exercised OpenSpec interfaces before adding code.
Choose a small Python scratch project with a real schema-consumer boundary and independent work to preserve.
Record its requested behavior, smallest acceptance evidence, source identities, allowed edits and rollback boundary.
Label the scenario authored; use real tools and fresh model output for its execution and recovery observations.

Initialize with the existing baseline. Write the requirement, semantic contract, architecture and implementation plan in their mapped locations.
Connect those records with the existing graph vocabulary. Implement the smallest functioning behavior through its public application entrypoint.
Index actual working sources, run verification, record evidence and checkpoint the real state.
A fresh session must recover the requirement, authority, current implementation, unproven obligations and authorized next action from disk.
Do not provide expected answers or the builder's verdict in its prompt.

During implementation, capture a new requirement through `sef change propose`, using OpenSpec's proposal directory.
If that public path is missing, add only its required dispatch and adapter behavior.
The proposal records semantic delta, affected requirements/contracts/code/evidence, compatibility, urgency and proposed classification.
Apply PLAN's independent-addition, critical-correction, compatible-extension and future-possibility rules.
Preserve the source change verbatim and retain the previous plan revision.
Show affected work changing at the correct checkpoint. Compare unrelated working bytes before and after reconciliation.
Record the reconciled plan revision, explicit acceptance changes and change-log entry without inventing owner acceptance.

Prove A9 and A10 with public command receipts, source hashes and actual fresh-session outputs.
Keep provider errors, missing observations and review limits visible. Do not replace recovery with an authored answer.
Queue owner review with exact commands and undo; continue all independently executable work.

## Concrete Steps

From this checkout after activation:

    git status --short --branch
    git switch -c codex/EP-06
    python3 tools/sef_graph.py check

Run every frontmatter gate before implementation. Keep scratch projects and dependency caches under `/tmp/sef-ep06`.
Read command help to resolve the pinned OpenSpec interface; record exact executable commands in Progress.
Use tools/sef_graph.py evidence run and inspect the recorded child exit for each accepted claim.
Update this plan and SESSION_STATE at verified boundaries; compile, check and commit each verified slice.
Run gitleaks before pushing only codex/EP-06. Open one PR against main and inspect delivered-revision implementation CI.

## Validation and Acceptance

A9 links the actual requirement, contract, architecture, implementation, index and verification through source-backed evidence.
A fresh session recovers the correct state without receiving the expected answer.
A10 captures the mid-slice requirement, records its impact/classification, preserves unrelated bytes and retains the reconciled plan revision.
The public proposal uses OpenSpec and SEF impact; it does not introduce a parallel task database.
Original assertions remain intact. All gates pass, or unchanged environment failures retain D-028 before/after evidence.
Owner reviews and acceptance remain explicit. Finish only when every executable outcome is proven or a genuine blocker is recorded.

## Idempotence and Recovery

Each verified slice has its own commit and source manifest. Rebuild disposable graph indexes from unchanged sources.
Keep prior proposal and plan revisions. Reject ambiguous duplicate proposal identities instead of overwriting source history.
An interrupted cycle resumes from recorded state and the first unproven acceptance item.
Rollback the isolated scratch scenario or revert its implementation commit; leave live repositories and host settings unchanged.

## Artifacts and Notes

Keep source identities, proposal/impact receipts, native verification, state checkpoints and fresh-session outputs under development/evidence/ep06.
Use `.sef/local/` only for disposable runtime data. Do not commit secrets or unrelated private files.
After verified delivery, mark EP-06 done and activate a self-contained P7 knowledge-seed plan.
Leave P7 execution to its next bounded launcher run.

## Interfaces and Dependencies

kernel/sef.py owns CLI dispatch and continuity. kernel/graph.py owns the optional index and impact/context queries.
OpenSpec owns its proposal/specification layout. Existing repository records own requirements, plan revisions and decisions.
tools/sef_graph.py owns observed evidence recording. Host models perform interpretation and fresh recovery, not deterministic authority changes.
