---
id: EP-02
phase: P2
objective: "Recover repository work across compaction and fresh sessions through a deterministic continuity kernel on both hosts"
state: done
requirements: [REQ-durable-state-on-disk, REQ-host-independent-authority, REQ-evidence-verified-completion]
authority: [D-010, D-011, D-015, D-016, D-017, D-018, D-019, D-022, D-026]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability
  - uv run --python 3.11 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_evidence_replay
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "EP-03 is active; OS-3 preserves Claude owner acceptance"
x-documents: [C-kernel, K-foundation, K-session-state, CQ-kernel-no-precompact, REQ-durable-state-on-disk, REQ-host-independent-authority, REQ-evidence-verified-completion]
---

# EP-02: Kernel v0


This living plan follows `development/PLANS.md` and `development/CODEX_BUILD.md`.
Keep its progress, decisions, discoveries and outcomes synchronized with each verified commit.

## Purpose / Big Picture


A fresh agent must recover the authorized next action from repository files without previous chat.
Compaction must preserve that recovery path. Claude Code and Codex must use the same deterministic mechanics.

Build `sef resume` with a `preflight` alias, `init`, `checkpoint`, `check` and `snapshot`.
Prove the behavior on scratch repositories through the CLI, actual hooks and fresh host sessions.
The kernel does not call a model or run an autonomous agent loop.
Host sessions used for acceptance are consumers of the kernel, not part of its implementation.

## Progress


- [x] 2026-12-05T08:37:53+00:00: Created `codex/EP-02` from `206cc7e`; recorded baseline and observed host interfaces.
- [x] 2026-12-05T08:42:14.662042+00:00: Implemented manifest roles, safe initialization and CLI recovery; seven public CLI checks pass.
- [x] 2026-12-05T08:46:17.230393+00:00: Structural checks, capture and snapshots pass thirteen CLI/Git checks; replay detects changed exits.
- [x] 2026-12-05T08:56:02.902462+00:00: Connected both hosts; seventeen deterministic checks pass. Codex live scenarios pass; OS-3 preserves Claude authentication-bound acceptance.
- [x] 2026-12-05T09:03:23.303391+00:00: Delivered PR #3; push and PR implementation jobs pass. Preserved OS-3 and activated EP-03 under D-026.

## Surprises & Discoveries


At authoring, `kernel/hooks/` contains copied OKF hooks, not the proposed continuity kernel.
`install.py` exposes the inventoried harness through 56 bindings. EP-01 proves scratch installation and reversal.
OS-2 retains live installation and restoration as owner work; D-026 makes it unnecessary for this scratch implementation.

PLAN §5.1 marks Codex parity as inferred from binary strings.
That observation does not prove hook invocation, compaction or fresh-session recovery.
D-011 requires Python 3.11+ for new tools. Existing prototype and installer checks remain on Python 3.9 and 3.11.

## Decision Log


Proposed implementation: place the executable CLI at root `sef`, with mechanics in `kernel/sef.py`.
Use one shared dispatch path for CLI and hooks. Add per-host configuration only after verifying the installed host interface.
Keep copied OKF hook entrypoints and their behavior intact.
Rationale: P2 adds continuity without breaking EP-01's verified installation contract.
Date/Author: 2026-12-05, assistant; implementation choices remain proposed.

D-019 supplies the exact policy settings: block once after three changed files and retain twenty snapshot refs.
Use `foundation.toml` for role mappings. `sef resume` is canonical; `preflight` remains the requested alias.
Do not invent size limits, prompt counts, timeouts or evidence sampling counts.
If a necessary limit lacks authority, derive it from measured constraints and record its basis before implementation.

D-026 separates in-repo delivery from owner-only observations; it does not waive acceptance evidence.
Attempt all authorized scratch-host checks before recording a genuine external access boundary.
A missing implementation or unexecuted test is not an owner step.

## Outcomes & Retrospective


