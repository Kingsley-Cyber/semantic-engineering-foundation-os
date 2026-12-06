---
id: EP-06
phase: P6
objective: "Prove the full requirement-to-recovery cycle and preserve unrelated work during a mid-slice change"
state: done
requirements: [REQ-repository-local-authority, REQ-design-implementation-observation-separation, REQ-evidence-verified-completion, REQ-bounded-graph-context]
authority: [D-015, D-016, D-017, D-018, D-019, D-020, D-022, D-026, D-028, D-042]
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
next_action: "EP-06 is done under D-042; execute active EP-07 in the next bounded run; retain OS-16 and no fourth recovery round"
x-documents: [C-query, C-kernel, C-evidence]
---

# EP-06: Complete cycle

The owner accepts P6 under D-042 with A9 partial: five of six frozen criteria pass builder review.
Criterion 2 remains partial because the final answer omits prior plan revision 1.
EP-06 is done; EP-07 is active for the next bounded run. No fourth recovery round is authorized.

## Purpose / Big Picture

Deliver PLAN P6 and its A9/A10 acceptance through public commands on a scratch project.
Connect a requirement, semantic contract, architecture, code, graph, verification and fresh-session recovery.
Introduce a new requirement during implementation. Reconcile affected work while retaining unrelated progress.
Owner review remains separate from mechanical proof. Authored scenarios do not establish independent production adoption.

## Progress

- [x] 2026-12-06T00:44:14.120520+00:00: Delivered e7afdba; all implementation CI jobs pass on push 47589137529 and PR 47589143210. Owner flags match the supplied decisions.

- [x] 2026-12-06T00:41:20.530984+00:00: Handoff gates pass: 48 prototype, 24 kernel/recovery, seven graph/proposal; both OKF bundles and graph check pass.

- [x] 2026-12-06T00:39:44.242314+00:00: Recorded partial A9 acceptance, queued OS-16, and refined EP-07 for the next bounded run.

- [x] 2026-12-06T00:20:05.062401+00:00: Archive and input audits pass. All 108 frozen evidence/test/launcher files retain their bytes.
- [x] 2026-12-06T00:20:05.062401+00:00: Local gates pass: 48 prototype, 24 kernel/recovery, seven graph/proposal; both OKF bundles pass.

- [x] 2026-12-06T00:18:49.695909+00:00: Archived all five round-3 outputs byte-for-byte and reviewed every frozen criterion.
- [x] 2026-12-06T00:18:49.695909+00:00: Recorded D-041: criterion 2 remains partial; the final answer omits prior revision 1.
- [x] 2026-12-06T00:39:44.242314+00:00: D-042 supplies owner disposition. A9 remains partial after three rounds; full recovery is not proven.

- [x] 2026-12-06T00:10:18.106954+00:00: Completed EV-ep06-finalround-ci after correcting the GitHub log cache location; archived unchanged owner failures.

- [x] 2026-12-06T00:08:57.275512+00:00: Delivered 5917562; implementation CI passes on push 47585951644 and PR 47585953518. EV-ep06-finalround-ci preserves the inherited owner failure.

- [x] 2026-12-06T00:06:03.865434+00:00: EV-ep06-finalround-kernel/prototype/proposal pass 24, 48 and seven unchanged checks. Both OKF bundles and worktree secret scanning pass.

- [x] 2026-12-06T00:01:47.232368+00:00: Archived all five round-2 outputs byte-for-byte; reviewed every frozen criterion in recovery-round2-review.md.
- [x] 2026-12-06T00:01:47.232368+00:00: Added generic role-reporting instructions; regenerated the cycle with the unchanged driver and evaluator.
- [x] 2026-12-06T00:01:47.232368+00:00: Final-round audit passes. Local recovery exits 1 before app-server initialization; OS-14 retains permitted execution.

- [x] 2026-12-05T23:51:42.522368+00:00: Delivered `95d97b4`; all implementation CI jobs pass on push 47584426039 and PR 47584429569. Owner-acceptance remains inherited.

