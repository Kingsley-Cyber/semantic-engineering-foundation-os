# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-09-observed-learning.md
**Revision:** b7521f4; verified implementation with delivery records added
**Audited at:** 2026-12-06

## Intent Contract

contract.md freezes the full P9 outcome, boundaries and evidence. A9 remains partial under D-042.
The full acceptance verdict awaits later real-use evidence. D-026 permits delivery while OS-20 preserves that gap.

## Actual Runtime

sef dispatches graph commands to kernel.graph.dispatch and structural checks to kernel.sef.check.
Index builds one SQLite derivative from authored records and CRG static extraction.
kernel.sef.main registers observed.dispatch; observe archives bytes before flow compares receipt outcomes.
The graph adapter adds source-backed observed edges to the existing SQLite derivative.
kernel.sef.check calls observed.check_runs for VERIFIED rows with an Observed runs column.
Each referenced run must match its archived contract; mismatch, unknown, stale and invalid inputs fail.
EP-06 recover.py persists raw provider output and records exit and answer presence before returning its process classification.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-events | Immutable observed ingestion | Public import and graph edges | entrypoint: sef observe; wiring: observed.ingest to graph.index; outcome: immutable archive and observed edges; verification:PASS tools.test_observed_cli | WORKING | Receipts retain source bytes and failures | Frozen receipt contract | Closed by the receipt adapter | Public ingestion/rebuild contrasts |
| REQ-drift | Three-view mismatch and matching contrast | Public queries retain failures and uncertainty | entrypoint: sef flow/drift; wiring: observed.dispatch to flow; outcome: two real failures mismatch and permitted launch matches; verification:PASS tools.test_observed_cli | WORKING | Static presence stays separate from execution | Receipt ingestion | Closed by explicit mechanical comparison | Archived launch cases |
| REQ-learning | Failure-derived enforced check | Failure record, draft lesson and public check | entrypoint: sef check; wiring: observed.check_runs to flow; outcome: both actual failures reject VERIFIED, permitted launch passes; verification:PASS tools.test_observed_check and verify_replay.py | WORKING | A12 mechanical contrast proven | Drift comparison | Closed by explicit Observed runs enforcement | Public sef check contrast |
| REQ-later | Later real failure caught | Natural later execution detected | Historical replay only; OS-20 records the real-use procedure | UNKNOWN | Full P9 remains open | Real use over time | Observe authorized use or queue owner procedure | Later raw receipts and check exit |

## Directory Contract

kernel owns CLI, receipt adapter and graph derivation. Observations preserve original source bytes within the target repository.
knowledge/_drafts owns the unpromoted lesson. development/FAILURES.md records its actual causes and occurrences.
tools/test_observed_cli.py and tools/test_observed_check.py exercise public commands. Existing tests and earlier evidence remain immutable.

## Remediation Order

All local gates pass after the two provenance corrections. Draft PR #10 delivers the branch.
Push and PR implementation CI pass for b7521f4; verify_ci.py binds current runtime and proof paths.
OS-20 stays open after delivery; no new phase or provider run is admitted.
The owner-acceptance job retains inherited decision-review failures; its raw log is archived.
Each slice uses public verifiers. Scratch observations can be removed without changing historical evidence or live projects.

## Verification Record

Baseline suites pass: 48 prototype, 28 kernel and seven graph/proposal tests. All three OKF bundles pass.
Graph check passes with 71 historical stale evidence records. Logs remain under /tmp/sef-ep09/baseline-*.log.
Public observation tests pass, including original-byte preservation, idempotence, conflicts, unknown, stale, and graph rebuilds.
The graph registry initially lacked OP-flow; its admitted operation record now resolves the documentation reference.
The first evidence recorder invocation omitted env; recorder-invocation-failure.log retains that startup failure.
Source identities remain unchanged according to integrity.py.
The post-review suites pass: 48 prototype, 28 kernel, seven graph/proposal and eight observation tests.
All three OKF bundles and gitleaks pass. verify_gates.py binds results to current runtime and original test identities.
verify_replay.py audits retained public commands. The original CI workflow remains byte-identical to the admission revision.
The report initially used invalid remediation and verdict labels. It now keeps the full acceptance verdict open for later-use evidence.

## Residual Unknowns

Later natural recurrence and live deployment remain unobserved under OS-20. Follow OWNER_PROCEDURE.md during authorized real use.
Windows execution remains unobserved. Replay cannot close any of these gaps. A9 remains partial under D-042.
