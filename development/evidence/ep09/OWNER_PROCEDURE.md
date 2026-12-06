# Observe later real use

OS-20 remains open. Historical replay proves the detector, but cannot prove later natural use.
Do not rerun EP-06 recovery. D-042 does not authorize another semantic recovery evaluation.

Use a later, separately authorized workflow that already produces command receipts and raw execution output.
Preserve its real argv, exit, answer_present and original status. Preserve the accompanying output without changing any receipt field.
The launch contract applies only to codex exec process completion and answer presence. It cannot grade semantic correctness.

1. Select the adopted project and its existing receipt from that real execution.
2. Copy the reviewed contract into the project. Set its authority and implementation paths to actual project files.
3. Import the receipt, inspect the comparison, and reference its run in the mapped traceability table.
4. Retain command outputs and source identities. Review whether the failure occurred after the check entered real use.

From the SEF checkout, replace the project and receipt paths with those actual paths:

```sh
project=/absolute/path/to/adopted/project
receipt=evidence/later-launch/receipt.json
./sef observe later-launch --repo "$project" --contract contracts/launch.json --receipt "$receipt"
./sef flow later-launch --repo "$project" > /tmp/later-launch-flow.json
./sef drift later-launch --repo "$project" > /tmp/later-launch-drift.json
./sef check --repo "$project" > /tmp/later-launch-check.txt
```

Use a distinct run ID for every real execution. Repeated identical imports do not alter the archive.
The mapped traceability table must declare `Observed runs` with `later-launch` for the governed requirement.
A failed launch must return a mismatch. A VERIFIED claim referencing it must make `sef check` exit nonzero.
An IMPLEMENTED row can retain that failure while the outcome remains unproven.
A matching process proves only the reviewed mechanical contract. Record semantic acceptance separately.
Do not manufacture a failure, alter a success receipt, or change the contract to fit an observed result.

Review the raw output, comparison, check exit and deployment chronology before closing OS-20.
If no later natural failure occurs, keep that acceptance open. There is no admitted observation deadline.

Undo: preserve the receipt archive. Revert only the reviewed traceability and contract changes through the project's normal review process.
Do not remove failed execution history to restore a VERIFIED label. No host configuration or provider change is required here.
