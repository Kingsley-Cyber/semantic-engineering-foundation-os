---
id: EP-01
phase: P1
objective: "Version the personal harness and prove reversible installation in a scratch home; stop before changing live host configuration"
state: active
requirements: [G4, REQ-evidence-verified-completion]
authority: [D-015, D-016, D-017, D-018, D-022]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build
  - python3 -m unittest tools.test_install
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions", "Real home installation requires the owner"]
next_action: "Create codex/EP-01 from current HEAD, inventory the personal harness, and commit the verified inventory with its Progress line"
x-documents: [G4, REQ-evidence-verified-completion]
---

# EP-01: Harness under git, in-repo work

This living ExecPlan follows `development/PLANS.md` and `development/CODEX_BUILD.md`.
Keep Progress, discoveries, decisions and outcomes current in the same commit as each verified step.

## Purpose / Big Picture

Put the owner's personal skills, agents, hooks, scripts and global instructions under Git in this
repository, with a reversible installer. Prove the copy is complete and the installer works using a
temporary home. P1's full outcome also requires real Claude Code and Codex sessions to start normally
after installation. D-015 reserves that live link step for the owner, so this run stops at that boundary
with P1 acceptance still open. Copying files or passing a scratch test does not prove live adoption.

## Progress

- [ ] Create `codex/EP-01` from current `HEAD`, run baseline checks, inventory the actual personal harness,
      record source-to-destination mappings and exclusions, and commit the verified inventory with this line.
- [ ] Copy all admitted harness content into the repository; prove full inventory coverage and byte hashes,
      preserve executable modes and required resources, and commit the copied content with this line.
- [ ] Implement root `install.py` and `tools/test_install.py`; prove install, repeat install, dry run,
      uninstall and restoration through the CLI on temporary homes; commit implementation and evidence.
- [ ] Run the copied OKF validator, add it and installer tests to CI, verify the copied harness can be resolved
      from a relocated checkout and scratch home, and commit the verified integration with evidence.
- [ ] Record final coverage, checks and PR results; write exact owner install/reversal instructions, mark
      this plan `blocked` at the real link step, and commit/push the handoff. Do not activate another plan.

## Surprises & Discoveries

No P1 inventory has run yet. Source paths below are starting points from the plan, not claims that every
path exists or that every dependency has been discovered. EP-00 proved Python 3.9/3.11 CI on Ubuntu 24.04.
The non-required acceptance guard flags inherited owner-approved D-022 until it reaches the PR base.

## Decision Log

- Proposed implementation layout: root `skills/`, `agents/`, `scripts/`, `global/`, `kernel/hooks/`, and
  root `install.py`, following PLAN.md sections 5.2 and 5.4. Create directories only when actual content
  or the admitted installer uses them. Author: Codex, 2026-12-05.
- Before implementing recommended open picks such as symlinks (OD-6) and host skill locations (OD-11),
  inspect current host behavior and record any needed decision as an `assistant` row under D-017.
  Run graph check before ledger edits, compile afterwards. Never write an `accepted` row.

## Outcomes & Retrospective

Not executed. The launcher owns EP-00's real restart test during this run. The live link and fresh-host
session acceptance remain owner-gated even after the in-repo work succeeds.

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
sessions starting normally, followed by successful restoration when uninstalling. Stop at that boundary;
write the exact blocked action and what owner observation would unblock it.

## Idempotence and Recovery

Reconcile existing working-tree changes against the last checkpoint; never discard uncommitted user work.
Re-copy an interrupted ingestion only after checking source hashes have not changed. Reuse a verified
inventory and preserve intentional adaptations. Installer state must distinguish original destinations
from links it created and permit safe restoration after a partial install. Test the actual recovery path
needed by its implementation. Commits contain their UTC Progress entry so a killed run resumes once.

## Artifacts and Notes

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

When all authorized work is committed and delivered, set `state: blocked`, set `next_action` to the exact
owner link command, explain the D-015 boundary in SESSION_STATE and the PR, and stop. Keep `blocked_by`
for actual graph decision IDs; do not invent a graph node for the owner action.
