---
type: Architecture
title: "Agent continuity, cross-platform distribution, and completion governance"
description: "Deliverables 18 to 20: the kernel's host-independent contracts, how SEF installs and upgrades on three operating systems and two agent hosts, and how completion is reviewed and proven."
tags: [sef, architecture, continuity, distribution, governance]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S3
    title: "Claude diagnosis and design"
    url: ../sources/2026-12-04_S3_claude-diagnosis-and-design.md
  - id: S4
    title: "Agent-ready baseline proposal"
    url: ../sources/2026-12-04_S4_agent-ready-baseline-proposal.md
  - id: S6
    title: "Upstream reuse proposal"
    url: ../sources/2026-12-04_S6_upstream-reuse-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D18, D19, D20]
x-documents: [C-kernel, K-session-state, K-foundation, C-baseline, C-evidence, K-evidence, W-resume, W-review, W-upgrade, W-bootstrap, OP-resume, OP-status, OP-snapshot, OP-review, OP-init, OP-doctor, OP-upgrade, OP-audit, CON-compaction, CON-ladder, CON-reward-hacking, CQ-kernel-no-precompact, CQ-evidence-tamper, RK-host-dependence, RK-evidence-forgery]
---

# Deliverable 18: agent continuity and autonomy contracts

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S1] requires that a fresh agent resume authorized work from repository state alone, without
another agent's private reasoning. [^S7] §20 asks for the contracts that make this hold.

## The compaction contract

Anything not on disk before compaction is gone; anything on disk must be re-read after
(`CON-compaction`). Authority never lives in a host feature such as a thread goal
(`REQ-host-independent-authority`).

## Session state (`K-session-state`)

`development/SESSION_STATE.md` holds: plan revision; the owner contract (what is authorized now);
work done, each item with its evidence; what is unverified; blockers; the next smallest safe action;
stop conditions; decisions, rationale and assumptions. A completion claim without evidence is
`UNVERIFIED`.

## Kernel hooks (`C-kernel`, phase P2)

| Hook | Job | Claude Code | Codex |
|---|---|---|---|
| SessionStart | Re-anchor: inject state, next action and the context package for the active node. | exercised | in `hooks.json` |
| UserPromptSubmit | Nudge intake: an owner idea gets captured before work continues. | exercised | in `hooks.json` |
| PreCompact | Write state before compaction. **Optional.** | exercised | strings in binary only (inferred) |
| Stop | Gate: block "done" when state is stale or claims lack evidence (threshold `OD-8`). | exercised | in `hooks.json` |

Recovery does not depend on PreCompact (`CQ-kernel-no-precompact`): SessionStart re-anchoring works
even when state was written at the last checkpoint instead of at compaction.

Snapshots (`OP-snapshot`, `OD-7`): a ref under `refs/sef/snapshots/<stamp>`, written through a
temporary index. No branch commit, no push, the working tree untouched. [^S1] requires
checkpoints without pushing.

## Autonomy contract

| Agents do without asking | Agents ask first |
|---|---|
| read, compile, query, run tests and checks | delete or overwrite hard-to-undo data |
| edit inside the authorized scope | publish, push, create a remote, commit (unless the owner authorized it) |
| record evidence, write snapshots | loosen a test, threshold or check |
| capture owner ideas as change records | change the active plan (needs an approved revision) |

The owner's authorizations are written into session state with the owner's words, so the next agent
inherits them exactly, and no more.

# Deliverable 19: cross-platform implementation and distribution

| Concern | Choice | State |
|---|---|---|
| Language | Python, `pathlib`, no shell-specific code in the core | prototype follows it |
| Python version | `uv run` with a pinned Python; prototype kept 3.9-compatible | system Python here is 3.9.6 |
| Dependencies | PyYAML only, declared in a PEP 723 header | yes |
| Tests | stdlib `unittest` | 23 tests at P0b; *as built:* a suite per phase in `tools/test_*.py` |
| Hooks | one Python script per hook; thin per-host config (Claude Code settings, Codex `hooks.json`) | built (EP-02): `kernel/hooks/continuity.py` |
| Skills | Agent Skills format read by both hosts (Codex skill location: `OD-11`) | under git (EP-01); universal skills added (EP-03) |
| Project template | Copier (`OD-18`), manifest `K-foundation` (`OD-4`); both settled by D-019 | built (EP-03): `baseline/`, Copier 9.19.1 |
| Install | `OD-6` | open; EP-01 built symlinks with backups, its recommended pick (D-023, assistant) |
| Upgrades | semantic versions; `OP-upgrade` applies a reviewed diff and keeps local overrides | built (EP-08); the live upgrade is open (OS-18) |
| Fleet audit | `OP-audit` across registered repos: staleness, drift, baseline version | built (EP-08); the weekly scheduler is not installed (OS-19) |

