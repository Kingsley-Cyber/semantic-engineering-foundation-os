---
id: EP-01
phase: P1
objective: "Version the personal harness, prove reversible scratch installation, and queue live owner validation"
state: done
requirements: [G4, REQ-evidence-verified-completion]
authority: [D-015, D-016, D-017, D-018, D-022, D-026]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build
  - python3 -m unittest tools.test_install
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "EP-02 is active for the next bounded run; OS-2 retains P1 live acceptance"
x-documents: [G4, REQ-evidence-verified-completion]
---

# EP-01: Harness under git, in-repo work

This living ExecPlan follows `development/PLANS.md` and `development/CODEX_BUILD.md`.
Keep Progress, discoveries, decisions and outcomes current in the same commit as each verified step.

## Purpose / Big Picture

Put the owner's personal skills, agents, hooks, scripts and global instructions under Git in this
repository, with a reversible installer. Prove the copy is complete and the installer works using a
temporary home. P1's full outcome also requires real Claude Code and Codex sessions to start normally
after installation. D-015 reserves that live link step for the owner. D-026 queues it as OS-2 without blocking EP-02.
P1 live acceptance stays open. Copying files or passing a scratch test does not prove live adoption.

## Progress

- [x] 2026-12-05 08:28 UTC: Applied inherited D-026; OS-2 records live startup and restoration.
      Refreshed the full suite: 47 tests passed. Graph evidence passed. Authored and activated EP-02.
      This handoff queues owner work; it does not claim live P1 acceptance.

- [x] 2026-12-05 05:40 UTC: Created `codex/EP-01` from `5bc54de`; graph baseline passed and all 37 original tests passed.
      Inventoried 265 source files mapped to 245 unique destinations with hashes, modes, canonical paths,
      host bindings, exclusions and dependencies. Source verifier and independent `os.walk` reconciliation passed;
      evidence `EV-harness-inventory` records child exit 0. This line is committed with the inventory.
- [x] 2026-12-05 05:42 UTC: Copied every admitted source to 245 destinations; all 265 source records match
      SHA-256 and modes. Gitleaks directory scan passed (3.53 MB); EV-harness-copy records exit 0
      with 247 subjects. Original 37 tests passed again. Committed with this line.
- [x] 2026-12-05 05:46 UTC: Implemented root `install.py`; all six immutable CLI tests pass. Dry run,
      56 links / 265 source records, repeat install, exact restoration, replacement conflicts,
      source edits, unrelated entries and partial install/removal recovery are exercised on temporary homes.
      EV-harness-install records exit 0 against 248 subjects; committed with this line.
- [x] 2026-12-05 06:47 UTC: Verified relocated installed hooks, invalid-status rejection and uninstall restoration.
      All 47 tests and both OKF bundles pass. Expanded CI retains every existing check.
      `EV-harness-integration` records exit 0 across 287 subjects. Commit this verified integration with its evidence.
- [x] 2026-12-05 06:50 UTC: Recorded source coverage, local checks and expanded Python 3.9/3.11 CI success.
      Integration `a5f9087` is pushed to PR #2. This checkpoint contains the owner install/reversal handoff.
      The owner-acceptance guard still flags D-022, D-024 and D-025. Marked blocked at D-015; no next plan activated.

- [x] 2026-12-05 08:31 UTC: Pushed handoff `0af5d17` and updated PR #2.
      Push run `47499394494` and PR run `47499397657` pass both Python 3.9/3.11 jobs.
      All 287 integration subjects match the tested commit. The owner-acceptance job remains failed for inherited decisions.
      Recorded CI and guard results without bypassing the guard. EP-02 remains the sole active plan.

## Surprises & Discoveries

2026-12-05 06:42 UTC: Resumed under the supplied AGENTS.md exception for tests written in this ExecPlan (D-024).
That rule explicitly permits fixture corrections without new approval when assertions remain at least as strict.
The active plan also names this exact correction as its next action.
Before: `broken.md` contained plain Markdown, which the unchanged validator permits.
After: it contains `---\ntype: Note\nstatus: invalid\n---\ninvalid status\n`, which violates the existing status contract.
Only that fixture string changed. Every exit-code, hook rejection, filename and restoration assertion remains unchanged.
The earlier approval blocker is superseded by the supplied exception; no accepted decision row changed.

