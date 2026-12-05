# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-04-adopt-continuity.md
**Revision:** 379d658c2fdb5c530a41659408d9011d5aeb571c; owner D-028 changes and comparison runner uncommitted
**Audited at:** 2026-12-05T21:34:44.852606+00:00

## Intent Contract

Prepare reversible continuity patches for language and URCP, using their current working bytes.
Preserve existing authority, task ownership, tests, source files and unfinished work.
Prove scratch application, drift rejection, role resolution, recovery commands, checkpoint and reversal.
Record the optional Beads trial with auto-push disabled.
Deliver a private branch and PR with implementation CI, then activate EP-05.
D-026 reserves live application and owner judgment. Those outcomes remain open until observed.

## Actual Runtime

Root `sef` calls `kernel/sef.py:main`.
`load_manifest` resolves project-relative roles; `resume` reads the state's `Next action` heading.
`check` validates configured state sections and role targets. It does not judge prose or active-task correctness.
`checkpoint` captures working bytes through Git snapshot refs, including an unborn repository.
`init` preserves existing manifests; otherwise `baseline/render.py:render` generates skills even with no modules.
Those generated workflows exceed this adoption contract. Reviewed manifests avoid importing competing workflows.

Language has no HEAD. All captured files are untracked; a HEAD-only clone would lose its entire implementation.
Its current state already records D069. CHECKLIST and semantic_carrier_deltas.json confirm the owner removal.
Its recovery contract forbids a fourth fresh-maintainer evaluation without explicit authorization.
URCP has HEAD b645ea51df71890a073395e09b036bb9094b4454 and local ignore-file changes.
Its control map owns task routing. The local Beads database is absent; checkpoint has no active task or next action.
Do not reconstruct those missing task facts from historical prose.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Faithful working copies | Hash comparison including untracked files | language-source.json records 488 files; urcp-source.json records 162 files including checkpoint and reconcile | PARTIAL | Prevent lost work | Source access | Verify copies and native checks | run_native.py |
| REQ-002 | Minimal mapped adoption | Patch, source guards, resume and reverse proof | `kernel/sef.py:171` requires Next action; both sources lack that heading | MISSING | Resume currently fails without mapping | REQ-001 | Append routing and correction; add manifest and ignore entry | adoption.py proof |
| REQ-003 | Independent language recovery | Real fresh output and bounded resumed work | `context/SESSION_STATE.md` records three exhausted rounds; EP-03 records host failures | BLOCKED | No independent recovery success | Owner extends evaluation authorization and authenticates host | Queue exact owner procedure | Preserved transcript plus artifact review |
| REQ-004 | Beads boundary trial | Isolated lifecycle with auto-push off | bd 1.3.0 supports --sandbox, --skip-hooks and --skip-agents; Dolt 2.3.5 installed | PARTIAL | Prevent second task authority | Scratch isolation | Exercise supported lifecycle | Recorded commands and config |
| REQ-005 | Delivered implementation | Private PR and tested commit identity | Initial SEF gates pass: 48 prototype tests, 22 kernel tests, OKF bundles, gitleaks | PARTIAL | Reviewable delivery | REQ-001, REQ-002, REQ-004 | Commit, push, inspect CI, hand off | gh run view |

## Directory Contract

`kernel/` retains deterministic continuity ownership. No kernel repair is admitted at this point.
`baseline/` retains new-project generation; no template expansion is needed.
`development/adoption/ep04/` owns hashes, patches, commands and observed receipts.
Adopter governance retains domain intent and acceptance. Existing sources and tests are immutable.
Language CHECKLIST remains its sole completion ledger. URCP Beads and harness retain task and proof authority.
No new task database, task ledger, source canon, graph engine or provider enters either adoption patch.

## Remediation Order

First verify captured copies and record existing check failures.
Then create and exercise the smallest patches through public SEF commands.
Reverse each patch and compare every original byte; reject changed-source application before writing.
Exercise Beads separately. It must never touch either adopter's database.
Record owner procedures, deliver CI evidence and activate EP-05.
Rollback boundary: reverse only the hash-matched patch. Preserve unrelated work and local snapshot records.

## Verification Record

Language native suite: exit 0; 24 executions in 37.422 seconds, with inherited repeated methods.
URCP native suite: exit 1; 194 passed and three failed in 90.95 seconds.
`test_remaining_work_is_in_beads` requires the absent source task database.
`test_mise_tasks_documented_and_executable` cannot store scratch trust in the sandbox-protected home.
`test_status_json_reports_provider_states` requires graft UNAVAILABLE, while installed provider discovery reports AVAILABLE.
The prior run stopped at that assertion. D-028 now authorizes before/after comparison without changing any assertion.
`EV-ep04-urcp-baseline` preserves exit 1; adjacent JSON contains the complete result and source identities.
The native suite changed the scratch checkpoint; the live source still matches every captured identity.
Both `adoption.py source-check` live-source commands exit 0, recorded through the evidence runner.
Language public apply, reverse, drift, resume and checkpoint pass in language-proof.json.
Its unchanged native suite passes 24 executions before and after. URCP proof is running.
Beads open, claim and close commands succeeded with auto-push disabled. Independent recovery remains owner-blocked.


`python3 tools/sef_graph.py check`: exit 0; no errors, warnings or stale generated files.
EP-04's listed prototype suite: exit 0; 48 tests.
EP-04's pinned Python 3.11 kernel suite: exit 0; 22 tests.
Both `scripts/validate_okf.py` bundles: exit 0.
`gitleaks git --no-banner --redact .`: exit 0; 36 commits scanned, no leaks.
`offload` returned HTTP 500 twice. Targeted source reads replaced unavailable bulk extraction.
Native adopter results appear in adjacent command receipts. Draft tool paths have no adoption proof yet.

## Residual Unknowns

D-028 resolves the URCP environment gate. D-029 uses unchanged test IDs, exits and failure reasons before and after adoption.
No assertion, test, installed-tool visibility or acceptance criterion was changed to obtain a pass.
The intent report initially used CONCERNS; its validator rejected that verdict because required outcomes are blocked.
The corrected BLOCKED verdict passes the unchanged report validator.


Live adoption and useful fresh-language recovery remain unproven.
An owner-authorized evaluation extension must precede another fresh-maintainer attempt.
URCP lacks its local task database; owner task restoration or selection remains necessary.
Ignored URCP indexes and environment caches are excluded. The capture manifest lists every exclusion.
Source copies prove only the captured working bytes, not historical claims in their documentation.