The continuity CLI and host adapters are implemented. The original 47 tests and 17 kernel checks pass.
Codex live Stop, compaction and fresh-session recovery pass. Claude live model acceptance remains open under OS-3.
Both OKF bundles pass. PR #3 is delivered. Push and PR implementation jobs pass; EP-03 is active under D-026.
Earlier slice evidence remains historical when later implementation changes invalidate its subjects.
The final kernel and regression records cover the delivered implementation. Windows remains untested.

## Context and Orientation


`PLAN.md` §5.1 defines the hooks, CLI and role mappings. §5.3 defines state and traceability fields.
`PLAN.md` §9 requires P2 acceptance scenarios (a) through (d).
`architecture/10-continuity-distribution-governance.md` requires recovery without relying on PreCompact.
`development/DECISIONS.md` contains the accepted decisions listed in frontmatter.

A role names a responsibility such as state, authority, plan, decisions, traceability, evidence, checklist or failures.
The project manifest maps roles to existing paths, so adoption does not create competing state files.
Default state is `development/SESSION_STATE.md`; the `language` example maps it to `context/SESSION_STATE.md`.

State records the owner task, authority, constraints, decisions, rationale, assumptions, completed work with evidence,
remaining gaps, current phase, next action and stop conditions. Recovery reports these records without judging prose quality.
Local captures belong in ignored `.sef/local/`; authoritative state stays in versioned role files.

The graph tool at `tools/sef_graph.py` compiles architecture and records verification evidence.
It does not currently implement the project continuity CLI. Reuse its public evidence workflow for this build.
Do not create another architecture graph or evidence authority inside the kernel.

## Plan of Work


First inspect current host versions, official hook documentation, local registrations and available isolated launch options.
Read only configuration needed to identify those interfaces. Do not print credentials or change live configuration.
Record exact event payloads, output schemas and supported registration paths from observed sources.
Resolve Python 3.11 through the existing `uv` tool without changing the prototype's supported Python versions.
Keep caches, generated host state and test projects inside permitted scratch storage.

The first slice creates a usable recovery path. Add `kernel/sef.py`, root `sef` and CLI tests in `tools/test_kernel.py`.
Read `foundation.toml` with `tomllib`, resolve mapped roles and print the recorded next action with source pointers.
Implement `init` so new scratch projects get the minimum manifest and state needed by this path.
Preserve existing content and map detected state instead of silently overwriting it.
If mappings conflict, report the paths and require an explicit mapping rather than selecting competing authority.
For URCP `.control/`, point to `harness handoff` and `harness checkpoint`.
Preserve claude-kr-kit logs, CPCS work logs/control.py and polymath CONTINUITY-REPORT as existing systems.
Do not implement P3's full Copier baseline in this slice.

The second slice adds `check`, `checkpoint` and `snapshot` to that same CLI.
`check` reports missing or empty required sections, nonexistent traceability targets, missing evidence for VERIFIED rows,
and a stale README tree when the adopted structure defines one. It evaluates structure, not semantic prose quality.
Use the registered role paths. Never accept a completion claim merely because it contains the word VERIFIED.
Retain the evidence-integrity behavior accepted in D-019; do not create a second evidence recorder or silently waive it.

Capture HEAD, changed paths, available user prompts and transcript location without synthesizing absent host data.
Persist capture metadata safely under `.sef/local/`, including the snapshot ref when creation succeeds.
Partial capture or snapshot failure must be reported; it cannot become a success record.

A snapshot uses a temporary Git index and a commit object under `refs/sef/snapshots/<stamp>`.
It includes tracked and untracked nonignored files, honors the authoritative large-file exclusion policy, and records exclusions.
Establish that policy from existing sources or measured technical constraints; do not invent a byte threshold.
Preserve the real index, HEAD, branches and worktree, including staged versus unstaged distinctions.
Retain the last twenty refs under D-019. Never push snapshot refs.
Prove restoration into a separate scratch worktree or directory, not by overwriting the source project.

