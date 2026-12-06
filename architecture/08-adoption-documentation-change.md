---
type: Architecture
title: "Reverse engineering, documentation architecture, and change capture"
description: "Deliverables 11, 12 and 13: adopting an existing repository, the three documentation layers, and the workflow that keeps documents in step with changes."
tags: [sef, architecture, adoption, documentation, change-capture]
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
x-deliverables: [D11, D12, D13]
x-documents: [C-adapters, C-docs, W-adopt, W-change-capture, OP-adopt, OP-drift, OP-capture, OP-docs-sync, RG-docs, PR-intent-is-not-rewritten-to-fit-code]
---

# Deliverable 11: reverse engineering and adoption

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S7] §11 asks SEF to recover the architecture of a repository that already exists, without
breaking what works. [^S1] adds: compare against the original working workflow before promoting
anything new.

## Workflow `W-adopt` (operation `OP-adopt`, component `C-adapters`)

| Step | Who | What happens | Output |
|---|---|---|---|
| 1. Map roles | code, then owner | Find the repo's existing files for each role (entry instructions, state, plan, decisions, evidence). Map them in the manifest; never rename. | role-to-file map in `K-foundation` |
| 2. Extract | code | Adapters extract structure: one code-graph tool for symbols and calls, Python `ast`, Markdown links, `x-documents`, git history. Each fact carries tool, version and input hash. | `K-adapter-output`, origin `extracted` |
| 3. Characterize | code | Run the repo's own tests and checks through `evidence run` before any change, so current behavior has hashed evidence. | baseline evidence |
| 4. Recover intent | model, then owner | The model drafts requirements and components from READMEs, docs and code, all marked `proposed` and `inferred`. | draft intent records |
| 5. Compare | code | Intended vs implemented vs observed (`OP-drift`): requirements with no code, code with no requirement, documents that no longer match. | drift list in `gaps` |
| 6. Decide | owner | Accept, correct or reject the drafts. Only accepted items gain `accepted_by`. | decisions |

### Authority boundaries

- Extracted facts never become intent by themselves. A function existing does not mean a
  requirement is met (`PR-tool-presence-is-not-understanding`).
- Existing governance files stay the governing contracts of that repository. [^S1]
- Nothing is renamed or moved during adoption. A later, separate change may do that.

### What exists today

This repository already runs steps 2 and 5 on itself: `compile` extracts the plan's tables, every
Markdown link, `x-documents`, and Python functions and calls, and `gaps` reports the differences.
Steps 1, 3, 4 and 6 as an automated flow are not built; `OP-adopt` is proposed. *As built:* EP-04 ran
adoption with reviewed patches (`development/adoption/`), and `OP-drift` became `sef drift` (EP-09), which
compares observed receipts with explicit expectations.

# Deliverable 12: documentation architecture

Documentation is a permanent subsystem, not a final step ([^S7] §12). Three layers, with different
authority:

| Layer | Examples | Written by | Authority |
|---|---|---|---|
| Foundation | this package, skill documentation, baseline guides | SEF maintainers | describes SEF itself |
| Project (authored) | `AGENTS.md`, plan, decisions, ideas, requirement and contract records, OKF knowledge | owner and agents | the project's truth |
| Generated | `architecture/views/`, `architecture/registries/`, future CLI reference | `compile` only | none: always rebuilt from records |

Rules:

1. **Authored documents declare what they explain** with `x-documents: [node IDs]` in their
   frontmatter. The compiler turns each into a `documents` edge and fails on an unknown ID.
2. **Generated documents are marked** (`generated: true` plus a note at the top). `check` fails when
   one differs from what `compile` would write, so a hand edit cannot survive.
3. **Documentation never rewrites intent to match code**
   (`PR-intent-is-not-rewritten-to-fit-code`). When code and intent disagree, the disagreement is a
   gap for a person to decide.
4. **One format for knowledge:** OKF v0.3 Markdown (frontmatter, `sources`, footnotes that resolve
   to sources, `index.md` and `log.md` per bundle, no wikilinks). `prompts/` and this package are
   OKF bundles checked by the owner's validator.
5. **The ladder's first rung is "authored":** a component that no document explains cannot be
   "implemented" on the ladder, however much code exists.

The [documentation view](views/documentation.md) lists every document and the nodes it explains.

# Deliverable 13: change capture and documentation sync

Workflow `W-change-capture` (operations `OP-capture` and `OP-docs-sync`, component `C-docs`).
[^S5] asks that every change leave a record of what changed, why and what it affected.

| Step | Command | Today |
|---|---|---|
| 1. Recompile | `compile` | works |
| 2. Find what changed | `impact <id>` per changed node; diff mode maps changed files to their `Code` and `Doc` nodes first | node mode works; diff mode not built. *As built:* in projects, `sef impact PATH` maps a changed file to its consumers (EP-05) |
| 3. Documents to review | the `Doc` nodes in the impact result, plus documents that explain the changed node | works ([queries view](views/queries.md), Q7) |
| 4. Regenerate generated docs | `compile` | works |
| 5. Re-run evidence | `evidence run` for each stale record (`gaps` lists them) | works by hand |
| 6. Record the change | a capture entry: what changed, why, impact, documents touched, evidence run, what is unresolved | format not built (`K-change`, `OD-16`). *As built:* `sef change propose` records an OpenSpec change with SEF impact (EP-06) |

The rule that makes this cheap: an agent never searches for documents to update. The graph lists
them. An authored document listed for review is read by a person or agent who decides whether it
still holds; the system does not rewrite it.

[^S1]: S1: existing governance stays governing; compare against the original workflow before promoting.
[^S5]: S5, change records and three views of architectural truth.
[^S7]: S7 §11 reverse engineering, §12 documentation subsystem, §13 continuous documentation capture.
