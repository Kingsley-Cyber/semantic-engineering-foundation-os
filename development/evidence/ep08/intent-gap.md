# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-08-audit-upgrade.md
**Revision:** codex/EP-08, supplied D-045 changes preserved
**Audited at:** 2026-12-06

## Intent Contract

Deliver contract.md's frozen audit, reviewed migration, preservation and undo outcomes.
D-026 reserves external application and scheduling for the owner. D-045 resolves the version assertion conflict.

## Actual Runtime

sef dispatches audit to baseline.audit.run and upgrade to baseline.upgrade.dispatch.
Audit reads registry paths, existing identity observations, structural checks and package registry responses.
Prepare reconstructs the recorded legacy template, invokes Copier 9.19.1 on scratch, and persists a hashed review bundle.
Apply checks source identities, snapshots the project, changes reviewed paths and publishes answers after checks.
Undo verifies affected identities against the snapshot and restores only migration paths.
The captured language source passes its 24 unchanged native tests before and after migration. Undo restores its prior file identities.
The live paths still lack adoption metadata. OS-7, OS-18 and OS-19 remain open.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-audit | Registry audit | Public read-only reports | entrypoint: sef audit; wiring: baseline.audit.run; outcome: fleet-audit.json and weekly-audit.json; verification:PASS tools.test_audit_cli | WORKING | Actual missing adoption remains visible | registry.toml | Retain the verified public inspection path | tools.test_audit_cli |
| REQ-upgrade | Reviewed applied migration | Copier update, preserved local bytes | entrypoint: sef upgrade prepare/apply; wiring: baseline.upgrade; outcome: existing/commands.json and proof.json; verification:PASS public tests and native before/after suites | WORKING | Scratch mechanics proven | Legacy bridge and D-045 | None for exercised transition | verify_receipts.py |
| REQ-undo | Restore old baseline | Prior version and bytes restored | entrypoint: sef upgrade undo; wiring: baseline.upgrade.undo; outcome: existing/upgrade/application.json and restored identities; verification:PASS public tests and captured undo | WORKING | Unrelated work survives; affected edits refuse undo | Snapshot and applied bundle | Retain the verified snapshot restoration path | verify_receipts.py |
| REQ-live | Existing repository application | Guarded preparation and live result | Existing captured prerequisite and live-upgrade bundle prepared; actual live adoption absent | BLOCKED | Live A5 unproven | Owner external writes, OS-7 | Execute OS-18 guarded procedure | OWNER_PROCEDURE.md |
| REQ-weekly | Weekly scheduled audit | Invocation and installed schedule | baseline/weekly-audit.sh ran; weekly-audit.json reports both missing adopters; scheduler absent | PARTIAL | Invocation proven; periodic execution unobserved | Owner scheduler installation | Execute OS-19 | OWNER_PROCEDURE.md |

## Directory Contract

baseline owns rendering, audit and migration. kernel owns CLI registration and shared check/snapshot mechanisms.
Do not add a migration engine or another installed-version authority. Copier owns template merge mechanics.
Tests traverse sef. Evidence belongs under development/evidence/ep08; generated architecture views remain compiler-owned.

## Remediation Order

In-repository implementation and captured preparation are verified. No further runtime change is needed for this transition.
The owner reviews OS-7 and the captured baseline prerequisite, applies OS-18, and installs OS-19's weekly invocation.
Each procedure includes guarded undo. A subsequent source change requires recapture and a fresh review.

## Verification Record

The ExecPlan's original suites pass: 48 prototype, 24 original kernel/recovery, and seven graph/proposal tests.
The complete kernel suite includes four new public tests, totaling 28. All three OKF bundles pass.
Language's original 24 native tests pass before and after migration. Its live source identities remain unchanged.
verify_receipts.py verifies archived commands, template hashes, retained files, actual undo and the unchanged original test contract.
EV-ep08-audit-upgrade records receipt integrity and exercised mechanics. It does not establish independent acceptance.
Round-1 public migration and captured migration failures remain archived. Corrections changed implementation, not assertions or criteria.

## Residual Unknowns

OS-18 retains live A5 application after OS-7 and the guarded baseline prerequisite. OS-19 retains installed weekly scheduling.
Windows behavior remains untested. CI must establish Linux behavior on the delivered commit.
Only 1.0.0 to 1.1.0 is admitted. Later transitions require their actual historical templates and migration contract.
A9 remains partial under D-042. No recovery rerun or owner knowledge promotion occurred.
