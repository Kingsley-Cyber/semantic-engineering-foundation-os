---
id: EP-04
phase: P4
objective: "Prepare continuity adoption for language and another existing repository, preserving their authority and active work"
state: done
requirements: [REQ-durable-state-on-disk, REQ-host-independent-authority, REQ-evidence-verified-completion]
authority: [D-009, D-010, D-011, D-015, D-016, D-017, D-018, D-019, D-022, D-024, D-026, D-027, D-028]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "EP-04 is delivered under D-026; the next bounded run executes EP-05; OS-7 and OS-8 retain live acceptance"
x-documents: [C-kernel, C-adapters, K-foundation, K-session-state, W-adopt]
---

# EP-04: Adopt continuity

This living plan follows `development/PLANS.md` and `development/CODEX_BUILD.md`.

## Purpose / Big Picture

Prepare continuity adoption for `language` and one additional existing repository, as PLAN section 9 requires.
A fresh LLM must recover language's actual authorized work from repository files without this conversation.
Preserve each repository's governance, state paths, task authority and existing behavior. Do not rename its files.
This run prepares reviewed patches and proves them on faithful scratch copies.
Only the owner applies those patches to live repositories and judges live recovery under D-026.

## Progress

- [x] 2026-12-05T21:25:46Z: EP-03 delivered passing implementation CI; authored and activated this P4 handoff under D-026.
- [x] 2026-12-05T21:38:23Z: Created codex/EP-04 from e18a151; all listed SEF baseline checks pass.
- [x] 2026-12-05T21:38:23Z: Captured language and URCP working bytes, role mappings, source hashes and native baseline results.
- [x] 2026-12-05T21:54:26Z: Language patch passes drift, application, check, resume, snapshot, reversal and unchanged native comparison.
- [x] 2026-12-05T21:59:33Z: URCP passes the adoption proof; native comparison preserves 194 passes and the same three failures.
- [x] 2026-12-05T21:59:33Z: Beads open/claim/close trial passes; auto-push remains false and no remote is configured.
- [x] 2026-12-05T21:59:33Z: Recorded the explicit evaluation-extension boundary and exact OS-7/OS-8 procedures; live recovery remains unproven.
- [x] 2026-12-05T22:01:13Z: Recorded both adoption proofs and Beads receipts; OS-7/OS-8 contain exact live commands and undo.
- [x] 2026-12-05T22:03:39Z: Final gates pass: 48 prototype tests, 22 kernel/baseline/replay checks, both OKF bundles and gitleaks.
- [x] 2026-12-05T22:06:48Z: Pushed 8537b2f; push and PR implementation jobs pass; 363 delivery subjects match the tested commit.
- [x] 2026-12-05T22:06:48Z: Marked EP-04 done under D-026; EP-05 is the sole active plan for the next bounded run.

## Surprises & Discoveries

The first proof selected macOS temporary storage outside the apply tool's /tmp boundary; it failed before any patch.
A shell-style environment prefix then failed because the evidence recorder executes argv without a shell.
Using `env TMPDIR=/tmp` resolves both invocation errors without changing the verifier or its assertions.
The failed proof receipt and evidence remain recorded. Language now passes all 24 native executions before and after.
The source already records D069; earlier omission claims were mistaken. The adoption paragraph repeats that authority.

EP-04 stopped before applying either adoption patch. URCP's original suite returned 194 passes and three failures.
`test_status_json_reports_provider_states` requires graft UNAVAILABLE; the installed provider reports AVAILABLE.
Hiding graft or altering that assertion would violate the active test-integrity instructions without owner direction.
`test_remaining_work_is_in_beads` fails because the actual source checkout has no .beads database.
`test_mise_tasks_documented_and_executable` fails because scratch trust cannot be stored in the protected home.
These are baseline results, before adoption changes. No test was changed, hidden, skipped or mocked.
The full output and exact source identities are in development/adoption/ep04/urcp-before-tests.json.
The native suite changed its scratch checkpoint. The original live checkpoint still matches its captured hash.

Language's unchanged suite passed 24 executions, including repeated inherited methods, in 37.422 seconds.
The first native invocation failed because uv selected its protected home cache.
The retry used the prescribed /tmp cache and passed; both evidence exits remain recorded.
Local GPU extraction returned HTTP 500 twice. Targeted source reads replaced unavailable extraction.
Language has no commit; all 488 captured files are untracked working content.
Its CHECKLIST records D069, removing thirteen unresolved lead groups; its older session state omits that correction.
Its current contract forbids a fourth fresh-maintainer evaluation without an explicit owner extension.
EP-03's host failures remain unchanged evidence, not successful recovery.


