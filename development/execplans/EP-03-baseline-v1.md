---
id: EP-03
phase: P3
objective: "Initialize new projects through a versioned Copier foundation, with shared governance, role mapping and recovery"
state: done
requirements: [REQ-durable-state-on-disk, REQ-host-independent-authority, REQ-evidence-verified-completion]
authority: [D-010, D-011, D-015, D-016, D-017, D-018, D-019, D-022, D-026, D-027]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "EP-04 is active for the next bounded launcher run; OS-5 retains real-host acceptance"
x-documents: [C-baseline, K-foundation, K-session-state]
---

# EP-03: Baseline v1.0.0

This living plan follows `development/PLANS.md` and `development/CODEX_BUILD.md`.

## Purpose / Big Picture

A new project receives one foundation through either host. Its files explain authority, work, evidence and the next action.
Use Copier for the template and OpenSpec for changes, as D-019 requires.
The product's domain intelligence stays separate from its development harness.

## Progress

- [x] 2026-12-05T21:21:55Z: D-027 repair passes all 22 compatibility and 48 prototype checks; OKF and report validation pass.
- [x] 2026-12-05T09:11:18Z: Created codex/EP-03 from 811d4a5; inspected contracts and exercised Copier/OpenSpec interfaces.
- [x] 2026-12-05T09:28:17Z: Built the Copier baseline; public scratch initialization and `sef check` pass. Full compatibility awaits OS-4.
- [x] 2026-12-05T09:28:17Z: Fixed new-state ordering; all nine original hook and baseline checks pass (EV-ep03-state-order).
- [x] 2026-12-05T09:34:03Z: Governance and universal skills pass the five baseline contracts for mapping, modules and preservation.
- [x] 2026-12-05T09:34:03Z: OpenSpec created, validated and archived an authored scratch change; the implemented command matched its manifest.
- [x] 2026-12-05T09:34:03Z: Attempted both real hosts; archived actual authentication and sandbox failures under OS-5.
- [ ] Complete both-host initialization and fresh explanation under OS-5; those results remain unproven.
- [x] 2026-12-05T21:20:55Z: Applied D-027 to the single setup line; all 22 kernel, baseline and replay checks pass.
- [x] 2026-12-05T09:37:43Z: Pushed b7d5491 to draft PR #4; preserved failed compatibility and host evidence; queued OS-5.
- [x] 2026-12-05T09:37:43Z: Observed PR CI 47505057629; prototype and baseline checks pass; kernel and inherited owner-acceptance fail.
- [x] 2026-12-05T21:25:46Z: Delivered implementation CI passes; activated EP-04 under D-026. OS-5 remains unproven.

## Surprises & Discoveries

2026-12-05: D-027 resolves the earlier OS-4 authorization conflict.
Before: the setup unconditionally appended `traceability = ["development/TRACEABILITY.md"]` to the manifest.
After: the same append runs only when parsed `[roles]` lacks `traceability`.
The single line uses Python 3.11's `tomllib` through `__import__` to preserve every other test line.
Reason: the default baseline already supplies that role; duplicate TOML prevented the original assertions from executing.
A byte comparison confirms exactly one setup line changed and every assertion remains identical.
The resume baseline reproduced that sole kernel failure; all 48 prototype checks and both OKF bundles passed.
Graph check and gitleaks passed. Local GPU reading failed twice with HTTP 500; direct inspection supplied the required context.

2026-12-05: Resumed the reactivated plan and preserved its inherited edits. OS-4 remains unapproved.
All 48 original prototype checks, both OKF bundles and the graph baseline pass.
The unchanged kernel baseline reproduced both recorded failures before the repair.
New state now follows generated files, ignore rules, skill linking and manifest creation. Existing state remains untouched.
EV-ep03-state-order records nine passing hook and baseline checks after that repair.
The inherited CI kernel job lacked Copier and uv. CI now installs pinned Copier before its unchanged kernel command.
A separate baseline command runs its five existing checks; no original evaluation command changed.
A failed final state write removes the new manifest so initialization can retry.