The host slice adds continuity adapters and scratch registration to the existing hook layout.
SessionStart handles startup, resume, compact and clear with next action, state age, changed files and role pointers.
After compaction, it explicitly requests re-anchoring to those files.
Without a manifest, print one `sef init` suggestion and leave the repository unchanged.
Stop blocks once when at least three files changed since the last state write.
It asks for a state update or a one-line trivial-change explanation.
Honor `stop_hook_active`; persist enough change identity to avoid repeated blocking for the same changes.
A later distinct change set remains eligible for the same policy.
UserPromptSubmit emits a one-line nudge when state is behind.
PreCompact and SessionEnd capture through the same mechanics as `checkpoint`.
Recovery must also work when PreCompact never runs.

Exercise the installed host binaries using isolated configuration and scratch projects.
Retain real event logs and host outputs for the acceptance scenarios below.
Use direct JSON hook tests for deterministic edge cases, but distinguish them from host-generated events.
If isolation or credentials prevent a live scenario, record the failed command and exact boundary.
Queue only genuinely owner-only actions, with commands and undo, under D-026. Continue all independent checks.

Finally extend `.github/workflows/check.yml` without deleting or weakening its existing jobs or checks.
Run new Python 3.11 kernel checks alongside the retained Python 3.9/3.11 prototype checks.
Record actual platform evidence. Do not label untested Windows behavior compatible.
Update graph implementation links only for reachable code; compile generated outputs through the graph tool.

## Concrete Steps


Start from this repository root. If restarting, inspect the existing branch before creating it.

    git status --short --branch
    git switch -c codex/EP-02
    python3 tools/sef_graph.py check
    python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability

After the CLI slice exists, run these interfaces from a newly created scratch Git repository.
`<checkout>` means this repository's absolute path; `<scratch-project>` must be inside permitted scratch storage.

    <checkout>/sef init --repo <scratch-project>
    <checkout>/sef resume --repo <scratch-project>
    <checkout>/sef preflight --repo <scratch-project>
    <checkout>/sef check --repo <scratch-project>
    <checkout>/sef checkpoint --repo <scratch-project>
    <checkout>/sef snapshot --repo <scratch-project>

Expected observations: resume and preflight name the same recorded next action; check reports structural failures explicitly.
Checkpoint reports persisted capture and snapshot paths. Snapshot reports its ref and exclusions without changing the real index.
Document actual host launch and compaction commands here after verifying the installed host contracts.
Do not guess undocumented flags.

Run the new CLI tests with the accepted runtime:

    uv run --python 3.11 python -m unittest tools.test_kernel

Record each verified slice through `python3 tools/sef_graph.py evidence run` with all behavior-defining subjects.
Inspect the recorded child exit code; the recorder's successful exit does not prove the command passed.
Update this plan and SESSION_STATE, compile, check, and commit each verified slice.
Before pushing, run `gitleaks git --no-banner --redact .`; push only `codex/EP-02`, without `-u`.
Use `gh` to create one PR targeting `main` and observe its checks.

## Validation and Acceptance


Use the public CLI and actual filesystem state for initialization, alternate role mappings and repeat initialization.
Verify pre-existing files remain byte-identical unless the command explicitly owns their change.
Check missing required state, dangling traceability paths and unsupported VERIFIED claims through the CLI.
Verify snapshot contents and restoration, ignored-file exclusion, retention and unchanged HEAD, index, branches and source files.

Scenario (a): change at least three files after writing state, then reach Stop through a real host session.
Observe one block with a state-update request. Prove repeated Stop for the same changes does not loop.
Prove a state update or the documented trivial-change response clears that request.

Scenario (b): write a concrete next action, capture, force compaction and observe SessionStart re-anchor to that action.
Also start after a checkpoint without PreCompact; recovery must still work.
Scenario (c): start a separate session with no prior chat and ask for the next action.
The host must identify the on-disk action, with its source, without receiving the answer in the test prompt.
Scenario (d): repeat the same acceptance scenarios in Codex and preserve its actual hook and session output.