- [x] 2026-12-05T23:47:49.692967+00:00: Public resume exposes snapshot refs and current/prior plan records. EV-ep06-recovery-surface passes 24 checks.
- [x] 2026-12-05T23:47:49.692967+00:00: EV-ep06-round2-inputs audits the regenerated cycle. OS-13 hands round 2 to the supervisor.
- [x] 2026-12-05T23:37:49.421787+00:00: ca43688 passes all implementation jobs on push 47583260259 and PR 47583265319. Inherited owner-acceptance failure remains separate.

- [x] 2026-12-05T23:35:15.278110+00:00: EV-ep06-recovery-archive proves archive integrity only. Original tests and frozen inputs retain their bytes; all local gates pass.

- [x] 2026-12-05T23:04:54Z: Read the contract, traced public commands and recorded the passing baseline in evidence/ep06/intent-gap.md.
- [x] 2026-12-05T23:09:46.558850+00:00: Public proposal adapter passes real OpenSpec/CRG integration; EV-ep06-proposal records preservation and rejection checks.
- [x] 2026-12-05T23:13:36Z: Authored mechanical cycle passes; source snapshots, proposal impact, native checks and checkpoint preserved.
- [x] 2026-12-05T23:33:50.312262+00:00: Archived the permitted recovery and reviewed every frozen criterion in evidence/ep06/recovery-review.md.
- [x] 2026-12-06T00:18:49.695909+00:00: Reviewed the historical round-2 gap in round 3. Role reporting improved; prior-revision reporting regressed.
- [x] 2026-12-05T23:33:50.312262+00:00: The unchanged recovery driver still fails before app-server initialization here. OS-12 records permitted-runtime execution.
- [x] 2026-12-05T23:24:09.224216+00:00: Delivered draft PR #7. d1ca3d5 passes all implementation jobs on push 47581945673 and PR 47581965596. Owner-acceptance remains failed.
- [x] 2026-12-05T23:20:22.351024+00:00: Prepared EP-07 as draft; activation waits for actual EP-06 recovery.

## Surprises & Discoveries

Concurrent evidence registrations lost the first record during replacement. Re-registering the archive sequentially restored both successful records.
Both recorded child exits are zero. The semantic verdict remains failed. No original evidence or assertion changed.

GitHub log retrieval failed because its default cache was outside the writable sandbox.
Checkpoint fb821cb recorded confirmed CI results before the evidence registration finished.
The scratch cache `/tmp/sef-ep06/gh-cache` permits retrieval; the following checkpoint supplies the actual evidence record and failure archive.

The first final-gate registration passed a shell assignment to an argv-only executor. It raised FileNotFoundError before running tests.
The corrected command uses `env UV_CACHE_DIR=/tmp/sef-ep06/uv`; no suite or assertion changes.

Round 2 reads the manifest but reports only a generic link. Reading evidence does not prove communicating its governing relationships.
The correction adds two generic sentences to the shared skill. No expected answer or scenario-specific mapping enters it.
The new cycle changes that skill plus regenerated project names, interpreter paths, timings and source hashes.
All product code, mapped plans, criteria, drivers, prior evidence and existing tests remain unchanged.
The final-round startup again fails before generation; its empty output is preserved and consumes no semantic round.


The checkpoint capture already records ref and commit. Reading Git refs avoids another metadata store and survives deleted local caches.
Resume displays mapped plan records verbatim, including prior OpenSpec plans. Interpretation stays with the agent.
The unchanged cycle evaluator fixes its input location relative to its file. The new audit copies its exact bytes into scratch.
That scratch location points to the new cycle artifacts. No evaluator assertion or expected value changes.
Fifteen existing test files and all prior EP-06 evidence, except the living intent-gap report, retain their bytes.
The regenerated cycle changes six final source files. Two contain the generic recovery instructions; four contain regenerated metadata or receipts.
round2-provenance.json records every old and new hash. No round-1 feedback appears in the scratch project.


The permitted answer inferred missing provenance from an unborn HEAD. SEF had already stored a valid snapshot ref.
The default uv cache is outside the sandbox. The same test commands pass with UV_CACHE_DIR=/tmp/sef-ep06/uv.
No assertion, evaluator or frozen source was changed.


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

