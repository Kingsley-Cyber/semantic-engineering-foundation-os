---
name: cpcs-repo-control
description: Control CPCS implementation and refactoring work through its live architecture requirements, deterministic repository map, dependency-ready queue, impact graph, append-only work log, and verification gates. Use for goal-mode execution, implementation planning, bug fixing, refactoring, repository reorganization, directory ownership changes, WIP recovery, impact analysis, completion checks, or selecting the next CPCS slice.
---

# CPCS Repository Control

Keep `ARCHITECTURE.md` as implementation-state authority and
`REPO_CONTINUITY_IMPLEMENTATION_PLAN.md` as target order. Do not create a parallel roadmap, task
file, issue database, or graph.

## Execute one slice

1. Read root `AGENTS.md`, `lab/repo_control/AGENTS.md`, and the routed owner contract.
2. Run `python3 lab/repo_control/src/control.py check`.
   Use `lab/repo_control/derived/REPOSITORY_LAYER_MAP.md` for a compact directory and owner guide.
3. Run `python3 lab/repo_control/src/control.py ready`; select one dependency-ready `REQ-*` row.
4. Run `python3 lab/repo_control/src/control.py impact <path>` for every proposed owner path.
5. Log `started` with one stable `work_id`, the requirement, scope, and expected verifier.
6. Implement the smallest vertical slice. Do not edit derived maps by hand.
7. Run the requirement verifier, owner tests, repository-control tests, and full repository gate.
8. Log `verification`, then `completed` only when fresh output proves the claim. Update the
   architecture row with exact entrypoint, wiring, outcome, and `verification:PASS` evidence.
9. Run `python3 lab/repo_control/src/control.py rebuild` and `check` after the final documentation
   update.

Use `blocked` for a named external blocker and `abandoned` when a slice is deliberately discarded.
Never log `completed` because code exists, a mock passes, an agent reports success, or a percentage
looks high.

## Refactor mode

Start from `impact`, not filename intuition. Inspect owners, reverse imports, tests, requirements,
and the Git WIP overlay. Preserve unrelated dirty changes. If ownership moves, update routing,
registry pointers, tests, and the generated map in the same slice. Keep the knowledge graph, Video
Observation Graph, and repository implementation graph separate.

## Failure mode

For a failing test, reproduce and trace the first bad boundary before editing. Record one
hypothesis per checkpoint. After three failed repair attempts, log `blocked` and re-evaluate the
architecture rather than layering a fourth patch.

## Overnight Research Backfill & Compaction-Survival Mode (`ADR-015`..`ADR-025`)

Whenever running long/overnight research backfill or recovering after context compression:

1. Run `python3 lab/scripts/check_md_ingestion_guard.py --context-refresh` and read
   `references/cpcs_overnight_adr_and_backfill_bible.md` to restore full intent, cross-worktree
   references (`/Users/king/cpcs_kb/reverse_aug15/execution/frozen_kb`, `/Users/king/cpcs-reasoning-ab`,
   `/Users/king/_graft_avmps`, `graphify-out/GRAPH_REPORT.md`), and live curated store counts.
2. Read `active_backfill_batch` in `references/md_ingestion_lock_registry.json` for the complete
   selected source set and its original hashes. Run
   `python3 lab/scripts/check_md_ingestion_guard.py --next-wave` for a current status-filtered view;
   that shrinking view does not remove completed, held, or partly processed sources from the goal.
   Use the same registry's intake receipts and findings ledger to distinguish source preservation,
   independent semantic review, scientific acceptance and demonstrated operational use.
3. Build a hash-verified source/context archive via
   `python3 lab/scripts/check_md_ingestion_guard.py --prepare-packet <track_id>` before dispatching
   any extraction subagent. The archive does not prove model consumption; use bounded reads with
   explicit whole-document coverage and synthesis. Register MD/TXT backfill through the existing
   research-session API with `configuration.policy_version: cpcs-source-extract/1.5`, then read and
   submit the advertised `1.2` packets. Inspect source-wide disposition closure separately from
   semantic quality and canonical compiler usefulness. Never treat legacy selected-packet readiness
   as complete paper extraction.
4. Route subagents strictly by the `ADR-024` 4-LLM-role law (`LLM #1` High-Reasoning Document Analyst,
   `LLM #2` Fast Parallel Section Extractor, `LLM #3` Knowledge Integrator, `LLM #4` Application
   Curator, plus deterministic Python gates in `validate.py`, `curate.py`, and `sync_repo.py`).

Read [references/upstream-methods.md](references/upstream-methods.md) only when changing this skill
or its control-plane design.