Passing unit tests alone cannot prove scenarios (a) through (d).
All original tests, new contract tests, both OKF bundles, graph checks and secret scans must pass.
Observe remote CI against the delivered source revision and preserve any separate owner-review flag.
If an owner-only acceptance check remains, keep it visibly open in OWNER_STEPS and the PR under D-026.

## Idempotence and Recovery


Create the branch from current HEAD; never reset or discard inherited changes.
After interruption, resume the first unchecked item and reuse passing evidence whose subjects remain unchanged.
Use scratch configuration for both hosts; never edit live `~/.claude`, `~/.codex`, `.git/hooks` or Git configuration.
Snapshot failure must leave the real index untouched and disclose any incomplete local metadata.
Initialization must detect previous output and preserve unrelated files on repetition.
Keep temporary test artifacts within the selected scratch root so rollback cannot remove live state.

Existing tests and evaluation files remain immutable without explicit user approval to change them.
On a specification conflict, report it; do not adjust assertions or implementation to conceal it.
Stop after two failed attempts at the same step, as the build contract requires.

## Artifacts and Notes


Keep commands, results, host versions, event traces, subject hashes and platform limits with their evidence records.
Store only the evidence needed to prove recovery; exclude credentials and unrelated conversation content.
Use local-GPU extraction for bulk documentation; verify its leads with exact source or runtime checks.
Do not label local-model suggestions independent acceptance proof.

After delivery, mark EP-02 done only under the evidence and owner-step rules above.
Write EP-03 for P3 Baseline v1.0.0, mark it active, and leave execution to the next bounded launcher run.

## Interfaces and Dependencies


The root `sef` entrypoint exposes the commands above. `kernel/sef.py` owns their shared deterministic implementation.
`main(argv=None)` returns a process exit code; host adapters call the same mechanics and translate only event schemas.
`foundation.toml` is the project role authority. `.sef/local/` holds local captures and gate state, not competing authority.
Git owns snapshot objects and refs. Keep filesystem and subprocess calls portable; invoke subprocesses with argument lists.

Use Python 3.11+ through `uv` under D-011 and stdlib `tomllib` for manifest parsing.
Host binaries are acceptance dependencies; they are not kernel runtime dependencies for ordinary CLI commands.
Preserve EP-01's inventory and copied validator behavior. Record any necessary new installation exposure without touching live homes.

Revision 2026-12-05: authored for the D-026 handoff from EP-01. Runtime work and real-host proofs remain unexecuted.

## Interface inspection, 2026-12-05

Codex CLI 0.157.1 and Claude Code 2.1.310 are installed. Their help lists isolated execution options.
Codex reads `$CODEX_HOME/hooks.json`; Claude accepts `--settings` and `--setting-sources`.
Existing live registrations were inspected by event name only. No credentials or live configuration changed.
Official contracts: https://learn.chatgpt.com/docs/hooks and https://code.claude.com/docs/en/hooks .
Both use stdin JSON with `cwd`, `hook_event_name`, `session_id` and `transcript_path`.
SessionStart returns `hookSpecificOutput.additionalContext`; Stop returns `decision: block` with `reason`.
Both expose `stop_hook_active`. Codex documents SessionStart `source: compact` after compaction.
These are documented interfaces, not real-host acceptance evidence.

The default uv cache is outside the writable roots. `UV_CACHE_DIR=/tmp/sef-ep02/uv-cache` resolves Python 3.11.15.
Graph baseline: zero errors, warnings or stale generated files; one inherited stale evidence record.
The inherited tests pass. The existing graph check does not replay evidence commands.
D-019 replay remains an implementation gap; the checking slice must close it without changing existing tests.