2026-12-05 06:38 UTC: The resumed integration stopped after two failed attempts, as required by the build contract.
The second run executed 47 tests: 46 passed; relocation failed at `tools/test_harness_portability.py:63`.
Its fixture writes plain Markdown without frontmatter. The unchanged validator explicitly permits non-reserved files without frontmatter (`scripts/_okf.py:456-460`).
The test therefore expects rejection of input the validator permits.
Proposed correction: change only the fixture to `---\ntype: Note\nstatus: invalid\n---\ninvalid status\n`.
Keep every existing exit-code, hook rejection, filename and restoration assertion unchanged.
The user's test-integrity rule requires explicit approval for this correction. Approval was requested; no answer is recorded.
Do not change this fixture, change the validator, bypass the assertion, or run another integration attempt before approval.

D-024's approved correction was applied exactly: `base = Path(temporary)` became `base = Path(temporary).resolve()`.
The exact-equality assertion remains unchanged. D-025's source update was copied into `global/CLAUDE.md`.
The inventory preserves the previous and refreshed hashes. Source and copy verifiers both pass for all 265 records.

The first resumed attempt exposed generated YAML incompatibility with the copied validator's stdlib fallback parser.
PyYAML emits unindented block lists; the fallback parser stops before the following `status` field.
`tools/sef_graph.py:frontmatter` now indents sequences using a safe YAML dumper; generated files came only from `compile`.
The second run passed relocated path resolution, both bundle validations, SessionStart context, graph snapshot and valid-input Stop behavior.
Invalid-input rejection and final relocation uninstall remain unproven because execution stopped at the invalid fixture.
The validator, `_okf.py`, and `_paths.py` retain their inventoried SHA-256 hashes.

The real launcher log now contains EP-01's kill/restart result: `restart_test: pass`, with no duplicate commits.
It also records PR creation. GitHub confirms open PR #2, targeting `main`, at committed head `cd9e804`.
The repository remains private. These observations supersede the earlier missing-PR and restart-proof notes.


2026-12-05 05:51 UTC: Integration is blocked by a test authoring error, not by a proven installer defect.
`tools/test_harness_portability.py:44` compares `Path.resolve()` against a noncanonical temporary
checkout path: macOS `/var/folders` aliases `/private/var/folders`. Two invocations failed on this
same assertion (the second was already queued when the first result was returned). No test was changed,
removed or skipped. The proposed correction is only `base = Path(temporary).resolve()` in that new
test. The owner's test-integrity rule requires explicit approval; requested in the active conversation.
Do not run a third integration attempt or bypass the assertion before that approval.

The last invocation ran ten tests: nine passed, relocation failed before executing the hooks or OKF
checks. The original six installer tests remain unchanged. The additional three recovery tests pass
and cover journal creation/removal boundaries. A local-model lead identified incomplete empty-journal
cleanup; the working installer now handles that state and refuses recovery if unjournaled backups
contain data. Empty homes left by interruption after journal deletion are retained conservatively.
These working-tree changes, hook adaptations, inventory dependency notes, and expanded CI are not a
verified integration checkpoint and remain uncommitted. Existing evidence becomes stale on their edits;
do not label it fresh or claim relocated behavior, Linux CI or P1 acceptance.


Inventory observed 56 host bindings, one different-content name collision (`i-have-adhd`, preserved as
`skills/i-have-adhd` and `skills/i-have-adhd-codex`), and one dangling vendor link
(`~/.agents/skills/cua-driver`, target absent). Vendor-managed `synced` and `.system` trees, evaluation
workspace outputs, backups and caches are excluded with reasons. Personal linked skill subtrees are
included even when their canonical source is another repository; unrelated repository content is not.

The copied hooks will need a path-only adaptation: their `parent.parent / "scripts"` fallback would resolve
to `kernel/scripts` after relocation, while the admitted scripts belong at root `scripts/`. The original
validator and its `_okf.py` / `_paths.py` dependencies will be copied unchanged. `mlx-finetune-extraction`
has support files but no `SKILL.md`; preserve that fact instead of claiming discovery. Repo-specific
playbooks and external tools/services remain identified dependencies, not proven runtime integrations.

EP-00 proved Python 3.9/3.11 CI on Ubuntu 24.04.
The non-required acceptance guard flags inherited owner-approved D-022 until it reaches the PR base.

## Decision Log