EP-03's D-027 setup correction passes all 22 kernel, baseline and replay checks without changing assertions.
EP-03 host acceptance remains open under OS-5. Claude needs login; Codex's nested sandbox failed with exit 71.
Those failures cannot count as successful initialization or fresh explanation.
A new run must use unchanged evidence rather than repeat already exhausted host attempts without changed conditions.
OS-1, OS-2 and OS-3 also remain open. They do not replace this phase's evidence requirements.

## Decision Log

D-030 corrects verifier interpreter setup under D-028 case 1, preserving every assertion.
Before: both adopters used Python 3.11. After: URCP uses its required Python 3.12; language retains 3.11.
The URCP patch receives the same command correction. uv rejected the former invocation before SEF ran.
Both proofs rerun because the shared verifier changed. The failed receipt remains recorded.

D-029 applies D-028 case 2 using unchanged native test IDs, exits and failure reasons.
Source checks and all frontmatter baseline gates passed again before implementation.
The current language state already records D069; earlier claims that it omitted D069 were incorrect.
No fourth recovery evaluation is authorized. Queue its explicit extension and live procedure under D-026.

- Decision (owner, D-028 case 2): URCP's 3 failures exist in the unchanged checkout before any adoption change
  (`development/adoption/ep04/urcp-before-tests.json`) and come from this machine: graft is installed, there is no
  `.beads` database, and scratch cannot store mise trust in the protected home. They do not block EP-04. Do not edit
  URCP's or language's tests and do not hide graft. For each repository, run the unchanged suite on the scratch copy
  before and after the adoption patch, in the same environment. Acceptance: the same test IDs pass, the same test
  IDs fail, with the same reasons. Record both outputs as evidence. The causes are OS-6 in
  `development/OWNER_STEPS.md`. Decide later conflicts yourself under D-028 and record them.
  Date/Author: 2026-12-05, assistant recording the owner's D-028.

Assumed choice, confirmed by source inspection: URCP is the second adopter.
Its .control map, Python CLI, checkpoint and original checks are accessible.
CPCS V2 is empty; the other inspected compiler and polymath locations have broader or different active contracts.
URCP's task database is absent, so the patch routes recovery without inventing an active task.
The two draft patches each affect only the manifest, ignore file, entry instructions and existing state file.
Existing manifest loading supports these mappings. No kernel or baseline change is necessary.
Automatic template generation would add skills beyond this adoption contract; those files were rejected.
All existing state headings remain required. Appended Next action sections preserve actual authorization boundaries.
The language addition also points to D069's newer correction without deleting historical state.
These drafts remain unapplied and unverified; they are not live-adoption instructions yet.


D-026 authorizes in-repo preparation and scratch verification while reserving live adoption for the owner.
D-009 keeps ExecPlans or OpenSpec task files authoritative for one agent.
Beads remains optional; its P4 trial must disable Dolt auto-push and document the task-state boundary.
D-019 retains foundation.toml, Copier, OpenSpec, snapshot refs and the configured Stop policy.
D-027 permits only its already-applied EP-03 setup correction. Other existing tests remain immutable.

Assumed: choose the additional adopter from accessible repositories named in PLAN section 8.
Prefer a repository with active on-disk work and accessible checks, after inspecting its actual contracts.
Record the choice and its evidence here before generating its patch.
Do not substitute a new empty fixture for the required additional existing repository.

## Outcomes & Retrospective

Both captured repositories pass scratch apply, source-drift refusal, structural check, resume, checkpoint and exact reversal.
URCP's unchanged suite retains 194 passes and three identical failures before and after adoption.
Language's final shared-verifier comparison passes all 24 executions before and after adoption.
Beads completed an authored task lifecycle with auto-push disabled and no remote.
OS-7 preserves live apply; OS-8 preserves the explicit language evaluation extension and actual recovery judgment.
No fourth language evaluation was performed. A useful fresh-session recovery outcome remains unproven.
The live source hashes still match. All original tests and assertions remain unchanged.
All local implementation gates pass. PR #5 delivers commit 8537b2f with passing push and PR implementation jobs.
EV-ep04-implementation-ci confirms all 363 delivery subjects match that tested revision.
The separate owner-acceptance job fails on inherited accepted decisions; OS-1 retains owner review and merge.
EP-04 is done under D-026. EP-05 is active but was not executed in this run.
The final handoff changes continuity state and evidence; its own CI remains visible in PR #5.

