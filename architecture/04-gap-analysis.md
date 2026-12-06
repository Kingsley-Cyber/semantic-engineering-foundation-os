---
type: Architecture
title: "Architectural gap analysis"
description: "Deliverable 6: what the earlier proposals (S1–S6) left out, and what this package does about each gap."
tags: [sef, architecture, gaps]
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
  - id: S5
    title: "Architecture intelligence graph proposal"
    url: ../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
  - id: S6
    title: "Upstream reuse proposal"
    url: ../sources/2026-12-04_S6_upstream-reuse-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D6]
x-documents: [CON-consequence]
---

# Architectural gap analysis

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

Each earlier proposal solved part of the problem. This table lists what each one left open, how the
gap was found, and where the package now addresses it. "Found by" says whether the gap came from
reading the proposals or from running something this session.

## Gaps in the proposals

| # | Gap | In | Found by | Addressed by |
|---|---|---|---|---|
| 1 | The graph was named, but its relationships had no defined meaning for change, explanation or context. | [^S5] | reading | Four rules per relation in the vocabulary ([graph doc](03-graph.md)); tests prove `requires` propagates and `complements` does not. |
| 2 | No closed-world check on the graph itself: a typo or a dangling link would pass silently. | [^S5] [^S6] | reading | Compiler fails on unknown kinds, relations, endpoints and IDs; 23 tests, most of them planted negatives. |
| 3 | No provenance for what was extracted from the conversation. | [^S1] [^S5] | reading | Register with code-checked quotes; model output marked `inferred` ([register doc](02-register.md)). |
| 4 | Upstream commands were assumed, not checked against installed versions. | [^S6] | running `--help` | Inventories per pinned version; the compiler checks each integrated operation against its inventory. Gitleaks 8.30.1 lists no `detect` command. |
| 5 | Evidence was a claim or a file path, not tied to the content it proved. | [^S1] [^S4] | reading | Evidence enters only by `evidence run`, which hashes its subjects; it turns stale when a subject changes. |
| 6 | "Done" was one state. | [^S1] [^S6] | reading | Non-compensatory completion ladder: authored → implemented → integrated → verified → compatible → accepted. |
| 7 | Registries multiply: S7 lists more than twenty, each a sync burden. | [^S7] | reading | About eight authored sources; every other registry is generated ([registries doc](06-registries-and-operations.md)). |
| 8 | Nothing said which document goes stale when something changes. | [^S5] | reading | `x-documents` frontmatter plus `impact` lists the documents to review. |
| 9 | Idea intake: S5 builds a change inbox, S6 says use OpenSpec. The proposals never decided. | [^S5] [^S6] | register tension check | Kept visible as `OD-16`; intake contract `K-change` works with either backend. |
| 10 | Recovery leaned on host features (PreCompact, thread goals) that not every host exercises. | [^S1] [^S3] | checking Codex | Host-independent kernel contract; re-anchor at SessionStart; PreCompact optional (`CQ-kernel-no-precompact`). |
| 11 | Decisions had no way to surface the work they imply. | [^S7] | reading | Consequence nodes classed necessary / optional / speculative / unnecessary; a necessary one with no owner is a gap. |
| 12 | Session failures were not modelled: forks holding approvals, withdrawn prompts, near-duplicate re-sends, hooks injecting another repo's results. | none | this session | `CQ-intake-cross-session-approval`, `CQ-intake-withdrawn`, `CQ-intake-near-duplicate`, `CQ-kernel-hook-scope`. |
| 13 | Platform assumptions: a TOML manifest needs `tomllib` (Python 3.11+); this machine has 3.9.6. | [^S4] | running Python | `uv run` with a pinned Python (`CQ-toml-python`); the prototype stays 3.9-compatible; `OD-4` still open. |
| 14 | Model extraction was trusted as is. | none | running the extraction | Quotes checked by code; owner text curated; rejected items kept with a reason (`CQ-owner-text-curation`). |
| 15 | Tool installers and telemetry were not reviewed. | [^S6] | reading `--help` | `CQ-tool-telemetry` (graft has a telemetry command), `CQ-tool-installer-review` (graft init writes hooks into agent configs). |
| 16 | Three code-graph tools are already installed and a fourth was proposed. | [^S6] | checking the machine | `OD-17` bake-off, keep one (`RK-tool-overlap`). |

## Gaps this package still has

These are not closed. They are listed so the design does not hide them.

- `evidence.yaml` can still be edited by hand; only convention stops it (`CQ-evidence-tamper`).
- No hook enforces any of this yet; the kernel is phase P2. *As built:* EP-02 built the kernel hooks for
  projects. This repo has no `foundation.toml`, so CI runs its checks instead.
- The graph prototype is one Python file. It has not run on Linux or Windows. *As built:* CI runs it on
  Linux (Python 3.9 and 3.11); Windows is untested.
- Whether agents actually read and follow context packages has not been measured (`RK-agents-ignore`).
  *As built:* in the A11 comparison (EP-05) both graph-enabled planners chose plain exploration, so the risk stands.
- Conversation turns cited by S7 are missing from `sources/` (evidence gap E-1).

The full list, with risks and assumptions, is in [open items](13-open-items-and-adversarial.md).

[^S1]: S1, harness engineering proposal.
[^S3]: S3, Claude's diagnosis and design.
[^S4]: S4, agent-ready baseline proposal.
[^S5]: S5, architecture intelligence graph proposal.
[^S6]: S6, upstream reuse proposal.
[^S7]: S7 §8 consequence reasoning, §10 registry architecture.
