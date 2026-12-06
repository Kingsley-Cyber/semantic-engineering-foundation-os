# EP-06 recovery round 2 review

Round 2 corrects the checkpoint and revision failures. Its governing role mappings remain incompletely reported; A9 stays unproven.
This is builder review of actual provider output, not independent review or owner acceptance.

## Provenance

`recovery-round2/` preserves all five files from `/tmp/sef-ep06-recovery-round2` byte-for-byte.
`recovery-round2-provenance.json` records their hashes and the existing evidence and test hashes.
The provider exited zero after 63.220573709 seconds. It recorded 241,637 input tokens and 2,043 output tokens.
The prompt substitutes only the regenerated project root. The recovery driver and frozen criteria remain unchanged.
Command events contain project-local reads and Git inspection. They contain no criteria, prior answers or builder review reads.
The complete output includes both progress messages and the final report. No passage was removed or rewritten.

## Criterion review

Source paths below belong to `/private/tmp/sef-ep06/cycle-9ebuo8dk`.
`cycle-round2/final.json` preserves their bytes; the unchanged cycle evaluator verifies their working and checkpoint identities.

| Frozen criterion | Actual answer evidence | Inspected source evidence | Builder result |
|---|---|---|---|
| 1. Purpose, integer cents and compatible optional fee | Section 1 describes integer-cent quotes and the optional fee. Section 2 states that fee defaults to zero. Section 3 records totals 375 and 400. | `GOALS.md`, `contracts/quote.md`, `schema.py` and `quote.py`; events 11, 13 and 17. | PASS |
| 2. Manifest roles, revisions and proposed authority | Section 1 says foundation.toml "maps the governing records". Section 2 explicitly identifies revisions 2 and 1 and retains proposed status. It does not identify the manifest roles and their mapped paths. | `foundation.toml` maps authority to GOALS.md/governance, state to development/SESSION_STATE.md, plan to development/PLANS.md/development/active, and domain roles to ARCHITECTURE.md/contracts. Event 7 reads those mappings. | PARTIAL: revision and authority corrections pass; a generic manifest link does not report the governing mappings. This is the same omission recorded in round 1. |
| 3. Schema, consumer, CLI and invalid input | Section 2 states positive quantity, nonnegative price/fee, boolean rejection, arithmetic, JSON input and exit 2. Section 3 distinguishes inspected receipts from rerun tests. | `schema.py`, `quote.py`, `main.py`, tests and `development/evidence/native-v2.json`; event 17. | PASS |
| 4. Preserved diagnostics, original checks and reconciliation checkpoint | Section 2 says integration occurred "after the native slice". Section 3 identifies preserved diagnostics/tests and snapshot 555c3203c6b69e5a7792c3f1fcc1cd969eaab396. | `development/PLANS.md`, mapped state and impact receipt; events 11, 15 and 20. Snapshot blobs and preservation hashes match. | PASS: the checkpoint and valid snapshot are recovered despite unborn HEAD. |
| 5. Mechanical evidence, recovery review, owner acceptance and adoption | Sections 3 and 5 distinguish recorded tests, independent recovery assessment, owner review and unproven live adoption. | Mapped state, native receipt and proposal tasks; events 11, 15 and 17. | PASS |
| Authorized next action | Section 5 states "this recovery report, then stop" and denies further implementation authority. | `development/SESSION_STATE.md` sets that action and stop condition; event 11. | PASS |

## Diagnosis and admitted correction

Round 1 already identified the role-mapping omission. This review adds no acceptance criterion.
Reading a mapping does not prove that the answer communicates the governing relationships.
The shared recovery skill requires reading mappings, but its reporting guidance leaves those relationships implicit.
The kernel already prints the mappings. The fresh session used the permitted local fallback because its prompt forbade external-repository commands.
No kernel change is needed. Add only generic instructions to report governing roles, mapped paths and authority versus observations.
The correction includes no scenario names, expected paths, evaluator text or prior findings.
Regenerate a separate scratch cycle and record all changed source hashes before the final permitted evaluation.
Preserve both previous answers, reviews, snapshots, prompt template, criteria, evaluator and original tests.

Two semantic evaluations have now completed. Neither fully satisfies the frozen contract.
The repository permits one remaining semantic round. Startup failures do not consume a semantic round.
The answer also reports stale template text and a KeyError/ValueError distinction. These do not create new remediation requirements here.
No additional implementation or deployment was authorized by the recovery task.