### The rest of S7 §19's list

| Concern | Design | State |
|---|---|---|
| Lockfiles and pinning | `uv.lock` for SEF's own code; tool pins with inventories for integrated tools | PEP 723 header only today |
| Filesystem semantics | `pathlib`; POSIX paths in records; UTF-8 read and write everywhere | prototype follows it |
| Process execution | `subprocess` with an argument list, never a shell string; `shlex` split per platform | `evidence run` follows it |
| File locking | One writer per file: `compile` writes generated files only, `evidence run` writes only `evidence.yaml`. Two agents in one checkout could still race on `evidence.yaml`. Proposed: write to a temporary file and rename; one worktree per parallel agent. | race possible today |
| Cancellation | `compile` validates before it writes, so an error writes nothing. A kill during the write can leave mixed files; `check` detects that. Proposed: write to temporary files, then rename. | detected, not prevented |
| Git integration | snapshot refs; worktrees; no push without the owner | design |
| Agent-specific configuration | one hook script per job, a thin config per host | P2 |
| Rollback | An upgrade is a reviewed diff on its own branch or worktree, after a snapshot ref; rollback is reverting that diff. | design |
| Offline operation | Compile, queries, evidence and checks need no network. Only upstream verification needs it; those facts carry a check date and a 30-day TTL (`OD-24`). | true today |
| One source for skills and baseline | Skills live once in the foundation repo; the baseline installs links or copies by version, never a second edited copy. | P1, P3 |
| Project language | SEF's core is Python, but projects can be any language: records are Markdown and YAML; code facts come from a code-graph tool that supports the project's language. The `ast` adapter covers Python only. | Python-only extraction today |

A project adopts modules, not the whole foundation. [^S4] A project with only the kernel and
session state is a valid SEF project.

Honest limit: everything here has run on macOS only (Darwin 25.4, Python 3.9.6). Linux and Windows
are untested.

# Deliverable 20: code review and completion governance

[^S6] asks for a completion contract that blocks success claims without evidence. [^S3] keeps the
grading in code, not in keywords.

## The completion ladder (`CON-ladder`)

| Rung | Proven by |
|---|---|
| authored | a document declares it explains the component (`x-documents`) |
| implemented | code declares it implements the component (`sef-implements:`), found by `ast` |
| integrated | an implemented operation the component owns or that implements it |
| verified | fresh, passing evidence that validates it |
| compatible | fresh, passing evidence of kind `compatibility` |
| accepted | `accepted_by` names an accepted owner decision |

The level is the last rung before the first missing one. Passing tests do not compensate for a
missing document or a missing integration (`test_ladder_is_non_compensatory`).

## Evidence rules (`C-evidence`, `K-evidence`)

- Evidence enters only through `evidence run`: the command really runs; its exit code, host, time
  and output tail are stored; every subject file is hashed.
- When a subject's hash changes, the evidence is stale and the ladder drops
  (`test_evidence_goes_stale_when_subject_changes`).
- Known weakness: `evidence.yaml` can be edited by hand (`CQ-evidence-tamper`, `RK-evidence-forgery`).
  Proposed fix: re-run a sample of records on `check`, or sign records.

## Review (`W-review`, `OP-review`)

- The builder never picks, briefs or narrows its own reviewer, and never tells a reviewer which
  verdict to give.
- The reviewer receives intent (the `why` chain), the diff, the contracts touched, evidence
  freshness and the gaps the change touches.
- Anti-reward-hacking (`CON-reward-hacking`): no weakened, skipped or mocked-away tests; no changed
  thresholds; a changed test expectation is reported with its reason. This package changed one
  test expectation (see [open items](13-open-items-and-adversarial.md)).
- "Done" means a ladder level plus the evidence behind it, not a sentence.

[^S1]: S1: fresh-agent resumption from repository state; checkpoints without pushing.
[^S3]: S3: the kernel stays simple code owning mechanics.
[^S4]: S4: modules a project adopts; reusable baseline.
[^S6]: S6 R-S6-28: a completion contract must block success claims lacking evidence.
[^S7]: S7 §19 portability, §20 continuity and autonomy, §21 review and evidence-backed completion.