- Decision: EP-01 is done when its in-repo work is verified; the live link step is owner step OS-2 in
  `development/OWNER_STEPS.md` and does not block P2. Rationale: the owner said "it shouldnt stop you planned it
  out. you need to make sure codex finished" (D-026). P2 builds on scratch repos and needs P1's in-repo
  deliverables, not the live link. Next: check that OS-2 is complete and correct, set `state: done`, write EP-02
  under `development/PLANS.md`, mark it `active`, commit, push and open its PR.
  Date/Author: 2026-12-05, assistant under the owner's D-026.

- Decision: correct the fixture at `tools/test_harness_portability.py:62` to a document with frontmatter
  `status: invalid`; keep every assertion. Rationale: the test checks that invalid input is rejected, but plain
  Markdown is valid for `validate_okf.py` (checked: plain file PASS, `status: invalid` FAIL). The test was written in
  this plan, so D-024 covers the fix; no new approval is needed. Do not change the validator.
  Date/Author: 2026-12-05, Claude (assistant), applying the owner's D-024.
- Decision: the owner approved the relocation-test fix `base = Path(temporary).resolve()` and the rule behind it (D-024).
  Rationale: the test compared a resolved path with an unresolved macOS temporary path; the fix makes both sides
  canonical and keeps the exact-equality assertion. Record the before and after under Surprises & Discoveries.
  Date/Author: 2026-12-05, owner (recorded by Claude).
- Decision: the owner changed `~/.claude/CLAUDE.md` §1 after this plan copied it (D-025, new writing-format rule).
  Refresh `global/CLAUDE.md` and its inventory hash from the source before the link step, or the link would restore
  the old text. Date/Author: 2026-12-05, owner (recorded by Claude).
- Proposed implementation layout: root `skills/`, `agents/`, `scripts/`, `global/`, `kernel/hooks/`, and
  root `install.py`, following PLAN.md sections 5.2 and 5.4. Create directories only when actual content
  or the admitted installer uses them. Author: Codex, 2026-12-05.
- Before implementing recommended open picks such as symlinks (OD-6) and host skill locations (OD-11),
  inspect current host behavior and record any needed decision as an `assistant` row under D-017.
  Run graph check before ledger edits, compile afterwards. Never write an `accepted` row.

- D-023 (`assistant`, under D-017): use OD-6 symlinks at the observed individual host paths;
  retain shared .agents sources, .codex-only entries and both ADHD variants. `install.py` owns the
  journal and backups at `<home>/.sef-install`. No whole host directory is replaced.

## Outcomes & Retrospective

D-026 handoff: EP-01 is done for in-repo work; EP-02 is active for the next bounded run.
OS-2 remains open. The full suite passes all 47 tests against the inherited policy changes.
No implementation, existing test, accepted decision row or protected launcher file changed during this handoff.
The inherited D-026 row is preserved byte-for-byte. Handoff `0af5d17` is pushed to PR #2.
Both Python 3.9/3.11 jobs pass in push run `47499394494` and PR run `47499397657`.
`EV-ep01-ci` binds those checks to all 287 integration subjects matching the tested commit.
The PR run concludes failure because owner-acceptance flags D-022, D-024, D-025 and D-026.
`EV-ep01-owner-acceptance` preserves exit 1. OS-1 records the owner review and merge boundary.
`EV-ep01-handoff` proves the launcher selects EP-02, OS-2 stays open, and existing tests remain unchanged.
Historical EP-00 CI remains stale; this handoff does not relabel its coverage.

Rejected work: runtime rewrites add no missing EP-01 outcome. Guessed host schemas and simulated compaction cannot prove P2 parity.


The following records the 06:50 UTC checkpoint. D-026 supersedes its owner-boundary stop.
The authorized in-repo slice was verified; P1 live acceptance remained open.
All 47 tests pass locally on macOS with Python 3.9.6.
Both Linux Python 3.9/3.11 jobs pass in push run `47490743584` and PR run `47490748121`.
Those runs exercised integration commit `a5f9087`; all 287 recorded test subjects match that commit.
PR run conclusion is failure solely because the owner-acceptance job flags inherited D-022, D-024 and D-025.
`EV-ep01-owner-acceptance` preserves exit 1. The guard is unchanged; added accepted rows were inherited owner edits.