- Decision (owner, D-042): P6 is accepted with A9 recorded as partial, 5 of 6 frozen criteria after three rounds.
  Owner's words: "Yes, accept". Next: write the A9 result and the acceptance into Outcomes & Retrospective; add
  an `OWNER_STEPS.md` row for the known limitation (a fresh agent does not state the prior plan revision number;
  a possible fix is for `sef resume` to print it); mark EP-06 `done`; refine EP-07 and mark it `active`.
  No fourth round. Date/Author: 2026-12-06, assistant recording the owner's D-042.

D-041 retains the criterion 2 failure already recorded in round 1. Linking the prior plan does not report its revision.
The final answer states revision 2 but omits revision 1. Every other frozen criterion passes builder review.
The generic skill correction directs reporting toward criterion 2; that influence is explicit in recovery-round3-review.md.
OS-14 execution is complete. All three semantic rounds failed; owner disposition is required before any further recovery evaluation.
Do not alter the answer, frozen criteria, tests, prior evidence or EP-07 draft state.

- Decision: OS-14 round 3 (the last) is executed. The supervising assistant ran it outside the sandbox on
  2026-12-06: `python3 development/evidence/ep06/audit_round3.py` (exit 0), then `python3
  development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-p8qxea5p /tmp/sef-ep06-recovery-round3` (exit 0,
  74 s, `answer.md` 5,001 bytes). A search of the new scratch project found no prior findings, review text or
  criteria. Note for the review: the round-3 skill change ("Name the governing roles and their mapped paths") is a
  general recovery requirement, but it pushes toward criterion 2; say so in the A9 record.
  If round 3 passes every criterion, record A9 as passed, mark EP-06 `done` and activate EP-07. If it fails, record
  A9 as failed after three rounds with the diagnosis, keep EP-06 `blocked`, and end the run: the acceptance requires a
  correct fresh recovery, no fourth round is allowed, and only the owner can accept P6 without it.
  Date/Author: 2026-12-06, assistant.

D-040 records the round-2 judgment and generic reporting correction. The unresolved finding already existed in round 1.
No new criterion, kernel behavior or prose-grading rule is admitted. OS-13 execution is complete, not semantic acceptance.
The corrected isolated cycle is ready for OS-14. Two semantic rounds failed; the third is the final permitted round.


- Decision: OS-13 round 2 is executed. The supervising assistant ran it outside the sandbox on 2026-12-05:
  `python3 development/evidence/ep06/audit_round2.py` (exit 0, status PASS), then `python3
  development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-9ebuo8dk /tmp/sef-ep06-recovery-round2` (exit 0,
  63 s, `answer.md` 4,695 bytes). Before the run, a search of the new scratch project found no round-1 findings,
  review text or criteria. Driver, prompt template and criteria were not changed. The events show the fresh session
  ran `git for-each-ref refs/sef/snapshots/` and `git show` on the snapshot ref. Next: archive the directory byte for
  byte, judge every criterion with answer passages and source citations, and record A9 as builder review. If round 2
  fails, diagnose before round 3 (the last). Date/Author: 2026-12-05, assistant.

- Decision (assistant, D-028 cases 3 and 4): do not run round 2 on unchanged inputs. A second run of the same prompt
  that happens to pass would be favorable-result selection, not proof. The owner's rule is to diagnose the design flaw
  after a failed round. Diagnosis from the round-1 events (`recovery-permitted/events.jsonl`): the fresh session read
  `.agents/skills/session-recovery/SKILL.md`, `foundation.toml`, `development/SESSION_STATE.md` and `PLANS.md`, ran
  `git rev-parse HEAD` on the unborn branch, and never ran `sef resume` or `git show-ref`. `kernel/sef.py:snapshot`
  writes recovery commits under `refs/sef/snapshots/` without moving HEAD, and no recovery file names that ref. So the
  kernel hides its own recovery anchor from a new agent. That is a product defect (criterion 4 FAIL), and the
  reconciliation checkpoint and prior plan revision are also not prominent enough on the recovery path (criteria 4
  and 2).
  Next: fix the general recovery surface, not this one answer. For example: `sef checkpoint` records the latest
  snapshot ref and commit in the state file or a mapped record; `sef resume` prints the latest snapshot ref, the
  reconciliation checkpoint and the current and prior plan revisions; the session-recovery skill tells the agent to
  run `sef resume` first and to check `refs/sef/snapshots/` before it claims there is no commit. Add tests for the new
  behavior. Keep the frozen prompt and `recovery-criteria.md` unchanged, and do not mention the round-1 findings in
  any file the fresh session reads. Regenerate the scratch cycle with the fixed kernel, record every changed source and
  its new hash (never reuse frozen hashes for changed inputs), and keep round 1 and its failure in the evidence.
  Then write an OS row marked "supervisor runs" with the exact round-2 commands, set EP-06 `blocked`, and end the run.
  The supervisor runs round 2 outside the sandbox and reopens EP-06 for review. Round 3 is the last (repo maximum).
  Date/Author: 2026-12-05, assistant.

