# ExecPlans in this repo

**Status: accepted** (D-015). An ExecPlan is a living, self-contained plan that a fresh Codex run can
follow with only this repository. The format is OpenAI's: "Using PLANS.md for multi-hour problem solving",
`articles/codex_exec_plans.md` in `openai/openai-cookbook` (MIT). Read that article for the full guidance.
This file states only what this repo adds. How runs use ExecPlans is in [CODEX_BUILD.md](CODEX_BUILD.md).

## Where

`development/execplans/EP-<nn>-<slug>.md`, one per phase or slice of a phase. `EP-00` is the smoke test.
During a build, exactly one ExecPlan has `state: active`; when every plan is `done`, none is (true since
2026-12-06, after EP-09). The active plan's branch is `codex/<EP-id>`, created from the current `HEAD` (the
previous ExecPlan's branch), so plans stack without waiting for merges.

## Required sections (from the cookbook)

Purpose / Big Picture · Progress · Surprises & Discoveries · Decision Log · Outcomes & Retrospective ·
Context and Orientation · Plan of Work · Concrete Steps · Validation and Acceptance · Idempotence and
Recovery · Artifacts and Notes · Interfaces and Dependencies.

Progress is the only checklist. Each item carries a UTC time when it is checked.

## Frontmatter this repo adds

These are the ExecPlan fields from `PLAN.md` §5.3. The IDs are graph IDs, so `python3 tools/sef_graph.py why <id>` works on them.

```yaml
---
id: EP-02
phase: P2
objective: "Kernel v0: preflight, init, checkpoint, check, snapshot, and hooks for both hosts"
state: active            # draft | active | blocked | done
requirements: [REQ-durable-state-on-disk]
authority: [D-011]       # accepted decisions this plan relies on
blocked_by: []           # open decisions the owner must answer first (OD-33); owner steps never block (D-026)
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph
stop_conditions: [see CODEX_BUILD.md]
next_action: "the next unchecked Progress item, in one line"
---
```

## Rules

1. **Self-contained.** No step depends on chat history.
2. **One verified step, one commit.** The Progress line goes in the same commit, so a killed run restarts
   cleanly (`CQ-runner-restart-safe`).
3. **Proof by command.** Evidence is written only by `python3 tools/sef_graph.py evidence run`. A phase is
   done when its acceptance evidence is fresh, not when its Progress list is full.
4. **Decisions.** An open decision that blocks a step follows `OD-33`. Codex writes only `assistant` rows in
   `DECISIONS.md` and lists them in the Decision Log; it never writes `accepted`.
5. **No gaming.** A test, threshold or check is never weakened, skipped, xfailed, hardcoded or mocked away to
   pass. A test written in the current ExecPlan may be corrected when its assertion stays at least as strict;
   record the before, after and reason under Surprises & Discoveries. This includes a fixture or expected value
   that does not match the documented behavior, and it needs no new approval. Tests and checks from earlier plans or
   from `main` change only as D-028 allows: setup, fixture, path or environment handling, with every assertion
   unchanged. Pre-existing and machine-caused failures use a before-and-after gate. A step that fails twice gets
   another approach, then is marked blocked while the rest of the plan goes on (D-028, `AGENTS.md`). An earlier
   assertion that contradicts accepted `PLAN.md` text is replaced by an equally strict check that matches it; an
   acceptance that still fails after the allowed attempts is recorded as partial or failed, queued for owner
   review, and the build continues (D-045, `AGENTS.md` cases 5 and 6).
6. **Scope.** Writes stay inside this repo and its scratch folders. A step outside it, or any step only the owner
   can do, goes into `OWNER_STEPS.md` with exact commands, a check and the undo. It never stops the build (D-026):
   when everything Codex can do is verified, mark the plan `done`, write the next ExecPlan and mark it `active`.
   A phase needs the previous phase's in-repo deliverables, not its owner steps.
