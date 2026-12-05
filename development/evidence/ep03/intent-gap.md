# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-03-baseline-v1.md
**Revision:** d689add plus EP-04 handoff and recorded delivery CI
**Audited at:** 2026-12-05T21:21:22.581715+00:00

## Intent Contract

Create baseline 1.0.0 through Copier and the public `sef init` command.
Preserve existing roles, owner files, overrides and recovery behavior.
Generate selected modules, shared skills and OpenSpec change guidance.
Exercise initialization and fresh recovery through both real hosts.
Deliver verified commits and one PR. Queue genuine owner actions under D-026.
D-027 permits one test setup-line correction. Every assertion and all other test lines remain immutable.
The language repository remains read-only. Full host acceptance remains blocked; D-026 allows the verified in-repo handoff.

## Actual Runtime

`sef` calls `kernel.sef.main`, which dispatches initialization to `kernel.sef.init`.
The inherited handler wrote a minimal manifest and state file, preserving existing state and competing continuity systems.
`resume` reads the mapped next action. `check` validates structural sections and role paths.
The current `init` calls `baseline.render.generate`, which stages files through Copier 9.19.1.
EV-ep03-approved-compatibility passes all 22 kernel, baseline and replay checks after D-027.
The public tests exercise actual Copier generation and CLI recovery, including owner-file preservation.
Copier and OpenSpec remain isolated dependencies; no global installation occurred.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-301 | Copier baseline and selected modules | Public initialization creates required files | entrypoint: `sef init`; wiring: `kernel.sef.init` calls `baseline.render.generate`; outcome: real scratch foundation and selected modules; verification:PASS `tools.test_baseline` | WORKING | Generation works within tested scope | D-019 | None for generated-file behavior | Public CLI contract tests |
| REQ-302 | Preserve mappings and owner files | Repeat init preserves bytes; original recovery assertions pass | entrypoint: `sef init`, `sef check`, `sef resume`; wiring: `kernel.sef` and `baseline.render.generate`; outcome: preserved owner bytes and valid mapped manifest; verification:PASS EV-ep03-approved-compatibility, all 22 checks | WORKING | Capture validation now reaches every original assertion | REQ-301; D-027 | None for exercised compatibility | Original and new CLI tests |
| REQ-303 | Governance, universal skills and OpenSpec delivery | Generated procedures use shared authority; real change cycle succeeds | entrypoint: `sef init` and OpenSpec 2.3.0 CLI; wiring: Copier content and OpenSpec spec-driven rules; outcome: generated governance and skills plus archived scratch specification; verification:PASS EV-ep03-state-order and EV-ep03-openspec-cycle | WORKING | Content and CLI integration proven; host use remains REQ-304 | REQ-301 | None for this deliverable | Baseline contract tests and strict OpenSpec validation |
| REQ-304 | Both-host initialization and fresh explanation | Real host output and generated files agree | P3 Claude returned Not logged in; authenticated Codex tools failed with sandbox exit 71; neither created a manifest; EV-ep03-host-outcomes exit 1 | BLOCKED | Both-host acceptance and fresh explanations remain unproven | REQ-303; OS-5 | Run documented isolated scenarios from a normal terminal with login | Host transcripts, generated projects and fresh-answer comparison |
| REQ-305 | Verified delivery and next plan | Fresh evidence, branch PR, observed CI, EP-04 | entrypoint: PR #4 and `development.codex_build.active_plan`; wiring: branch CI and ExecPlan frontmatter; outcome: d689add passes implementation jobs and EP-04 is sole active plan; verification:PASS EV-ep03-implementation-ci and EV-ep03-handoff | WORKING | D-026 handoff is proven; owner acceptance remains separate | REQ-301 through REQ-303; D-026 queues REQ-304 | None for the in-repo handoff | GitHub CI and launcher active-plan inspection |

## Directory Contract

`baseline/` owns Copier source and pins. `kernel/sef.py` retains public initialization and recovery ownership.
`skills/` owns universal procedures; generated projects receive versioned copies under `.agents/skills/`.
`.claude/skills` points to that same project directory.
`foundation.toml` owns project roles, modules and overrides. Generated metadata records the authored baseline version.
OpenSpec owns change records. The existing graph recorder owns evidence.
`install.py`, live homes and the protected launcher remain unchanged.
Only D-027's approved test setup line changed; assertions and all other test lines remain identical.

## Remediation Order

1. D-027's one-line correction passes all 22 kernel, baseline and replay checks.
2. Final prototype validation passes all 48 checks; both OKF bundles and graph validation pass.
3. Delivered implementation CI passes; EP-04 is active under D-026. OS-5 remains open.

## Verification Record

Baseline graph check: exit 0; zero errors, warnings or stale generated files; thirteen historical evidence records are stale.
Original Python 3.9 suite: exit 0; 48 tests including evidence replay.
Python 3.11 kernel suite: exit 0; 16 tests.
Both OKF checks: exit 0. Gitleaks: exit 0; no leaks.
Copier 9.19.1 `run_copy` rendered a real local template: exit 0.
OpenSpec 2.3.0 `init --tools none --scope project --profile core --no-animation` created its schema configuration: exit 0.
Node v26.13.1 satisfies OpenSpec's published requirement, Node 22.20.0 or newer.
Draft `tools.test_baseline`: exit 0; five public contract tests pass through real Copier.
Draft original kernel suite: exit 1; duplicate TOML traceability key and stale initialization cause two failures.
EV-ep03-state-order: exit 0; nine original hook and baseline tests pass after the new-state ordering repair.
EV-ep03-current-compatibility: exit 1; 22 tests run, 21 pass; only the duplicate-key capture setup fails.
EV-ep03-openspec-cycle: exit 0; strict validation passes after actual scratch implementation and archive.
OpenSpec outputs and exact specimen bytes are archived in openspec-workflow.json and openspec-artifacts.json.
EV-ep03-host-outcomes: exit 1; no host-generated manifests exist after the recorded attempts.
Codex init returned process exit 0 on retry but reported tool failure; it did not initialize a project.
Historical runs left all tests unchanged. D-027 now authorizes the single setup correction; every assertion stays identical.
EV-ep03-approved-compatibility: exit 0; all 22 kernel, baseline and replay checks pass.
CI installs pinned Copier and includes the existing baseline tests.
The inherited CI kernel job failed because Copier and uv were absent; original CI commands remain intact.

Delivery CI 47505057629: both prototype jobs and baseline step pass; kernel fails only the capture setup.
The inherited owner-acceptance job fails separately. EV-ep03-ci retains exit 1.

EV-ep03-prototype-final: exit 0; all 48 prototype checks pass after D-027.
EV-ep03-implementation-ci: exit 0; all implementation jobs pass; 335 current behavior subjects match d689add.
EV-ep03-approved-ci: exit 1; the separate owner-acceptance job flags D-022 and D-024 through D-027.
EV-ep03-handoff: exit 0; the launcher selects only EP-04, EP-03 is done, and OS-5 remains open.
The BLOCKED verdict concerns full host acceptance. D-026 authorizes the completed in-repo phase and next-plan handoff.

## Residual Unknowns

OS-4 is resolved by D-027 and EV-ep03-approved-compatibility. Every assertion remains immutable.
OS-5 preserves real-host initialization and fresh explanation. Claude needs login; Codex requires a working non-nested sandbox.
The actual attempts and tool errors are archived with hashes in host-provenance.json.
The OpenSpec specimen is an authored CLI integration exercise, not independent product or host proof.
Windows execution remains untested. This run does not claim Windows acceptance.