D-038 records the failed semantic review and current runtime gap. Preserve the answer; do not substitute an exit-zero receipt.
That earlier no-change conclusion is superseded by the active remediation decision above and D-039.
The existing snapshot works; its discoverability and mapped plan visibility require correction.
Checkpoint already persists ref and commit in its capture record. Resume will read Git refs directly, including without local caches.
Plan text remains verbatim and authoritative. No semantic parser, grading rule or additional state store is admitted.


- Decision: the OS-10 runtime blocker is cleared. The supervising assistant ran the frozen procedure from a normal
  shell outside the Codex sandbox on 2026-12-05: `python3 development/evidence/ep06/audit_cycle.py` (exit 0, frozen
  bytes verified), then `python3 development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-669cnhlx
  /tmp/sef-ep06-recovery-permitted` (exit 0, 47 s, `answer.md` 3,948 bytes). The prompt, criteria and scripts were not
  changed, and the fresh session was not briefed. Next: copy that directory into `development/evidence/ep06/`, judge
  the answer against every item in `recovery-criteria.md` with source citations, and record A9 as builder review.
  A process exit is not recovery: if the answer fails a criterion, record that honestly. OS-11 stays the owner's.
  Date/Author: 2026-12-05, assistant.

D-019 selects OpenSpec changes plus SEF impact analysis. Preserve that boundary rather than creating another task authority.
D-026 queues owner review without converting missing execution into a successful observation.
Record implementation judgments as assistant decisions. Never create an accepted row.
D-035 admits one proposal adapter. Interpretation fields remain explicitly proposed; reconciliation stays in the mapped plan.
D-036 records the setup correction and directory-alias integration. No assertion changed.
D-037 preserves the runtime blocker. Missing recovery is not an owner-review substitute.

## Outcomes & Retrospective

The owner accepts P6 under D-042 with A9 partial. Five of six frozen criteria pass builder review.
Criterion 2 remains partial: the round-3 answer never states prior plan revision 1.
Rounds 2 and 3 recover snapshot provenance after the general recovery-surface correction.
A10 retains its authored mechanical reconciliation and preservation proof. Owner acceptance does not change any observed result.
OS-15 is resolved by D-042; OS-16 retains the revision-number limitation. No fourth round is authorized.
EP-07 is refined and active for the next bounded run. This run makes no runtime or evaluation changes.
All three answers, reviews, source snapshots and original tests remain unchanged.
The generic role-reporting guidance also directs reporting toward criterion 2; its review disclosure remains intact.
Earlier host and live-adoption outcomes remain separate. No independent review is claimed.
EV-ep06-owner-handoff preserves 402 tracked paths and proves the launcher selects EP-07.
Commit `e7afdba` passes every implementation job on push 47589137529 and PR 47589143210.
The owner-acceptance job flags the supplied D-042 alongside D-022 and D-024 through D-028; OS-1 retains merging.
This final checkpoint records delivery evidence only. Its own CI remains visible in draft PR #7.

### Historical final-round verdict before D-042

