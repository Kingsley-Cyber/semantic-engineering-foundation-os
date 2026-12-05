# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-04-adopt-continuity.md
**Revision:** 8537b2f9b8ea24045681d644513214e5b6a22804; final continuity handoff follows
**Audited at:** 2026-12-05

## Intent Contract

Prepare reversible continuity patches for language and URCP from their actual working bytes.
Preserve existing authority, task ownership, tests, source files and unfinished work.
Prove scratch application, drift rejection, role resolution, resume, checkpoint and reversal.
Compare unchanged native test IDs, exits and failure reasons under D-028.
Record the optional Beads boundary with auto-push disabled, and deliver verified implementation through PR #5.
D-026 reserves live adoption and recovery judgment for the owner. These remain required outcomes, not observed successes.

## Actual Runtime

Root sef calls kernel/sef.py:main.
load_manifest resolves project-relative roles; resume reads the mapped state's Next action section.
check validates configured sections and role targets; it cannot judge useful recovery.
checkpoint captures working bytes through Git snapshot refs, including language's unborn repository.
Public adoption.py checks source and patch identities before Git applies or reverses the reviewed patch.
prove_adoption.py exercises those public commands against actual captured working bytes.

Language has no HEAD. Its 488 captured files include its untracked implementation, tests and current evidence.
Its current state already records D069. The patch restates that removal without restoring removed lead groups.
Its governing contract forbids a fourth recovery evaluation without an explicit owner extension.
URCP has HEAD b645ea51df71890a073395e09b036bb9094b4454 and 162 captured working files.
Its control map owns task routing. The actual Beads database is absent; no task was reconstructed.
URCP requires Python 3.12. The corrected instructions use that interpreter; language retains Python 3.11.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Faithful source and preserved behavior | Current hashes and unchanged native outcomes | entrypoint: adoption.py prepare/source-check; wiring: verify_source and native CLI suites; outcome: captured bytes and unchanged test IDs/exits/reasons; verification:PASS in both proof receipts | WORKING | Prevent lost work and regressions | Source access | None for captured revision | prove_adoption.py language / urcp |
| REQ-002 | Reversible mapped adoption | Public apply, check, resume, checkpoint, rejection and undo | entrypoint: adoption.py and sef; wiring: change/load_manifest/resume/checkpoint; outcome: mapped original state, exact snapshots, unchanged HEAD/index/branches and byte-identical reversal; verification:PASS in both proof receipts | WORKING | Deterministic continuity | REQ-001 | None for captured revision | Public command records in *-proof.json |
| REQ-003 | Useful fresh-language recovery and live adoption | Actual permitted work resumed without this conversation | Current language state explicitly requires an owner evaluation extension; OS-7 and OS-8 contain exact live procedures and undo | BLOCKED | Full P4 live outcome remains unproven | Owner extension and live application under D-026 | Owner executes OWNER_PROCEDURE.md and reviews actual outputs | Recovery transcript plus changed-work evidence |
| REQ-004 | Optional Beads boundary trial | Isolated lifecycle, disabled auto-push and stated authority | entrypoint: bd --sandbox; wiring: embedded Dolt task storage; outcome: seftrial-hfo open/in_progress/closed with auto-push false and no remote; verification:PASS in beads-trial.json and EV-ep04-beads-closed | WORKING | Prevent competing task authority | D-009 | None for authored lifecycle scope | bd config show and bd show; BEADS_BOUNDARY.md |
| REQ-005 | Delivered implementation | Private PR and passing implementation CI for delivered behavior | entrypoint: GitHub Check workflow; wiring: push and PR jobs; outcome: all implementation jobs pass on 8537b2f and 363 subjects match; verification:PASS in EV-ep04-implementation-ci | WORKING | Reviewable delivery | REQ-001, REQ-002, REQ-004 | None for implementation delivery; owner review remains OS-1 | ci-push.json, ci-pr.json and subject-byte comparison |

## Directory Contract

kernel/ retains deterministic continuity ownership; baseline/ retains new-project generation. Neither required a code change.
development/adoption/ep04/ owns patches, source preconditions, public verification and command receipts.
Existing adopter governance retains intent, task authority, domain acceptance and completion ledgers.
OWNER_STEPS.md and OWNER_PROCEDURE.md own external actions; they do not count as executed live acceptance.
No additional task database, workflow, mutable canon, graph engine or host hook enters either adoption patch.

## Remediation Order

The in-repo package is delivered in PR #5 with passing implementation CI.
EP-05 is now active under D-026 while the explicit live gaps remain open.
The owner applies patches through source guards, grants the language evaluation extension and judges actual recovery.
Rollback reverses only unchanged patch targets, preserving unrelated work and local snapshots.

## Verification Record

Language: 24 native unittest executions pass before and after; inherited methods produce 20 distinct method IDs.
URCP: 197 test IDs match before and after; 194 pass and three fail with identical failure output.
The failures concern missing .beads, sandbox-protected mise trust and installed graft versus an UNAVAILABLE expectation.
All original source/test input hashes remain unchanged outside the reviewed patch paths. Live source hashes still match.
Public apply/check/resume/checkpoint, source-drift refusal and reversal pass for both captured repositories.
Checkpoint proof compares source bytes, snapshot blobs, HEAD, index and branches.
Native tests mutate scratch files; their before tree remains saved and fresh original bytes feed the after run.

The first proof stopped at an incompatible macOS temporary location before patching; its receipt remains recorded.
The evidence recorder rejected a shell-style environment prefix because it executes argv without a shell.
The alternative uses env TMPDIR=/tmp. No assertion changed.
URCP's first public SEF invocation failed because uv rejected Python 3.11 against its >=3.12 project requirement.
D-030 changes interpreter setup only; every verifier assertion remains unchanged. The failed receipt remains recorded.
Both proofs run against the corrected verifier; evidence records distinguish those revisions.

Beads 1.3.0 and Dolt 2.3.5 completed the authored lifecycle in a separate scratch repository.
Actual config output confirms auto-push false before task creation and after closure. No remote was configured.
This proves task persistence and the documented boundary, not parallel-agent benefit or product acceptance.

SEF pre-implementation gates pass: 48 prototype tests, 22 kernel/baseline/replay checks, both OKF bundles and gitleaks.
Final local gates also pass: 48 prototype tests, 22 kernel/baseline/replay checks, both OKF bundles and gitleaks.
Push 47574709201 and PR 47574712851 pass all implementation jobs for 8537b2f.
EV-ep04-implementation-ci compares 363 current behavior/proof subjects with that tested commit.
The separate owner-acceptance job fails; EV-ep04-owner-acceptance-final preserves exit 1 and OS-1 retains review.

## Residual Unknowns

Live adoption and useful fresh-language recovery remain unproven under OS-7 and OS-8.
No fourth evaluation was attempted. The prior Claude login and Codex nested-sandbox failures remain recorded in EP-03.
URCP lacks its actual task database; OS-6 retains restoration or owner task selection without invented task facts.
Ignored URCP environments and indexes are excluded; manifests list the exclusions and proof records list snapshot exclusions.
Source copies prove captured bytes only. They do not validate historical claims in those source documents.
The BLOCKED verdict preserves the live outcome gap; D-026 can still close the bounded in-repo ExecPlan after delivery.
