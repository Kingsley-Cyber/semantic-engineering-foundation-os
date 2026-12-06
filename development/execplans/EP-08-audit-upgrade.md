---
id: EP-08
phase: P8
x-documents: [W-upgrade, OP-upgrade, OP-audit]
objective: "Audit registered repositories and apply a reviewed baseline 1.1.0 upgrade while preserving local overrides"
state: done
requirements: [REQ-baseline-versioning-upgrades, REQ-staleness-detection-audit, REQ-evidence-verified-completion]
authority: [D-013, D-015, D-016, D-017, D-018, D-019, D-026, D-028, D-042, D-045]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay tools.test_recovery_surface
  - uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_graph_cli tools.test_graph_alias tools.test_change_cli
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - python3 scripts/validate_okf.py knowledge
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "EP-09 is active for the next bounded run; OS-18 and OS-19 retain live outcomes"
---

# EP-08: Audit and upgrade

P8 must deliver a working audit and reviewed upgrade. A prepared diff alone cannot prove applied migration.
EP-07's implementation CI passed and its handoff activated this plan. Execute it in the next bounded run.

## Purpose / Big Picture

Implement PLAN section 5.4 and P8: registry.toml, weekly sef audit --all, baseline-upgrade and baseline version 1.1.0.
Prove A5 with an applied upgrade and preserved local overrides through the public command.
Use the existing Copier boundary and one installed-version authority. Keep project role mappings and module choices intact.
Live application outside this repository remains an owner step under D-026. Report it separately from scratch proof.

## Progress

- [x] 2026-12-06 UTC: Inspected provenance and live adoption; froze contract.md and original identities. D-045 correction passes.
- [x] 2026-12-06 UTC: Public audit proves identity drift, missing paths, check failures and read-only inspection. Weekly invocation ran.
- [x] 2026-12-06 UTC: Public migration/undo tests pass. Captured language retains 24 passing native tests and exact undo identities.
- [x] 2026-12-06 UTC: Delivered PR #9; every implementation job passes on push and PR. OS-18/19 retain live outcomes; P9 is active.

## Surprises & Discoveries

2026-12-06: Public migration round 1 failed on the local README override and replayed manifest edits.
Round 2 preserves existing overridden and mapped paths through explicit Copier exclusions; all three public migration tests pass.
The captured language continuity patch has no Copier metadata. Its missing-provenance failure remains recorded.
A separate guarded prerequisite materializes the continuity-core baseline on the captured project; OS-7 remains required live.
The first captured migration exposed duplicate TOML tables during Copier replay.
The implementation now excludes foundation.toml from Copier and removes only its duplicate installed version under D-045.
Every other manifest byte stays unchanged. No test assertion or acceptance criterion changed during these corrections.

2026-12-06: D-045 resolves the prior preflight conflict. The authorized assertion now compares Copier answers with BASELINE_VERSION.
It also rejects foundation.version. Every other original test line stays unchanged.
The template removes that duplicate version, as PLAN 5.4 requires. Original hashes are recorded in evidence/ep08/originals.json.
Copier 9.19.1 requires Git template provenance and a clean destination; legacy answers omit the revision.
D-046 admits the explicit compatibility bridge and frozen acceptance in evidence/ep08/contract.md.

2026-12-06: Preflight found a specification conflict before implementation.
tools/test_baseline.py:39 requires generated foundation.version to equal 1.0.0.
This plan requires baseline 1.1.0 and Copier answers as the sole installed-version authority.
PLAN section 5.4 explicitly forbids a second template version in foundation.toml.
The original assertion cannot validate that contract unchanged. D-028 permits setup changes, but requires unchanged assertions.
The user's test-integrity rule requires stopping and requesting explicit instructions. No test or implementation was changed.

EP-07 retrieved upgrade guidance and applied it while writing this plan; application.md records the exact passages and consequences.
The current baseline is 1.0.0. baseline/render.py invokes Copier run_copy and preserves existing files during initialization.
kernel/sef.py currently registers no audit or upgrade command. The baseline-upgrade skill explicitly prepares only.
EP-04 prepared adoption patches for language and URCP. OS-7 retains live application; do not assume either repository adopted them.
A9 remains partial under D-042. P8 does not authorize another recovery evaluation.

## Decision Log