Contract: implement every listed CLI and hook behavior, then exercise scratch-host recovery and deliver one PR.
Acceptance includes real compaction and fresh-session observations; direct JSON tests cannot replace those observations.
Only genuine owner-only boundaries may remain queued under D-026.

CLI slice evidence: `EV-ep02-recovery` exercises actual subprocesses and scratch files.
Initialization preserves existing state, detects competing files, and retains existing journals and control systems.
The local-model test draft contained ineffective assertions and wrong paths; none entered the test suite.

Snapshot policy (assistant, implementation): use Git's existing `core.bigFileThreshold` classification.
Git documents a 512 MiB default: https://git-scm.com/docs/git-config#Documentation/git-config.txt-corebigFileThreshold .
This derives large-file exclusions from Git's technical contract; SEF adds no byte quota.
Snapshots record exclusions, preserve index bytes, and restore into a separate directory.

D-019 replay registers an explicit sample through `evidence run --replay`.
Every registered unittest command runs during graph check; no arbitrary sample count is used.
Registration rejects shell commands and non-unittest invocations. The original evidence recorder remains the only writer.
The replay canary changes external state, then observes check fail when the recorded exit changes.

`EV-ep02-capture` records thirteen passing tests, including original recovery tests.
The sparse-file exclusion, twenty-ref retention, unborn HEAD and incomplete-transcript cases passed.

Host slice observations, 2026-12-05:

- Codex 0.157.1 invoked SessionStart, UserPromptSubmit, Stop, PreCompact and SessionEnd.
- Three scratch edits caused one Stop block. The next Stop had `stop_hook_active: true` and did not block.
- Manual `/compact` completed. The subsequent SessionStart injected a newly written action and requested re-anchoring.
- The model named that action and its state-file source. The prompt did not contain the answer.
- A separate fresh session recovered after checkpointing without a PreCompact event in that session.
- Nested sandboxing prevented one direct host shell read. Hook filesystem reads and model recovery still succeeded.
- Claude 2.1.310 invoked startup, prompt and end hooks. Two isolated model attempts required login and exited 1.
- Existing OAuth metadata did not unblock the second attempt; bootstrap returned HTTP 401. OS-3 retains the missing model scenarios.

An initial scratch setup used unresolved `/tmp` paths and failed before registration. Corrected setup uses resolved paths.
The first hook test run caught initialization metadata counted as stale work.
Initialization now writes new state after its manifest and ignore entry. No existing state or test assertion changed.
The second run passed all seventeen checks.

Host evidence is under `development/evidence/ep02/`. Its checker validates archived observations, not a new live execution.
`kernel/README.md` gives CLI and registration instructions. Existing inventoried hooks and bindings remain intact.

Exact Codex launch: `CODEX_HOME=/tmp/sef-ep02/live/codex/config codex exec -C /tmp/sef-ep02/live/codex/project -s workspace-write --dangerously-bypass-hook-trust --json`.
Interactive compaction used the same isolation with `codex --no-alt-screen`, followed by `/compact`.
The automation trust flag applies only to these inspected hooks. The workspace sandbox remained enabled.
Claude launches and recovery commands are recorded under OS-3 in OWNER_STEPS.md.

Final local validation: `EV-ep02-regression` records 47 passing original tests and 287 hashed subjects.
`EV-ep02-kernel` records seventeen passing kernel/replay tests. Both OKF bundles and gitleaks pass.
The local model supplied review leads; targeted inspection found no new contract gap. It is not independent execution proof.

Delivery: https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/pull/3 .
Candidate `eb520cc` passed all implementation jobs in runs `47501873529` and `47501959030`.
The PR owner-acceptance job fails on inherited owner decisions; `EV-ep02-owner-acceptance` retains exit 1.
`EV-ep02-ci` compares the tested revision against every recorded behavior subject.
This handoff changes state and evidence only; final-head CI remains observable in PR #3.
EP-02 is done under D-026. Claude model acceptance remains unproven in OS-3; it is not relabeled passing.
