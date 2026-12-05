# Codebase Intent Gap Analysis

**Verdict:** BLOCKED
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-03-baseline-v1.md
**Revision:** 9a906c3 plus recorded OpenSpec and host outcomes
**Audited at:** 2026-12-05T09:34:54Z

## Intent Contract

Create baseline 1.0.0 through Copier and the public `sef init` command.
Preserve existing roles, owner files, overrides and recovery behavior.
Generate selected modules, shared skills and OpenSpec change guidance.
Exercise initialization and fresh recovery through both real hosts.
Deliver verified commits and one PR. Queue genuine owner actions under D-026.
Original tests remain immutable. The language repository remains read-only.

## Actual Runtime

`sef` calls `kernel.sef.main`, which dispatches initialization to `kernel.sef.init`.
The inherited handler wrote a minimal manifest and state file, preserving existing state and competing continuity systems.
`resume` reads the mapped next action. `check` validates structural sections and role paths.
The draft `init` now calls `baseline.render.generate`, which stages files through Copier 9.19.1.
Five new public tests pass. The freshness repair passes all nine hook and baseline tests; capture compatibility remains blocked.
Copier and OpenSpec remain isolated dependencies; no global installation occurred.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-301 | Copier baseline and selected modules | Public initialization creates required files | entrypoint: `sef init`; wiring: `kernel.sef.init` calls `baseline.render.generate`; outcome: real scratch foundation and selected modules; verification:PASS `tools.test_baseline` | WORKING | Generation works within tested scope | D-019 | None for generated-file behavior | Public CLI contract tests |
| REQ-302 | Preserve mappings and owner files | Repeat init preserves bytes; original recovery tests pass | EV-ep03-state-order passes all nine hook and baseline tests; the original capture test still conflicts with the traceability mapping | BLOCKED | Compatibility contract is unmet | REQ-301 | Resolve OS-4 without changing any assertion | Original and new CLI tests |
| REQ-303 | Governance, universal skills and OpenSpec delivery | Generated procedures use shared authority; real change cycle succeeds | entrypoint: `sef init` and OpenSpec 2.3.0 CLI; wiring: Copier content and OpenSpec spec-driven rules; outcome: generated governance and skills plus archived scratch specification; verification:PASS EV-ep03-state-order and EV-ep03-openspec-cycle | WORKING | Content and CLI integration proven; host use remains REQ-304 | REQ-301 | None for this deliverable | Baseline contract tests and strict OpenSpec validation |
| REQ-304 | Both-host initialization and fresh explanation | Real host output and generated files agree | P3 Claude returned Not logged in; authenticated Codex tools failed with sandbox exit 71; neither created a manifest; EV-ep03-host-outcomes exit 1 | BLOCKED | Both-host acceptance and fresh explanations remain unproven | REQ-303; OS-5 | Run documented isolated scenarios from a normal terminal with login | Host transcripts, generated projects and fresh-answer comparison |
| REQ-305 | Verified delivery and next plan | Fresh evidence, branch PR, observed CI, EP-04 | Draft PR #4 delivers b7d5491; CI 47505057629 passes both prototype jobs and baseline step; kernel fails on OS-4 | PARTIAL | Delivery can retain failure but cannot activate EP-04 | REQ-301 through REQ-304 | Resolve OS-4 before claiming compatibility or activating EP-04 | GitHub CI and active-plan inspection |

## Directory Contract

`baseline/` owns Copier source and pins. `kernel/sef.py` retains public initialization and recovery ownership.
`skills/` owns universal procedures; generated projects receive versioned copies under `.agents/skills/`.
`.claude/skills` points to that same project directory.
`foundation.toml` owns project roles, modules and overrides. Generated metadata records the authored baseline version.
OpenSpec owns change records. The existing graph recorder owns evidence.
`install.py`, live homes, existing tests and the protected launcher remain unchanged.

## Remediation Order

1. Await the OS-4 decision for the original capture setup. No tests changed.
2. New state now follows generated content; EV-ep03-state-order proves the repair and preservation.
3. OpenSpec cycle is proven. OS-5 retains authentication and sandbox boundaries for both-host acceptance.
4. Delivery and failed CI are recorded. Resolve OS-4 before compatibility acceptance or EP-04 activation.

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
No original test or assertion changed. CI now installs pinned Copier and adds the existing baseline tests.
The inherited CI kernel job failed because Copier and uv were absent; original CI commands remain intact.

Delivery CI 47505057629: both prototype jobs and baseline step pass; kernel fails only the capture setup.
The inherited owner-acceptance job fails separately. EV-ep03-ci retains exit 1.

## Residual Unknowns

OS-4 requires explicit owner approval before the original capture setup can change. Every assertion remains immutable.
OS-5 preserves real-host initialization and fresh explanation. Claude needs login; Codex requires a working non-nested sandbox.
The actual attempts and tool errors are archived with hashes in host-provenance.json.
The OpenSpec specimen is an authored CLI integration exercise, not independent product or host proof.
Windows execution remains untested. This run does not claim Windows acceptance.