- Decision (owner, D-045, "Yes to both"): replace only `self.assertEqual(doc["foundation"]["version"], "1.0.0")`
  in `tools/test_baseline.py`. New checks: `.copier-answers.yml` records the version read from
  `baseline/BASELINE_VERSION` (not a hardcoded literal), and `foundation.toml` has no `version` key under
  `[foundation]`. Reason: `PLAN.md` §5.4 keeps one source of truth in Copier's answers. Keep every other line. Record
  before, after and reason under Surprises & Discoveries. From now on, apply `AGENTS.md` cases 5 and 6 and do not stop
  for the owner. Date/Author: 2026-12-06, assistant recording D-045.

D-019 selected Copier. Reuse its update machinery before proposing any alternative migration engine.
D-026 queues external application and scheduler installation; it does not prove either outcome happened.
Use the retrieved cards as proposed guidance, with PLAN and accepted decisions controlling conflicts.
Freeze any implementation-specific CLI interface and acceptance fixtures before evaluating it; record choices as assistant decisions.
No arbitrary staleness threshold, retry count, quota or performance target is admitted.

## Outcomes & Retrospective

In-repository audit, migration, preservation and undo are verified. Live A5 and installed scheduling remain open under D-026.
D-045's exact version-test replacement resolves the earlier preflight conflict. Every other original test line remains unchanged.
The suites pass: 48 prototype, 28 kernel/public audit-upgrade tests, and seven graph/proposal tests.
Language's captured native suite passes all 24 tests before and after migration. Public undo restores the prior file identities.
The separate prerequisite and live-upgrade bundles are reviewable and source-guarded. OS-7 remains required before OS-18.
OS-19 records weekly installation and undo. Direct weekly invocation reports the actual missing live adoption.
Failed Copier preflight, public round 1 and captured round 1 remain archived. No failed result is relabelled as success.
The local model summarized governing constraints; targeted source reads confirmed the applicable decisions.
A9 remains partial under D-042. Earlier owner outcomes remain open. No live project or host configuration changed.
Commit 65f0602 passes every implementation job on push 47595073908 and PR 47595077415.
The separate owner-acceptance job flags D-022, D-024 through D-028, D-042 and supplied D-045.
verify_ci.py binds 109 implementation and proof subjects to that tested commit. No accepted row was authored.
Draft PR #9: https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/pull/9 .
EP-08 is done under D-026. EP-09 is active for the next bounded run; remain on codex/EP-08 for this handoff.
The final checkpoint records delivery and planning only. Its own CI remains visible in PR #9.

## Context and Orientation

Read AGENTS.md, SESSION_STATE.md, PLAN sections 5.4, 5.12, 9 and A5, and development/CODEX_BUILD.md.
Read baseline/BASELINE_VERSION, baseline/copier.yml, baseline/render.py, kernel/sef.py and skills/baseline-upgrade/SKILL.md.
Inspect .copier-answers.yml generation and foundation.toml mappings in baseline/template before choosing the migration interface.
Read development/adoption/ep04/OWNER_PROCEDURE.md, its captured inventories and OS-7.
Read knowledge/_drafts/baseline-upgrades.md and traceability-and-truth.md with their original sources and current implementation.
The cards remain drafts; owner promotion is separate. Preserve EP-07's frozen corpus and receipts as historical evidence.

## Plan of Work

Create codex/EP-08 from current HEAD. Run unchanged baseline gates and inventory the actual runtime.
Inspect existing adoption state read-only. Select an applicable repository and preserve its current source identities before preparing changes.
Map every required outcome to its owner, public entrypoint, durable result and verifier in an intent-gap report.

Implement registry.toml as the repository list, without creating another authority for project state or installed versions.
Implement sef audit --all to inspect registered repositories and report stale state, failed checks and old baseline versions.
Expose missing repositories, missing adoption metadata and command failures explicitly. Audit must not mutate registered project content.
Use existing freshness contracts. Report age without inventing a stale cutoff when no policy defines one.
PLAN section 5.12 also calls for upstream-version information; inspect pinned tool contracts and report unavailable lookups honestly.
Prepare the weekly invocation and its platform-specific installation and undo. Exercise its command now; queue external scheduling for the owner.

