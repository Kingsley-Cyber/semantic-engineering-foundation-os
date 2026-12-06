# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-08-audit-upgrade.md
**Revision:** codex/EP-08, supplied D-045 changes preserved
**Audited at:** 2026-12-06

## Intent Contract

Deliver contract.md's frozen audit, reviewed migration, preservation and undo outcomes.
D-026 reserves external application and scheduling for the owner. D-045 resolves the version assertion conflict.

## Actual Runtime

sef calls kernel.sef.main. init calls baseline.render.generate, which invokes Copier run_copy.
The generated answers omit a Git template revision. Copier run_update requires one and a clean destination.
Snapshot and structural checks already operate through kernel.sef. No audit or upgrade dispatch exists before this change.
Search: rg 'add_parser|audit|upgrade' kernel/sef.py baseline/render.py skills/baseline-upgrade/SKILL.md.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-audit | Registry audit | Public read-only reports | No dispatch in kernel/sef.py | MISSING | Rot remains invisible | Registry paths | Add inspection using existing check and freshness | Public audit cases |
| REQ-upgrade | Reviewed applied migration | Copier update, preserved local bytes | run_copy only; legacy provenance missing | MISSING | A5 unproven | D-045 and Copier bridge | Prepare in scratch, guard and apply reviewed paths | Public migration cases |
| REQ-undo | Restore old baseline | Prior version and bytes restored | snapshot exists; no upgrade undo | PARTIAL | Recovery unproven | Applied bundle and snapshot | Restore only unchanged migration paths | Public undo cases |
| REQ-live | Existing repository application | Guarded preparation and live result | OS-7 adoption remains unobserved | BLOCKED | Live A5 unproven | Owner external writes | Capture and prepare; queue exact commands | Owner procedure |
| REQ-weekly | Weekly scheduled audit | Invocation and installed schedule | No audit command or scheduler | MISSING | Periodic checks absent | Audit implementation | Exercise invocation; queue installation | Recorded invocation and owner procedure |

## Directory Contract

baseline owns rendering, audit and migration. kernel owns CLI registration and shared check/snapshot mechanisms.
Do not add a migration engine or another installed-version authority. Copier owns template merge mechanics.
Tests traverse sef. Evidence belongs under development/evidence/ep08; generated architecture views remain compiler-owned.

## Remediation Order

1. Apply D-045 and freeze source/test identities. Verify baseline tests before changing the version.
2. Wire registry audit and prove read-only results.
3. Bridge missing legacy provenance; prepare, apply and undo through Copier and existing kernel mechanisms.
4. Prepare captured existing-repository migration, owner scheduling and delivery. Preserve live gaps.

## Verification Record

Baseline commands are the ExecPlan frontmatter commands. baseline-prototype.log: 48 pass; baseline-kernel.log: 24 pass.
baseline-graph.log: seven pass. tools/sef_graph.py check exits zero, with 68 historical stale evidence records.
The full original test/source/launcher hashes are originals.json. supplied-decision.txt preserves D-045 verbatim.
Inventory ran through the intent-gap skill script; output: /tmp/sef-ep08-inventory.json.

## Residual Unknowns

Read-only inspection must establish current live adoption. External scheduling and application require owner execution.
No scratch fixture can prove live A5 or independent review. A9 remains partial under D-042.