2026-12-05: Five new public baseline tests pass. The original kernel suite fails two tests after default initialization changed.
`test_missing_sections_and_false_verified_rows_fail` appends a traceability key to the manifest's roles table.
The complete default baseline already maps traceability. The append creates invalid duplicate-key TOML before traceability assertions run.
The old test assumes EP-02's minimal initializer. No test or assertion was changed.
Changing TOML table order merely to redirect that appended key would conceal the conflict; that shortcut is rejected.
`test_trivial_explanation_and_stale_nudge` also fails: generated files written after state make initialization appear stale.
That second failure was an implementation defect. The new-state ordering repair now passes its unchanged original test.
The current test-integrity instruction blocks the conflicting test change without explicit owner approval.
The reactivated plan permits the independent repair and validation work recorded below.
It overrides D-024's narrower permission for tests authored during an ExecPlan.

The local GPU extracted the plan and drafted skill procedures. Final wrappers discard unsupported paths and domain-specific assumptions.
Its first language-contract extraction exceeded its output limit; a shorter extraction completed and decisive source passages were checked.

EP-02 supplies root `sef`, deterministic mechanics in `kernel/sef.py`, and isolated host registration through `sef hooks`.
Its minimal `init` preserves existing state and does not implement Copier.
Its new-state sections are structural. `sef check` does not establish semantic correctness.
Codex recovery works through real hooks. Nested sandboxing blocked a direct host shell read during EP-02.
Claude model acceptance required isolated login; OS-3 retains that boundary. Attempt authorized P3 checks before declaring a new blocker.
OS-2 remains the owner's live installation action. It does not block scratch implementation under D-026.

## Decision Log

- Decision: the owner approved OS-4 (D-027, "Yes, approve"). Change only the setup line of
  `test_missing_sections_and_false_verified_rows_fail`: append `traceability = [...]` only when `[roles]` has no
  `traceability` key. Keep every assertion and every other line. Record before, after and reason under Surprises &
  Discoveries. Then run all gates, mark EP-03 `done`, and hand off to EP-04 (P4) under D-026.
  Date/Author: 2026-12-05, assistant recording the owner's D-027.

- Decision: `test_trivial_explanation_and_stale_nudge` fails because of an implementation bug, not the test.
  `baseline/render.py` copies the staged files in sorted order, so `development/SESSION_STATE.md` is written before
  14 other generated files (`foundation.toml`, `.gitignore`, `governance/*`, `openspec/*`, ...). A fresh project then
  reports "state is behind 18" instead of 3. Fix the code: write the state file last, so a fresh `sef init` is not
  behind. Do not change the test.
- Decision: `test_missing_sections_and_false_verified_rows_fail` (EP-02) appends `traceability = [...]` to
  `foundation.toml`; `sef init` now maps `traceability` already, so the append duplicates a `[roles]` key. Changing
  that test's setup needs the owner's word (D-024): it is queued as OS-4 in `development/OWNER_STEPS.md`. Do not
  reshape the manifest, the role order or the defaults to make the old append work: that would pass the test by
  accident. If OS-4 shows the owner's approval, change only the setup line (append the key only when `[roles]` has
  no `traceability`) and keep every assertion. Otherwise finish everything else, then stop with only OS-4 open.
  Date/Author: 2026-12-05, assistant under D-024 and D-026.

D-019 chooses one repository, `foundation.toml`, Copier and OpenSpec changes with SEF impact analysis.
D-011 requires Python 3.11+ through uv for new tools. Keep the prototype's Python 3.9 checks intact.
Proposed implementation: `baseline/` owns the Copier source; the existing `sef init` owns the public initialization path.
Avoid a competing manifest, state authority, installer or evidence recorder.
Keep existing repositories' role names and files. Require explicit choices when authorities conflict.
No unrequested limit, tool version or acceptance threshold is presumed here. Record measured or authoritative values before using them.

## Outcomes & Retrospective

