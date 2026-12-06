# EP-09 frozen contract

Implement source-backed execution inspection and discrepancy detection through public sef commands.
The accepted P9 scope also requires a recurring failure to become a check that catches a later occurrence.

## Acceptance

1. Ingest unchanged command receipts before deriving observed graph relationships. Preserve statuses, source bytes and identities.
2. Show intended steps, static implementation references and observed events through sef flow and sef drift.
3. Report failed launches as mismatches despite the implementing module existing. Report the corrected launch as matching this mechanical contract.
4. Keep absent events unknown and changed source identities stale. Refuse conflicting ingestion identities; identical ingestion is idempotent.
5. Reject a VERIFIED traceability row referencing a mismatching, unknown or stale observed run through sef check.
6. Derive the check from documented repeated startup failures. Preserve their outputs and the corrected contrast.
7. Observe later real use if it occurs during authorized work. Otherwise queue that remaining outcome under D-026.
8. Preserve original tests, sources, earlier evidence and the protected launcher. Deliver the verified branch and one PR.

## Frozen evidence and authority

cases.json freezes the two real EP-06 startup failures and successful permitted launch.
Both failures have exit 1 and answer_present false. Their stderr records app-server initialization permission failures.
The permitted launch has exit 0 and answer_present true. Its semantic answer was not fully correct.
recover.py explicitly classifies completion using process exit and answer presence. recovery-launch.json adopts only that mechanical expectation.
The contract does not reopen A9 or infer semantic success from a successful provider process.
The historical receipts lack implementation hashes. Static presence at ingestion cannot establish historical executed code identity.

## Admitted implementation

kernel/observed.py owns receipt validation, immutable ingestion, comparison and the lesson-derived traceability check.
kernel/graph.py adds those records to its existing derivative. kernel/sef.py registers the public commands and check integration.
Original receipts and contract copies live in .sef/observations inside the selected repository.
Observed edges connect receipt events to declared workflow steps. Static implementation links remain declared.
No telemetry service, provider execution, new runner or automatic knowledge promotion is admitted.
Use scratch repositories for ingestion and tamper contrasts. Rollback removes only the isolated scratch repository.