Round 3 recovers governing relationships, implementation, preservation, checkpoint provenance, evidence limits and the authorized next action.
It reads and cites the prior plan but omits its revision number. The same omission failed criterion 2 in round 1.
A9 therefore remains unproven. The repository permits no fourth semantic round, so EP-06 remains blocked.
recovery-round3-review.md cites every frozen criterion, answer passage, event line and relevant source.
The archive preserves all five actual outputs. Both earlier failed rounds, original tests and the protected launcher remain unchanged.
A10 retains its authored mechanical proof. OS-11 and earlier owner outcomes remain separate and open.
No implementation change is admitted. The remaining action is owner disposition, not another model retry.

### Historical pre-execution checkpoint

Round 2 passes purpose, implementation, checkpoint, evidence-limit and next-action review. Manifest role reporting remains partial.
The archived answer and all previous failures remain intact. A9 stays unproven; EP-07 stays draft.
The two-sentence skill correction passes structural validation and appears in the regenerated baseline.
The unchanged evaluator verifies 52 source files and one alias against working and snapshot bytes.
The new scratch root is `/private/tmp/sef-ep06/cycle-p8qxea5p`; round3-provenance.json records all changed source identities.
Local recovery exits 1 before app-server initialization with Operation not permitted. No answer or usage exists.
OS-14 names the exact permitted-runtime procedure. OS-11 remains separate owner review.
EV-ep06-round2-reviewed-archive proves archive integrity. EV-ep06-finalround-inputs proves preserved sources, not recovery quality.
Final local suites pass: 48 prototype, 24 kernel/recovery and seven graph/proposal checks. Both OKF bundles pass.
The protected launcher, Git configuration, hooks and accepted decision rows remain unchanged.
Commit `5917562` passes every implementation job on push 47585951644 and PR 47585953518.
EV-ep06-finalround-ci matches changed implementation and audit files to that tested commit.
The separate owner-acceptance job retains identical inherited failures. This checkpoint changes delivery evidence and planning state only.

### Previous recovery-surface outcome

D-039 implements the supplied recovery remediation. Public resume now exposes existing Git anchors and mapped current/prior plans.
The baseline entry and shared recovery skill direct agents to that path before inspecting evidence.
EV-ep06-recovery-surface passes the unchanged kernel suite plus two public recovery checks. CI includes those new checks.
The unchanged prototype suite passes 48 tests and graph/proposal passes seven. Both OKF bundles pass.
EV-ep06-round2-inputs proves all 52 regenerated source files and one alias match the new checkpoint.
The unchanged evaluator audits the new data through a byte-identical scratch copy. Historical inputs and outputs remain unchanged.
The snapshot is `555c3203c6b69e5a7792c3f1fcc1cd969eaab396` in `/private/tmp/sef-ep06/cycle-9ebuo8dk`.
OS-13 assigns fresh evaluation to the supervisor. This run deliberately stops before that assigned external step.
No new semantic evaluation ran. A9 stays unproven; EP-06 stays blocked and EP-07 stays draft.

### Earlier outcome

The authored cycle proves mechanical A10 reconciliation and preservation. A9 now has an actual answer, but it fails review.
The answer recovers behavior and authority limits. It omits the reconciliation checkpoint and falsely denies a commit anchor.
Its prior-plan and role-mapping account is incomplete. The frozen criteria remain unchanged.
The real snapshot commit still matches all 52 source files and one alias. No implementation or original test changed.
The supplied recovery process succeeded; the local resumption still fails before app-server startup with Operation not permitted.
Draft PR #7 retains the raw answer, failed review and startup receipts. P7 stays draft.
OS-10 records the completed permitted execution. OS-12 records the remaining runtime requirement; OS-11 retains owner review.
All local suites pass: 48 prototype, 22 kernel and seven graph/proposal checks. Both OKF bundles and secret scans pass.
EV-ep06-implementation-ci retains the earlier implementation comparison to tested commit d1ca3d5.
The separate owner-acceptance job still concerns inherited accepted decisions; OS-1 retains review and merging.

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

D-042 accepts P6 with partial A9; it does not declare the original A9 criterion satisfied.
The handoff must preserve all failed evaluations, record OS-16, and leave EP-07 as the sole active plan.
The original A9/A10 contract below remains the basis for the recorded evidence.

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
