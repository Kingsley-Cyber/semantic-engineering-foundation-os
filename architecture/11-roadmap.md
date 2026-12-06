---
type: Architecture
title: "Implementation sequence and dependency-aware milestones"
description: "Deliverable 21: phase order with prerequisites, what each phase proves, the open decisions that block it, and what P0b changed."
tags: [sef, architecture, roadmap]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S5
    title: "Architecture intelligence graph proposal"
    url: ../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D21]
x-documents: [P0, P0b, P1, P2, P3, P4, P5, P6, P7, P8, P9, OD-31, CQ-execplan-per-phase, CQ-owner-gates-in-runs]
---

# Implementation sequence

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

The phases are extracted from `PLAN.md` §9, which stays the authority. Their prerequisites are
edges in `architecture/graph/planning.yaml`; the [planning view](views/planning.md) draws the order
and lists what each phase proves. [^S7] §23 asks for a concrete, dependency-aware sequence.

## Order and gates

| Phase | Needs first | Blocked by decisions | Proves | Why here |
|---|---|---|---|---|
| P0 Plan | — | — | — | done; ideas keep arriving |
| P0b Architecture package | P0 | — | A14 | this package |
| P1 Harness under git | P0 | — | — | everything later installs from one versioned home |
| P2 Kernel v0 | P1 | — (`OD-7`, `OD-8` decided, D-019) | A2, A7 | compaction loss is the most costly failure today |
| P3 Baseline v1.0.0 | P2 | — (`OD-18`, `OD-4` decided, D-019) | A3 | a baseline without a working kernel would ship an empty promise |
| P4 Adopt continuity | P2 | — (`OD-19` decided, D-009: optional Beads trial, auto-push off) | A1, A8 | proves the kernel on a real repo before the graph is built out |
| P5 Graph v0 | P4, P0b | — (`OD-17`: bake-off decides, D-020) | A11, A13 | the graph must earn its place against plain file reading |
| P6 Complete cycle | P5, P3 | — | A9, A10 | one full cycle proves more than many schemas [^S5] |
| P7 Knowledge seed | P3 | — | A4 | needs the baseline's knowledge module |
| P8 Audit and upgrade | P3, P4 | — | A5, A6 | needs a baseline version and an adopted repo |
| P9 Observed view and learning | P6 | — | A12 | needs a full cycle to observe |

The critical path to a usable foundation is P1 → P2 → P4. The graph work (P5) waits for P4 so that
continuity, the problem the owner feels every day, is fixed first.

## What P0b changed in the roadmap

| Change | Reason |
|---|---|
| A graph prototype exists already (`tools/sef_graph.py`), compiled over SEF's own records. P5's query part (`why`, `impact`, `context`, `gaps`, `ladder`) is partly done; P5 now ports it into a real project and adds the code-graph adapter. | S7 asked for the queries to be demonstrated, which needed a working compiler. |
| Graph storage is one JSON file, not SQLite, until size demands it (`OD-12`). | About 1,000 nodes compile in about a second. |
| Ideas and decisions were **not** moved into new record files (P0b's original wording, `OD-22`). The compiler extracts them from the existing Markdown tables instead. | No second copy to keep in sync; the tables stay the authority. |
| New necessary work found while building: hook scoping, near-duplicate intake, withdrawn changes, fork approvals, evidence tamper detection, per-tool help parsing. | Observed this session; each is a `CQ-*` node. |

## Who builds: Codex, unattended (I-073; accepted: D-015…D-018)

The owner wants Codex to build this plan end to end and commit to GitHub. `development/CODEX_BUILD.md`
turns each phase into ExecPlan runs (`development/PLANS.md`). P2, P3 and P5–P7 can run without the owner
once their blocking decisions are made. P1's link step, P4 and P8 write outside this repo, and P9 needs
real use over time, so those stop for the owner (`OD-31`). The first run is the EP-00 smoke test: CI, a
pushed branch, a PR and a kill-and-restart check.

*As built:* D-026 changed the owner gates: owner steps went into `development/OWNER_STEPS.md` and
never stopped the build. Codex ran EP-00…EP-09 to `done` in 23 launcher runs (`PLAN.md` §9.2).

## Milestone rule

Each phase ends with proof, recorded through `evidence run`, not with a status word. [^S1] A phase
whose acceptance evidence is stale is not done.

## Next three actions (2026-12-04)

1. Owner reviews this package and the open decisions listed in
   [open items](13-open-items-and-adversarial.md), most urgently `OD-16`, `OD-17`, `OD-7`, `OD-8`.
2. P1: move the harness under git (needs the owner's go-ahead: it changes files outside this repo).
3. P2: kernel hooks on a scratch repo, with the four P2 proofs.

*As built:* all three happened. The owner settled the blocking decisions (D-019, D-020); EP-01 moved the
harness under git (the live link is OS-2); EP-02 built the hooks. The current next action is in
`development/SESSION_STATE.md`.

[^S1]: S1: evidence over assertions; compare against the original workflow before promoting.
[^S5]: S5 §11: one proven complete cycle proves more than many schemas and skills.
[^S7]: S7 §23, deliverable 21.