Implement sef upgrade through Copier's supported update path. First verify the pinned Copier API and persisted template provenance locally.
If v1 answers cannot drive an update, preserve that failure and implement the smallest explicit compatibility bridge.
Keep one installed-version authority in Copier answers; foundation.toml continues to own roles, modules and overrides.
Bump baseline/BASELINE_VERSION to 1.1.0 with the minimum useful baseline change needed to expose the implemented upgrade workflow.
Classify each proposed path as safe, needs review or conflicting with an override. Include exact reasons and source hashes.
Make the prepared change reviewable. Preserve local edits, mapped authority, adopted modules, override paths and unrelated untracked files.
Take sef snapshot before authorized application and run sef check afterward. Report application failures without marking the target upgraded.
Exercise source-drift refusal, an override conflict and actual undo through the public path.
Use no forced overwrite or silently resolved conflict. Retain each unsuccessful attempt.

Run an actual 1.0.0-to-1.1.0 migration on an adopted scratch repository with meaningful local customizations.
Also prepare the migration against a captured existing repository so the live application is concrete and source-guarded.
If live adoption remains absent, preserve OS-7 as a prerequisite; do not silently substitute a new project for that owner outcome.
Record applied file identities, retained overrides, version ownership, command exits and post-application behavioral results.
An authored case proves its exercised mechanics. It does not prove live application or independent owner acceptance.
Queue exact live apply, verification and undo commands under OWNER_STEPS.md; never write outside authorized roots.

## Concrete Steps

From the checkout, after activation:

    git status --short --branch
    git switch -c codex/EP-08
    python3 tools/sef_graph.py check

Use /tmp/sef-ep08 for scratch repositories and UV_CACHE_DIR=/tmp/sef-ep08/uv for dependency commands.
Run every frontmatter gate unchanged. Add only tests needed for the admitted public audit and upgrade behavior.
Capture exact audit and migration commands, input hashes, output, errors and receipts under development/evidence/ep08.
Record evidence with tools/sef_graph.py evidence run; inspect each child exit instead of trusting the recorder exit.
Update Progress and SESSION_STATE at verified boundaries. Compile, check and commit each verified slice.
Run gitleaks before pushing only codex/EP-08; open one PR against main and inspect its implementation CI.

## Validation and Acceptance

sef audit --all reports each registered repository's actual state, checks and baseline version without modifying its project files.
The weekly invocation calls that public path; record observed invocation separately from owner-installed scheduling.
A public upgrade applies baseline 1.1.0 to an adopted scratch repository, with existing overrides and unrelated changes byte-identical.
The version changes only after successful application; reviewable conflicts and changed source inputs cannot cause silent overwrites.
The unchanged project checks retain their before/after results, and meaningful migrated behavior works through the public path.
Undo restores the prior baseline and preserves subsequent unrelated work or refuses a conflicting restore explicitly.
The prepared existing-repository migration includes exact live commands, prerequisite adoption, verification and undo.
A5's live outcome stays open until observed. D-026 permits the next in-repo phase after all executable work is proven.
All original tests and criteria remain unchanged; environment failures follow the D-028 before/after gate.

## Idempotence and Recovery

Preserve registry entries and source hashes. Repeated audit is read-only; repeated preparation cannot overwrite prior evidence.
Refuse stale migration inputs. Reuse existing snapshots and Copier merge behavior rather than introducing a parallel state store.
Record rollback limitations from actual execution. Do not claim recovery from only a saved path or return code.

## Artifacts and Notes

Keep the intent gap, frozen acceptance, registry/audit receipts, migration diff and preservation/undo proof under development/evidence/ep08.
Keep exact live and scheduling procedures in OWNER_STEPS.md or a linked procedure owned by this phase.
After executable acceptance and delivery pass, mark EP-08 done and activate a self-contained P9 observed-view and learning plan.
Leave P9 execution to its next bounded run. Preserve every earlier owner outcome and A9's partial result.

## Interfaces and Dependencies

kernel/sef.py owns public dispatch. baseline/ owns template/version and Copier integration; keep migration logic behind that boundary.
registry.toml lists projects. Existing project manifests and Copier answers retain their respective authority.
The baseline-upgrade skill teaches the implemented workflow; graph operation records describe its actual interface and side effects.
Existing evidence recording, snapshot and structural checks remain the shared mechanisms.