## Context and Orientation

Read `AGENTS.md`, `development/SESSION_STATE.md`, accepted decisions, PLAN sections 5.1, 8 and 9, and this plan.
Read `architecture/08-adoption-documentation-change.md` for W-adopt and its authority boundaries.
Read `kernel/README.md`, `baseline/README.md`, `kernel/sef.py` and `baseline/render.py` for executable contracts.
Use the intent-gap skill before implementation; use local GPU extraction for bulk source reading.

The primary adopter is `/Users/king/Documents/ChatGPT/language`.
Its existing `context/SESSION_STATE.md`, `AUTO_COMPACT.md` and governance contracts motivated the foundation.
Inspect their current contents and local instructions. Historical references do not establish current authority.
PLAN section 8 names URCP, CPCS and polymath as possible additional adopters.
URCP's known path is `/Users/king/Documents/universal-repository-control-plane`.
Resolve other paths from existing local instructions or a read-only directory inventory before using them.

Root `sef` dispatches to `kernel/sef.py`. `init` detects existing state and invokes Copier through `baseline/render.py`.
An existing foundation.toml owns its mappings. Conflicting state requires an explicit reviewed mapping.
A `.control/` repository points to its existing harness; preserve that boundary instead of installing competing task authority.
`sef check` validates structure and references. Its success does not prove semantic correctness or useful agent recovery.
The graph evidence recorder owns observed evidence. Generated graph and view files are never edited by hand.

## Plan of Work

Inventory each adopter without writing there. Capture its HEAD, dirty status, relevant tracked and untracked working bytes, and hashes.
Read its local instructions, goals, accepted decisions, current plan, state, evidence, checks and task-manager contracts.
Separate source authority from generated files and record unresolved contradictions explicitly.
Do not copy secrets or ignored private data into this repository or its Git history.
Document exclusions and their effect on scratch fidelity. Missing required data is a named gap, not successful adoption.

Create faithful scratch copies inside permitted scratch storage, retaining the current working content needed for each acceptance path.
Do not treat a HEAD-only clone as equivalent when the source has relevant uncommitted work.
Run each adopter's existing checks before changing its scratch copy; preserve their original failures separately.
Use existing `sef init --state` and `--role` contracts where they satisfy the mapping.
If a real mapping or preservation defect blocks adoption, admit only that repair and prove it through the public command.
Do not implement graph extraction, drift tools or baseline upgrades from later phases.

Map existing authority, state, plan, decisions, evidence, failures and journal paths without renames.
Keep existing state and domain contracts authoritative; avoid generating competing files for mapped roles.
An existing state vocabulary can use `[check].required_sections` only when that vocabulary comes from its governing contract.
Never omit a required section or weaken a check merely to obtain a passing result.
Make host entry instructions discover the manifest and actual resume command through a minimal, reviewable change.
Retain current next action, its rationale, authorization and open gaps. Do not replace active work with boilerplate.

Produce patches and a source-hash manifest under `development/adoption/ep04/` only when those artifacts have actual content.
Record per-adopter preconditions, changed paths, exclusions, apply command, verification commands and exact undo.
Prove the patch applies to the recorded source bytes and refuses incompatible drift.
Prove reverse application restores the scratch copy's original affected bytes and preserves unrelated files.
Do not mutate live repositories, their Git configuration, hooks, branches or task databases.

Exercise the adopted scratch repository through `sef check`, `sef resume`, checkpoint and fresh-session recovery.
Compare resume output against the existing authorized next action and its authoritative source.
For language, use a separate LLM session with no conversation history and no expected answer in its prompt.
Ask it to identify the authorized work, authority, constraints, blockers and next action from the repository.
Where authorized and executable, let it resume the existing bounded task in scratch and inspect the resulting work.
Assess behavior against language's own contract; a plausible summary or schema-valid manifest alone is insufficient.
Preserve prompts, host configuration, actual outputs, source hashes and observed limitations.
If authentication or host isolation prevents the experiment, retain the failure and queue the exact owner procedure.