All 265 source records and 245 destinations pass hash and mode verification.
Relocated installed hooks produce context and graph snapshots, reject invalid status, and uninstall successfully.
The D-024 fixture correction preserves every assertion. Earlier tests and the copied validator retain their committed bytes.
The real launcher restart passed without duplicate commits; this proof comes from its actual run log.
Current local and EP-01 CI evidence is fresh. Historical `EV-ep00-ci` remains stale against the expanded workflow.
The graph check reports zero errors, warnings and stale generated files.
Working-tree and history secret scans pass. Only `codex/EP-01` was pushed; PR #2 remains open.

The local-model review supplied hypotheses, not proof.
Rejected recovery rewrites: the CLI already handles empty interrupted state and refuses retained backup data.
Rejected validator changes: the preserved validator correctly accepts plain Markdown and rejects invalid status.
External service behavior remains unverified except for the explicitly recorded offload calls.

Owner handoff from this checkout:

```sh
python3 install.py --home /Users/king --dry-run
python3 install.py --home /Users/king
```

Open fresh Claude Code and Codex sessions. Confirm both start normally with the linked harness.
Then restore the original layout:

```sh
python3 install.py --home /Users/king --uninstall
```

Confirm restoration and record both host observations before P1 acceptance.
No live home, launcher, Git configuration or `.git/hooks` file changed during this run.
D-015 reserves these live actions for the owner. That checkpoint activated no other ExecPlan.
D-026 now requires EP-02 activation while OS-2 remains open.

## Context and Orientation

Read `AGENTS.md`, `development/SESSION_STATE.md`, this plan, PLAN.md sections 5.2, 5.4, 8 and 9,
and `architecture/10-continuity-distribution-governance.md`. D-022 requires stacked branches from current
HEAD. Never edit the launcher, `.git/hooks` or Git configuration. Push with an explicit branch and no `-u`.

Inventory starting points are `~/.claude/skills`, `~/.codex/skills`, `~/.agents/skills`,
`~/.claude/agents`, host hooks and scripts, `~/.claude/CLAUDE.md`, and `~/.codex/AGENTS.md`.
Read host configuration only as necessary to locate personal hook/script registrations. Do not copy
credentials, session history, caches, backups or vendor-managed plugin trees into the library. Record
exclusions by path/category and reason without exposing secrets. Trace existing symlinks and imports
to identify the actual personal files and support resources; do not recursively ingest unrelated repos.

The in-repo inventory is `development/harness-inventory.json`. Each admitted file records its source,
canonical target when symlinked, destination, SHA-256, executable mode, host consumers and disposition.
List missing sources, collisions, external dependencies and exclusions explicitly. Reusable content has
one canonical destination. Different content with the same name must not silently overwrite another file.
Repo-specific playbooks remain intact and identified in the inventory; moving them into another repo or
replacing their live entrypoint requires the owner and cannot be silently counted as finished.

## Plan of Work

The first commit contains the branch/inventory checkpoint. The launcher kills this run after its first
new commit and starts it again. On restart, read Git status and Progress and resume the first unchecked
item. Do not duplicate a completed step or launch another builder. This is EP-00's real restart exercise;
only the launcher's observed log and Git history can prove it. Preserve that proof in the handoff when
available; never substitute the fake-Codex unit test.

Copy admitted files byte-for-byte before making any necessary portability changes. Verify every copied
file against the inventory, including non-Markdown skill resources. Record later intentional adaptations
as derived files with the original hash and an explanation. Classifications from the local GPU are leads;
coverage and hashes come from code. Preserve original tests and checks. Run gitleaks before committing
ingested content, and stop on any finding under the build contract.

Implement only the installer needed to expose the inventoried harness. Use a persistent installation
record under the selected scratch home to restore original files, directories and symlinks. Existing
unrelated host content must survive installation and removal. Do not overwrite a backup or discard a
user modification during uninstall. Test these behaviors through the real CLI, without touching live homes.

The copied `scripts/validate_okf.py` must retain the original validator behavior. Wire its existing bundle
checks into CI and include the new installer test module without removing any existing job or test.
Inspect absolute paths and external dependencies in the admitted files. Exercise local path resolution
from a relocated checkout; record dependencies requiring other machines/services as unverified until
actually exercised. Do not claim portability from a text scan alone.

## Concrete Steps

Start from the repository root:

    git status --short --branch
    git switch -c codex/EP-01
    python3 tools/sef_graph.py check
    python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build

If the branch already exists after a restart, remain on it. Inventory with filesystem APIs that retain
symlink identity, canonical source paths, bytes and modes. Use `offload` first for bulk classification per
AGENTS.md; retain the tool-generated inventory as coverage authority. Do not create a partial sample
inventory in place of the full admitted source set.

