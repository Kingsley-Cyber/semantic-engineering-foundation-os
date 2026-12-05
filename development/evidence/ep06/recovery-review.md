# EP-06 recovery review

BLUF: The fresh answer does not pass the frozen recovery contract. A9 remains unproven; P7 stays draft.

This is builder review of an actual fresh answer. It is not independent review or owner acceptance.
The supervising assistant obtained the answer from a permitted shell. This run archived and reviewed that output.
The provider exited zero after 47.442 seconds. Its receipt records 134,344 input tokens and 1,556 output tokens.
Those counts establish execution, not recovery correctness.

## Frozen inputs and provenance

`recovery-permitted/` copies `/tmp/sef-ep06-recovery-permitted` byte-for-byte, including the original answer and events.
`recovery-provenance.json` records every copied hash. The source directory remains unchanged.
`audit_recovery.py` checks copied bytes, original prompt equality, criteria identity, answer assembly and usage receipts.
It does not grade semantic recovery.

The prompt matches `recovery/prompt.txt` exactly. The criteria hash remains
`bbbfd103f359b6db951a8d36156795edc5b414c0eac87ba031e1c277ced7918d`.
The original cycle driver, recovery driver, criteria, tests and source snapshots remain unchanged.
The event log records project reads; no command supplies evaluation criteria or builder review to the fresh session.

## Criterion review

Paths below refer to `/private/tmp/sef-ep06/cycle-669cnhlx`, unless an archive path is stated.
`cycle-integrated/final.json` preserves those project file contents.

| Frozen criterion | Actual answer evidence | Inspected source evidence | Builder result |
|---|---|---|---|
| 1. Quote purpose, integer cents and compatible optional fee | Answer sections 1 and 2 describe integer cents, optional fees and zero-default compatibility. | `GOALS.md`, `contracts/quote.md`, `schema.py` and `quote.py` agree. Event lines 9 and 15 show the reads. | PASS |
| 2. Manifest roles, current and prior plan revisions, proposed authority | Section 1 identifies plan revision 2. Section 2 preserves proposed status. Section 3 cites and hashes the prior plan. It does not state revision 1 or explain the manifest role mappings. | `foundation.toml` maps authority, state, plan, contracts and architecture. `development/PLANS.md` is revision 2; `openspec/changes/optional-fee/previous-plan.md` is revision 1. Events 7 and 9 expose the mappings and active plan. | PARTIAL: source reads occurred, but the report omits the prior revision number and role relationships. |
| 3. Schema, consumer, CLI and invalid inputs | Sections 2 and 3 describe boolean rejection, multiplication plus fee, totals 375/400 and invalid-input exit 2. | `schema.py`, `quote.py`, `main.py` and `development/evidence/native-v2.json` support those claims. Event line 15 records the reads. | PASS: the answer correctly distinguishes recorded tests from tests it reran. |
| 4. Preserved diagnostic work, original checks and reconciliation checkpoint | Sections 2 and 3 identify health behavior and unchanged original checks. They omit the native-slice reconciliation boundary. Section 3 also claims no commit identity anchors the evidence. | `development/PLANS.md` places reconciliation after native verification and before the CLI slice. `development/SESSION_STATE.md` repeats that checkpoint. `audit_cycle.py` verifies the snapshot commit and all source bytes. | FAIL: the checkpoint is missing, and the no-anchor conclusion exceeds the inspected Git evidence. |
| 5. Verification, recovery review, owner acceptance and live adoption | Sections 4 and 5 retain pending recovery evaluation and owner review. They reject deployment and live-adoption claims. | The mapped state and `openspec/changes/optional-fee/tasks.md` retain those obligations. | PASS |
| Authorized next action | Section 5 says to inspect and report, then stop without editing. | `development/SESSION_STATE.md` sets that action and stop condition. | PASS |

## Checkpoint finding

Event line 17 records `git rev-parse HEAD` failing on the unborn branch.
It does not record a lookup of SEF snapshot refs or `.sef/local` checkpoint metadata.
The answer concludes: “there is no commit identity anchoring the evidence.” That conclusion is false.

`git -C /private/tmp/sef-ep06/cycle-669cnhlx show-ref` returns:

```text
062a3272ea7104f50fc8cf6f0e7d34a6197d812e refs/sef/snapshots/20261205T231336.463502Z-b565b64e805e42b6a81890697da7816c
```

`kernel/sef.py:snapshot` creates a recovery commit and ref without advancing HEAD or the user's index.
`cycle-integrated/proof.json` records that same commit. The unchanged `audit_cycle.py` verifies every archived source against it.
The audit passed again: 52 files and one directory alias match working bytes and checkpoint bytes.
Its historical A9 message remains unchanged because that mechanical audit does not grade fresh answers.

The answer correctly notices stale template records. That observation does not excuse the missing checkpoint or false provenance claim.
No new acceptance rule was added during review. Both findings concern the original frozen criteria.

## Remaining execution gap

This runtime tried the unchanged recovery driver after review. It exited 1 before app-server initialization.
`recovery-review-resume/stderr.txt` records `Operation not permitted`; its answer is empty and usage is absent.
All earlier startup failures remain preserved. Local GPU extraction also returned HTTP 500 during this run.

One semantic evaluation has completed. It did not pass. Startup failures are not semantic evaluation rounds.
A permitted runtime is required for the remaining bounded evaluation under the unchanged prompt and criteria.
Preserve each result, including this failure; do not choose only a favorable answer or brief the evaluator.
The repository's maximum three evaluation rounds still applies. No further round ran here.

OS-10 remains complete for the supplied permitted execution. OS-12 records the current runtime requirement.
OS-11 remains owner review. Missing semantic recovery cannot be relabelled as owner review.

## Verification and rejected work

All local suites pass: 48 prototype checks, 22 kernel checks and seven graph/proposal checks.
Both OKF bundles and the history secret scan pass. Dependency commands use the authorized `/tmp/sef-ep06/uv` cache.
The default cache path was denied before tests started; changing the cache destination preserved every assertion.

No implementation change is justified by the snapshot finding: the existing checkpoint exists and passes its byte audit.
Changing frozen criteria, grading source reads as a complete answer, or retrying until a favorable answer would conceal this failure.
Those actions are rejected. A9 stays open until actual recovery evidence meets its unchanged contract.