D-027 resolves OS-4. Only the approved setup line changed; every assertion and every other test line stays identical.
EV-ep03-approved-compatibility records all 22 kernel, baseline and replay checks passing.
The prior failed compatibility record remains available as historical evidence.
EP-03 is done under D-026; EP-04 is the sole active plan for the next bounded launcher run.
All 48 prototype checks and both OKF bundles pass. Graph validation and secret scanning pass.
Commit d689add passes every implementation job on push and PR.
EV-ep03-implementation-ci confirms 335 behavior subjects match the tested commit.
EV-ep03-approved-ci retains exit 1 for the separate owner-acceptance job, which flags D-022 and D-024 through D-027.
PR #4 contains this delivery; OS-1 preserves the owner review and merge step.

OpenSpec 2.3.0 completed an authored scratch change, implementation check, archive and strict specification validation.
This proves CLI integration. Both-host initialization and fresh explanation remain unproven under OS-5.
Claude needs login. Authenticated Codex tools failed with sandbox exit 71; neither host created a manifest.
D-026 preserves those owner outcomes without blocking the next in-repo phase.

No live homes, protected launcher, Git hooks or Git configuration changed.

## Context and Orientation

Read `PLAN.md` sections 5.2, 5.3, 5.4 and 9. They define universal skills, baseline files, distribution and P3 acceptance.
Read accepted decisions in `development/DECISIONS.md`; proposed architecture does not replace owner authority.
Read `architecture/10-continuity-distribution-governance.md` and `kernel/README.md` for continuity boundaries.
Existing skills live under `skills/`; reuse an applicable procedure instead of copying competing authority.
`install.py` owns the inventoried live-harness links. Preserve that contract and its original tests.

The baseline includes short AGENTS.md, CLAUDE.md importing it, README, GOALS, ARCHITECTURE and foundation.toml.
Governance includes acceptance criteria, reward-hacking rules, checklist and authority.
Development includes state, plans, decisions, traceability, failures, blockers and evidence locations.
Create directories only when adopted content uses them. Knowledge modules use the repository's OKF contracts.
Repository skills use Agent Skills format, with the host compatibility links defined in PLAN section 5.3.
Manifest metadata records baseline version, adopted modules, overrides and role mappings.

## Plan of Work

Inspect installed Copier and OpenSpec first. Read their current official contracts before choosing supported commands.
Pin only versions exercised by the build. Store dependencies in their owning implementation, with reproducible execution commands.
Trace `sef init` from CLI to files before changing it. Preserve EP-02's recovery, snapshot and mapping behavior.

Build the smallest complete Copier path that creates the specified baseline and passes `sef check`.
Make template authority explicit. Repeated initialization must not replace owner files or invent decisions.
Connect optional governance, development harness, knowledge engineering and verification modules to actual generated content.
Include OpenSpec under its accepted change-system contract. Do not implement P5's graph or P8's upgrade rollout early.

Generalize only domain-independent governance. The `language` repository stays unchanged.
Inspect relevant source contracts read-only when available; record unavailable sources as explicit gaps.
Author the universal skills required by PLAN section 5.2, using existing skills where they already satisfy those responsibilities.
Validate skill structure and prove their public initialization workflow through actual generated projects.

Exercise Claude Code and Codex in isolated configuration with: `Initialize this project using my foundation`.
Give each host foundation instructions and access to the CLI, without placing expected answers in test prompts.
Inspect resulting files, run `sef check`, and start a fresh session to explain authority, modules and the next action.
Judge those explanations against generated files and intended project purpose. Schema validity alone cannot prove understanding.
If authentication or nested sandboxing prevents a scenario, retain the exact failure and queue its owner action under D-026.
Continue all independent in-repo work. Do not substitute mocked host calls for acceptance evidence.

## Concrete Steps