Inspect installed `bd` and Dolt help before the D-009 trial; record versions and supported isolation settings.
Keep the trial entirely in scratch. Explicitly disable and inspect Dolt auto-push before any task mutation.
Document which operational task facts Beads owns and which decisions, plans, evidence and authority stay in repository records.
Exercise only the task lifecycle needed to assess that boundary, using actual supported commands.
Do not add Beads to the baseline or claim parallel-agent value without evidence.
If safe isolation requires an owner-only action, record that specific observed limitation and owner procedure.

## Concrete Steps

From this checkout:

    git status --short --branch
    git switch -c codex/EP-04
    python3 tools/sef_graph.py check

If resuming on codex/EP-04, retain the existing branch and its verified commits.
Run frontmatter verification commands before implementation. Set `UV_CACHE_DIR=/tmp/sef-ep04-uv` for dependency caches.
Run read-only source inventory:

    git -C /Users/king/Documents/ChatGPT/language status --short --branch
    git -C /Users/king/Documents/ChatGPT/language rev-parse HEAD
    rg --files --hidden /Users/king/Documents/ChatGPT/language -g AGENTS.md -g '*STATE*' -g '*COMPACT*' -g '*GOALS*' -g '*AUTHORITY*'

Record the second adopter's resolved path and equivalent commands before creating scratch copies.
Keep source reads read-only, including tool discovery commands that could initialize state implicitly.
Inspect the actual public options:

    UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --python 3.11 python sef init --help
    bd --version
    bd --help

Record exact init, check, resume, patch and reversal commands after resolving the real role paths.
Run them against scratch copies. Do not invent options or assume tool presence proves integration.
Add contract checks only for required behavior not covered by existing checks. Never alter existing tests without explicit approval.
Record each verified slice through `python3 tools/sef_graph.py evidence run`; inspect its child exit code.
Update this plan and SESSION_STATE, compile, check and commit each verified slice.
Run gitleaks, push only codex/EP-04, open one PR targeting main, and inspect delivered-revision CI.

## Validation and Acceptance

Both real repositories have reviewable adoption patches tied to their actual source revision and relevant working bytes.
Scratch application preserves existing files, role names, authority, project behavior and the original active work.
Role resolution, `sef check`, `sef resume` and checkpoint behavior agree with those repositories' governing contracts.
Patch application, incompatible-source detection and reversal have command evidence with source hashes.
Language's independent recovery scenario has real outputs or an explicit external blocker with exact owner steps.
Full live acceptance requires another LLM to resume actual language work without this conversation.
D-026 queues live apply and owner judgment; it never converts missing recovery evidence into a pass.
The D-009 trial records actual configuration and task-boundary observations, or a specific owner-only prerequisite.
All implementation gates pass. Inherited owner-acceptance CI remains separately reported.

## Idempotence and Recovery

Create the branch from current HEAD. Do not reset prior work or start another build launcher.
Keep scratch copies and patches tied to hashes; reject drift before applying changes.
An interrupted rerun reuses verified artifacts only when their subjects still match.
After repeated failures, use D-028's alternate approach and retain every failed receipt.
Never weaken tests, alter protected Git configuration, edit the launcher, or write accepted decision rows.
Queue external writes in OWNER_STEPS with exact commands, verification and undo. Continue independent in-repo work under D-026.

## Artifacts and Notes

Store source-hash manifests, patches, scratch proof and actual host outputs under the relevant development paths.
Evidence records must distinguish authored fixtures, faithful source copies, real host runs and owner observations.
Do not publish credentials or private source content unrelated to the adoption contract.
After verified delivery, mark this plan done under D-026 and activate a self-contained EP-05 for P5.
EP-05 must preserve PLAN's research, graph-tool bake-off, real-repository impact contrast and A11 context evaluation.
Leave its execution to the next bounded launcher run.

## Interfaces and Dependencies

Existing adopter governance owns project intent and authorization. foundation.toml maps those authorities without replacing them.
`kernel/sef.py` owns deterministic continuity; `baseline/` owns Copier generation; upstream hosts own model sessions.
`development/adoption/ep04/` owns reviewable patches and their source preconditions.
`development/OWNER_STEPS.md` owns external apply and live acceptance procedures.
Beads is an optional operational adapter only. ExecPlans and OpenSpec retain their accepted single-agent task contract.
