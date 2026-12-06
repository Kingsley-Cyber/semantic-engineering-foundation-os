# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-09-observed-learning.md
**Revision:** 0f9c71994ec59505bd17259742e726874559732b; admission records added
**Audited at:** 2026-12-06

## Intent Contract

contract.md freezes the full P9 outcome, boundaries and evidence. A9 remains partial under D-042.

## Actual Runtime

sef dispatches graph commands to kernel.graph.dispatch and structural checks to kernel.sef.check.
Index builds one SQLite derivative from authored records and CRG static extraction.
kernel.sef.main registers observed.dispatch; observe archives bytes before flow compares receipt outcomes.
The graph adapter adds source-backed observed edges to the existing SQLite derivative.
check validates file references but does not compare VERIFIED rows with actual command receipts.
EP-06 recover.py persists raw provider output and records exit and answer presence before returning its process classification.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-events | Immutable observed ingestion | Public import and graph edges | entrypoint: sef observe; wiring: observed.ingest to graph.index; outcome: immutable archive and observed edges; verification:PASS tools.test_observed_cli | WORKING | Receipts retain source bytes and failures | Frozen receipt contract | Closed by the receipt adapter | Public ingestion/rebuild contrasts |
| REQ-drift | Three-view mismatch and matching contrast | Public queries retain failures and uncertainty | entrypoint: sef flow/drift; wiring: observed.dispatch to flow; outcome: two real failures mismatch and permitted launch matches; verification:PASS tools.test_observed_cli | WORKING | Static presence stays separate from execution | Receipt ingestion | Closed by explicit mechanical comparison | Archived launch cases |
| REQ-learning | Failure-derived enforced check | FAILED record, draft lesson and public check | kernel.sef.check validates only evidence presence | MISSING | False VERIFIED claim can pass | Drift comparison | Check explicit Observed run references | Public sef check contrast |
| REQ-later | Later real failure caught | Natural later execution detected | No new occurrence observed | UNKNOWN | Full P9 remains open | Real use over time | Observe authorized use or queue owner procedure | Later raw receipts and check exit |

## Directory Contract

kernel owns CLI, receipt adapter and graph derivation. Observations preserve original source bytes within the target repository.
knowledge/_drafts owns the unpromoted lesson. development/FAILURES.md records its actual causes and occurrences.
tools/test_observed_cli.py will exercise public commands. Existing tests and earlier evidence remain immutable.

## Remediation Order

Freeze sources and expectations, then ingest/query, then enforce the lesson-derived check, then deliver with honest limits.
Each slice uses public verifiers. Scratch observations can be removed without changing historical evidence or live projects.

## Verification Record

Baseline suites pass: 48 prototype, 28 kernel and seven graph/proposal tests. All three OKF bundles pass.
Graph check passes with 71 historical stale evidence records. Logs remain under /tmp/sef-ep09/baseline-*.log.
Public observation tests pass, including original-byte preservation, idempotence, conflicts, unknown, stale, and graph rebuilds.
The graph registry initially lacked OP-flow; its admitted operation record now resolves the documentation reference.
The first evidence recorder invocation omitted env; recorder-invocation-failure.log retains that startup failure.
Source identities remain unchanged according to integrity.py.

## Residual Unknowns

Later natural recurrence, live deployment and Windows execution remain unobserved. Do not manufacture these observations.
