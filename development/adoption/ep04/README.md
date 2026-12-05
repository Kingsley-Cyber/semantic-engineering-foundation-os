---
x-documents: [W-adopt, C-adapters, C-kernel]
---
# EP-04 continuity adoption

These packages preserve existing authority and prepare reversible continuity adoption for language and URCP.
Live application and useful fresh-language recovery remain owner actions under D-026.
See OWNER_PROCEDURE.md for exact apply, verification, fresh-session and undo commands.

## Captured sources and changes

| Repository | Source identity | Captured content | Authority |
|---|---|---|---|
| language | Unborn main; no HEAD | 488 working files, including untracked sources and tests | Existing governance and CHECKLIST |
| URCP | b645ea51df71890a073395e09b036bb9094b4454 | 162 working files, including dirty ignore files and checkpoint | .control/control-plane.yaml, Beads task routing and harness proof |

Each source manifest records hashes, modes, sizes, status and exclusions.
Neither live source repository was modified. No external source tree is vendored into this repository.
URCP's ignored environments and indexes are excluded. Its actual source has no .beads database.
Its retained checkpoint has null task and next action. The patch does not invent missing task facts.

Each patch changes only foundation.toml, .gitignore, AGENTS.md and the existing state document.
Language keeps context/SESSION_STATE.md; URCP keeps LIVE-IMPLEMENTATION.md.
Every original state heading remains required. New Next action sections expose existing recovery and authorization boundaries.
Language's current state already records D069; the added section restates that correction for deterministic resume.
URCP commands use its required Python 3.12. Language uses Python 3.11.
No runtime, test, baseline workflow, installed hook or task database enters either patch.

## Proof

`prove_adoption.py` exercises the public apply/check/undo CLI and public SEF check/resume/checkpoint commands.
It rejects changed source bytes before patching and compares every unaffected captured file.
It verifies snapshot contents, HEAD, index and branches, then reverses the patch and compares original bytes.
The native suite runs before and after adoption at the same scratch path and with the same environment.
Native tests can mutate scratch state; the before tree is retained and fresh captured bytes feed the after run.
The gate compares test IDs, outcomes, exits and failure reasons. It also confirms original test input hashes.
Complete commands and outputs are in `*-proof.json` and `*-comparison-*-native.json`.

Language's unchanged suite passes 24 executions, representing 20 distinct methods with inherited repetition.
URCP's original suite reports 194 passes and three failures under this environment.
URCP preserves those exact test IDs, outcomes and failure reasons after adoption.

URCP's failures are retained under D-028 and OS-6:

1. The actual source checkout lacks the Beads database required by test_remaining_work_is_in_beads.
2. The sandbox cannot store mise trust required by test_mise_tasks_documented_and_executable.
3. Installed graft reports AVAILABLE where test_status_json_reports_provider_states expects UNAVAILABLE.

No provider is hidden, and no original test or assertion is changed.
The shared verifier's URCP interpreter setup changed under D-030; every assertion stayed unchanged.
The failed macOS scratch-location receipt and failed Python 3.11 URCP receipt remain beside the successful proofs.

To reproduce in fresh scratch storage from unchanged live source bytes:

```sh
env TMPDIR=/tmp python3 development/adoption/ep04/prove_adoption.py language
env TMPDIR=/tmp python3 development/adoption/ep04/prove_adoption.py urcp
```

These commands run the actual native suites. Retain their outputs and do not bypass source guards.
The proof receipts contain the exact generated scratch paths and local snapshot references.
`adoption.py prepare` can recreate a scratch copy only while its live source still matches the recorded manifest.

## Remaining boundaries

BEADS_BOUNDARY.md and beads-trial.json record an authored open/claim/close trial with auto-push disabled and no remote.
That trial does not establish parallel-agent value or convert a task closure into accepted product evidence.
OS-7 covers live application. OS-8 covers the explicit evaluation extension and actual language recovery judgment.
Language forbids a fourth recovery evaluation without that extension. This run did not perform one.
The separate host failures from EP-03 remain recorded; no failed initialization or summary counts as useful recovery.
`intent-gap.md` keeps the live recovery requirement blocked even when the in-repo ExecPlan is delivered.