Build and exercise these interfaces:

    python3 install.py --home <temporary-home> --dry-run
    python3 install.py --home <temporary-home>
    python3 install.py --home <temporary-home> --uninstall
    python3 -m unittest tools.test_install
    python3 scripts/validate_okf.py prompts
    python3 scripts/validate_okf.py architecture

The test suite allocates its own temporary homes; do not use the owner's home for these commands.
After each material change, record evidence through `python3 tools/sef_graph.py evidence run` with all
subjects needed to invalidate that claim on change. Inspect the recorded exit: the recorder itself can
exit 0 when its child command fails. Update Progress and SESSION_STATE, run compile/check, and commit.

At the in-repo boundary, run gitleaks, push `codex/EP-01`, create one PR against `main`, and observe CI.
Explain any inherited owner-review flag separately from Python/test failures. Stop after two failed
attempts at the same step. Do not bypass a test or guard, make the repository public, or merge the PR.

## Validation and Acceptance

The in-repo slice is proven only when each admitted source is accounted for by a hash-verified copy or
an explicitly recorded necessary adaptation; all exclusions and external dependencies are visible.
Installer CLI tests must show dry-run leaves the scratch home unchanged, repeat installation preserves
the existing installation, and uninstall restores pre-existing file/directory/symlink content and modes.
Exercise an existing unrelated entry and a conflicting or user-modified destination to prove data is
not silently discarded. Both hosts' inventoried entrypoints must resolve to the copied content.

The original graph and launcher tests, the guard tests, installer tests, both OKF bundle checks and graph
freshness check must pass. CI must run these on the existing Python 3.9/3.11 matrix. Secret scans must
pass before any push. Record command results, tested platforms and limitations without inferring live
host success from scratch fixtures.

P1 remains incomplete until the owner performs the real link and observes fresh Claude Code and Codex
sessions starting normally, followed by successful restoration when uninstalling. Record those actions in OS-2.
Under D-026, this owner validation does not block EP-01 completion or EP-02 activation.

## Idempotence and Recovery

Reconcile existing working-tree changes against the last checkpoint; never discard uncommitted user work.
Re-copy an interrupted ingestion only after checking source hashes have not changed. Reuse a verified
inventory and preserve intentional adaptations. Installer state must distinguish original destinations
from links it created and permit safe restoration after a partial install. Test the actual recovery path
needed by its implementation. Commits contain their UTC Progress entry so a killed run resumes once.

## Artifacts and Notes

Inventory authority: `development/harness-inventory.json`; reproducible capture/copy/source and copy
verification: `tools/harness_inventory.py`. All 265 files passed an independent `os.walk` coverage
reconciliation, SHA-256 and mode comparison in addition to the source verifier. `gitleaks dir
--no-banner --redact .` passed before this checkpoint. All admitted source bytes are copied; EV-harness-copy proves the original hashes and modes.

Local-GPU metadata classification and dependency extraction supplied leads; filesystem checks and
source-line assertions determined the inventory. Rejected leads are recorded in the inventory, including
a false relocated hook-path inference. External providers have not been exercised by this step.

Expected artifacts are the complete inventory, copied harness, installer and integration tests, expanded
CI, evidence, and the owner handoff in SESSION_STATE. Record the branch, commits, PR URL, CI run IDs and
launcher restart result as they become observable. No source file or live home is modified by copying.

## Interfaces and Dependencies

`install.py --home PATH [--dry-run | --uninstall]` uses Python 3.9-compatible stdlib filesystem operations.
Require an explicit home so this run cannot install into the live home by omission. Destination mappings
come from the verified inventory and real host conventions, not a fabricated provider schema. Do not
introduce new hook behavior; the continuity kernel belongs to P2. The OKF validator's original runtime
dependencies must be identified and declared in CI. Source services remain external dependencies unless
the contract explicitly admits them.

When all in-repo work is verified and delivered, set `state: done` and activate EP-02 under D-026.
Keep OS-2 open until the owner records both host startups and restoration.
Update SESSION_STATE and PR #2. The launcher executes EP-02 in its next bounded run.
Keep `blocked_by` for actual graph decision IDs; do not invent a graph node for the owner action.

Revision 2026-12-05: apply inherited D-026 throughout the live instructions. Preserve earlier results as historical evidence.