Observed interfaces: Copier 9.19.1 `run_copy` rendered a local template through Python 3.11.
OpenSpec 2.3.0 initialized scratch files with `init --tools none --scope project --profile core --no-animation`.
Use `UV_CACHE_DIR=/tmp/sef-ep03-uv uv run --python 3.11 --with copier==9.19.1` for isolated Copier execution.
Use `npm --cache /tmp/sef-ep03-npm exec --yes --package @fission-ai/openspec@2.3.0 -- openspec` for OpenSpec.
Keep OpenSpec HOME and XDG_CONFIG_HOME in scratch storage; disable telemetry with `OPENSPEC_TELEMETRY=0`.
OpenSpec requires Node >=22.20.0; this host runs v26.13.1.
Official interfaces: https://copier.readthedocs.io/en/stable/reference/main/ and https://github.com/Fission-AI/OpenSpec .
Baseline validation passed: 48 original checks, 16 kernel checks, both OKF bundles, graph check and gitleaks.
The gap report is `development/evidence/ep03/intent-gap.md`.
The language contracts are at `/Users/king/Documents/ChatGPT/language`; inspect them read-only.

Start from the current checkout and preserve inherited work:

    git status --short --branch
    git switch -c codex/EP-03
    python3 tools/sef_graph.py check

Run every existing verification command listed in frontmatter before editing.
Record the installed tool versions and actual Copier/OpenSpec commands in this section before using them.
Initialize new scratch repositories under permitted scratch storage. Exercise the public `sef init` path from both hosts.
Run root `sef check --repo <scratch-project>` and `sef resume --repo <scratch-project>` against each output.
Add contract tests for new public behavior without changing existing tests or evaluation assertions.

Record each slice with `tools/sef_graph.py evidence run`; inspect its child's recorded exit code.
Update this plan and SESSION_STATE, compile, check and commit each verified slice on `codex/EP-03`.
Run gitleaks before pushing that branch. Use `gh` to open one PR targeting `main` and observe CI.

## Validation and Acceptance

A generated project contains the baseline files and selected modules required by PLAN section 5.3.
Its single manifest records version 1.0.0, actual adopted modules, overrides and existing role mappings.
Copier performs generation through its real executable API. OpenSpec files follow the pinned, exercised interface.
`sef check` passes. `sef resume` identifies the recorded authorized next action and its source.
Repeated initialization preserves owner data and explicit overrides. Conflicting authority fails with an actionable error.
Governance contains source authority and the immutable-test rule; no generated skill weakens them.
Both real hosts initialize from the requested prompt. A fresh agent explains the generated repository correctly.
Keep authentication-bound or owner-judged acceptance visibly open; D-026 does not convert it into passing evidence.
Original checks, new contract checks, OKF validation, graph checks, secret scanning and delivered-revision CI must pass.
The inherited owner-acceptance CI flag remains separate from implementation checks.

## Idempotence and Recovery

Use the current HEAD as the branch parent. Never reset prior commits, rewrite sources, or change protected Git configuration.
Keep test projects, host configuration and dependency caches inside permitted scratch storage.
Do not apply changes to live homes or adopted repositories. Queue those actions with commands, proof and undo.
After interruption, use passing evidence whose subjects are unchanged and resume the first unchecked Progress item.
Stop after two failed attempts at the same step. Report specification conflicts without editing tests.

## Artifacts and Notes

Keep generated-project evidence, pinned versions, host events, explanation comparisons and source hashes with recorded commands.
Use local GPU extraction for bulk inventories, then verify decisive findings against source or runtime output.
No tool-presence claim counts as integration proof. No template count counts as semantic understanding.
After delivery, mark this plan done under D-026, author EP-04 for P4 adoption and mark only EP-04 active.
Leave EP-04 execution to the next bounded launcher run.

## Interfaces and Dependencies

`baseline/` owns template source. `foundation.toml` remains the project authority for roles and adopted baseline metadata.
Root `sef` and `kernel/sef.py` retain their existing command contract; add only necessary Copier integration.
Copier owns generation. OpenSpec owns change records. The graph evidence recorder remains the only evidence writer.
Existing installer and hook paths keep their behavior. No live registration is part of this automated run.
