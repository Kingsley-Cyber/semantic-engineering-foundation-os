# Builder review

The exercised audit, migration and undo contract passes. Live application and installed scheduling remain open.
Local-model output supplied review leads; it did not verify the implementation. This review is builder-only.

## Source and result checks

Public tests exercise real Copier, Git, source drift, an override conflict, a merge rejection and actual guarded undo.
Captured language retains its native 24 passes and every unrelated file identity across application and undo.
Original source/test hashes and the exact D-045 exception pass integrity.py.
verify_receipts.py checks actual command exits, current template identities, retained bytes and the unapplied live bundle.

## Local-model leads

- The claimed unconditional restoration report is incorrect. If a restoration write raises, execution never reaches restored_before_bytes=True.
  The persisted receipt remains applying. No successful restoration is reported by that path.
- Automatic recovery after process termination exceeds this plan's exercised apply/undo boundary. The snapshot and applying receipt remain available.
  OWNER_PROCEDURE.md states manual reconciliation for interruption. No crash-recovery success is claimed.
- New-file absence is checked before application through image(target)==before, whose value is null for new paths.
  Snapshot metadata and source identities preserve that observation. The proposed extra check assumes tampered bundles or concurrent unobserved writes.

No extra recovery service, transaction journal or speculative concurrency mechanism passes this plan's deletion test.
The existing snapshot and guarded restoration remain the shared mechanisms.

## Remaining limits

Only the recorded 1.0.0 to 1.1.0 transition is supported. The bridge requires the historical template in a full Git checkout.
The source still lacks permanent Copier Git-template tags. Scratch bridge tags remain receipt provenance, not fabricated persistent source refs.
Live language needs OS-7 and the reviewed baseline prerequisite before OS-18. URCP remains unadopted.
Windows execution and scheduler installation remain unobserved. A9 remains partial under D-042.
