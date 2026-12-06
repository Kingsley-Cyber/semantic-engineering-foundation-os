---
type: Architecture
title: "Code planning, continuous ideation, knowledge lifecycle, and context delivery"
description: "Deliverables 14 to 17: graph-informed planning with consequence discovery, idea intake and reconciliation, the knowledge-engineering lifecycle, and bounded context packages."
tags: [sef, architecture, planning, ideation, knowledge, context]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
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
  - id: S8
    title: "Owner: prompt index, OKF, contexts, dates"
    url: ../sources/2026-12-04_S8_owner-prompt-index-okf-contexts-dates.md
  - id: S9
    title: "Compose an agent control plane (external proposal)"
    url: ../sources/2026-12-04_S9_compose-agent-control-plane-proposal.md
x-deliverables: [D14, D15, D16, D17]
x-documents: [W-plan, W-implement, W-idea-intake, W-knowledge-integration, C-intake, K-change, K-context-package, OP-idea, OP-change-propose, OP-context, OP-understand, RG-knowledge, CON-consequence, CON-execplan, PR-consequence-discovery, CQ-intake-notify, CQ-intake-withdrawn, CQ-intake-near-duplicate, CQ-intake-cross-session-approval, CQ-search-index-derived]
---

# Deliverable 14: architectural code planning

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

Workflow `W-plan` uses `OP-context` and `OP-impact` before any code is written ([^S7] §14).

| Step | What happens | Graph use |
|---|---|---|
| 1. Name the targets | The task is tied to node IDs (requirement, component, contract). | `show` |
| 2. Load context | A bounded package for each target. | `context` |
| 3. Find the blast radius | Consumers, dependents, documents and evidence the change touches. | `impact` |
| 4. Find consequences | Responsibilities the decision implies, each classed. | `implies` edges |
| 5. Pick depth by risk | Low: context only. Medium: impact plus tests named in the plan. High (contract, vocabulary or public interface): a design note and the owner's decision first. | contract and interface kinds |
| 6. Write the ExecPlan | Self-contained: goal, requirements, contracts, steps, evidence to produce, stop conditions. A fresh agent can continue from it alone (`CON-execplan`). [^S1] | IDs in the plan |
| 7. Implement in slices | `W-implement`: one slice, then `evidence run`, then checkpoint. | `evidence run`, `ladder` |

## Planning levels

S7 §14 asks for planning at ten levels. Each level starts from a different node kind and picks its
depth by the risk rule above:

| Level | Starts from | Default depth |
|---|---|---|
| Overall product architecture | Goals, Components | high: owner decision |
| Subsystem architecture | one Component and its contracts | high |
| Feature design | Requirement | medium |
| Component implementation | Component | medium |
| Interface change | Contract of type `interface`, Operation in set `public` | high |
| Schema change | Contract of type `structural` | high |
| Knowledge integration | Concept, Skill | low to medium |
| Refactoring | Code nodes (extracted) | medium; behavior evidence first |
| Migration | Contract plus baseline version | high |
| Defect repair | Code node plus failing evidence | low to medium |

## Consequence discovery

[^S7] ends by naming its central principle: one decision reveals several downstream
responsibilities, and the graph should capture them without assuming each needs its own component
(`CON-consequence`). Each consequence is a node with a class:

| Class | Count | Example |
|---|---|---|
| necessary | 27 | `CQ-tool-pin-inventory`: integrated tools need a pinned version and inventory |
| optional | 4 | `CQ-graph-sqlite`: SQLite once one JSON file is too large |
| speculative | 2 | `CQ-graph-gnn`: graph neural networks or GraphRAG |
| unnecessary | 2 | `CQ-graph-db-server`: a graph database server |

A necessary consequence names what covers it (`covered_by`) or `gaps` lists it. Today 12 are
uncovered. A consequence is flagged by `impact` only when the decision that implies it changes, not
when something upstream of that decision changes.

# Deliverable 15: continuous ideation and change reconciliation

Workflow `W-idea-intake` (operations `OP-idea`, `OP-change-propose`; component `C-intake`;
contract `K-change`). [^S5] wants new ideas routed through a change inbox with graph analysis;
[^S6] says only the affected plan may change and active work must never be silently disrupted.

| Step | What happens | Who decides |
|---|---|---|
| 1. Capture | The owner's words are stored verbatim with an ID. The active plan is not touched. | nobody: always happens |
| 2. Classify | new idea, clarification, new requirement, correction, extension, breaking change, experiment, future opportunity, or **withdrawn** | model proposes |
| 3. Detect duplicates | Compare by normalized content, not bytes (a re-send with one extra blank line is the same input). | code |
| 4. Analyse | `impact` on the nodes the idea touches; consequences it implies. | code + model |
| 5. Choose a response | S7's six: continue current work; integrate at a safe checkpoint; pause affected work; revise the plan; preserve for later; request owner approval. An experiment runs in its own worktree. An explicit owner correction always wins over the pinned plan. | model proposes, owner decides |
| 6. Revise the plan | A revision with a version bump and a change-log line. | owner approves |
| 7. Notify | Running agents re-read the plan revision at their next checkpoint. | kernel hook |

### What this repository does today, by hand

Every owner input gets an `I-###` row in `development/IDEAS.md`, then a plan version bump and a
change-log line. Long inputs become a new source; prompts get a `PROMPT-###` record with a hash and
a run list ([^S8] asked for the prompt index). Three cases from these sessions shaped the design:

| Case | Rule it produced |
|---|---|
| A prompt for another project arrived here and was withdrawn. | `withdrawn` is a change kind; withdrawn material is removed and the withdrawal is logged (`CQ-intake-withdrawn`). |
| The same mission arrived twice more, once with one extra blank line. | Near-duplicate detection; re-sends are logged as runs, not new sources (`CQ-intake-near-duplicate`). |
| An approval was given in a forked session. | Approvals are recorded with the session they came from and carried back (`CQ-intake-cross-session-approval`). |

### Reconciliation mechanics

| S7 asks to investigate | Design |
|---|---|
| Worktrees | `git worktree add` (integrated operation) for experiments and parallel agents; reconciliation happens at merge, after review. |
| Versioned plans | The plan carries `plan_version`; each approved revision bumps it and adds a change-log line; git keeps every version. |
| Change inboxes | `IDEAS.md` here; `K-change` records in projects (`OD-16`). |
| Task state for parallel agents | ExecPlans for one agent; Beads (ready queue, atomic claims) as an optional adapter when several agents work at once (decided, D-009; trial in P4, auto-push off). Task state says who does what next; intent, decisions and evidence stay in records (`CQ-taskdb-boundary`). [^S9] |
| Notifications | The plan version is part of session state. At each checkpoint and at SessionStart, the kernel compares the recorded version with the current one and injects the change-log lines in between. No pasted master prompt is needed. |
| Safe reconciliation boundaries | A checkpoint: after a slice's evidence is recorded and before the next slice starts. |

`OD-16` decides whether project repos keep change records in SEF's own format or in OpenSpec.

# Deliverable 16: knowledge-engineering lifecycle

Workflow `W-knowledge-integration`. Knowledge is written under contracts that say when, how, why and
where it applies. [^S4]

## The fifteen dimensions of a knowledge unit

S7 §16 lists the dimensions each meaningful knowledge addition should preserve. In an OKF unit they
map to frontmatter fields and graph edges, so code can check that required ones are present and the
model judges whether they are right:

| Dimension | Where it lives |
|---|---|
| What it is; why it matters; how it works | body sections (required) |
| When and where it applies | `x-applies-when`, `x-applies-where` (required) |
| What it enables; complements; conflicts with | `enables`, `complements`, `contradicts` edges |
| What depends on it | inverse `requires` edges (computed, not authored) |
| How it can be expressed; operated on | `x-representations`; linked operations and skills |
| Creative and technical possibilities | body section (optional) |
| Limitations | body section (required) |
| Evidence | `sources` and footnotes; `validates` edges from evidence |
| Maintenance implications | `x-maintenance` (optional) |

These field names were proposed for P7. *As built:* the five P7 draft cards use `x-applies-when`,
`x-applies-where` and `x-representations`; none uses `x-maintenance` yet. Known relations speed up
discovery but never limit the model: a new relation the model proposes is recorded as `inferred`
until checked.

## Lifecycle

| Stage | What happens | Check |
|---|---|---|
| Capture | Inputs stored verbatim with a body hash. | hash on every compile |
| Extract | Claims with quotes (local model allowed). | quote found in source by code |
| Consolidate | Claims become requirements, concepts or decisions. | unconsolidated requirement claims are gaps |
| Author | An OKF unit with sources and footnotes, in `knowledge/_drafts/` with `status: draft`. | OKF validator |
| Promote | Owner moves it to `knowledge/_canon/` with `status: stable`. | owner decision |
| Apply | Skills and context packages point at it. | `documents` and `references` edges |
| Learn | Repeated failures become lessons; recurring lessons become checks (goal G7). | a new check with a test |
| Supersede | A newer unit `supersedes` an older one; nothing is edited silently. | `supersedes` edge |

Two rules guard canon. Research results and inventions made for one request stay drafts until the
owner promotes them; model-made content stays `inferred` until checked. Known failure modes are
knowledge too: today they are `Risk` nodes; in P9, repeated failures become lessons and recurring
lessons become checks.

One approved unit produces four views without extra authoring: search (its text, indexed by the
project's search tool), graph (its node and edges after `compile`), capability (the skills and
operations linked to it), and LLM context (it enters context packages through its edges).

New knowledge extends what agents can do **without changing the runtime**: a new concept is a
`Concept` node, a new technique is a skill under `K-skill`, and the workflow needs only `C-records`
([queries view](views/queries.md), Q10).

# Deliverable 17: graph-assisted context delivery

Contract `K-context-package`, produced by `C-query`. [^S6] asks for context delivery that avoids
repeated full-repository exploration. [^S8] asked how to think and plan around contexts.

## How a package is built

1. Start from the target node: its statement or responsibility.
2. Add its direct relations, ranked by each relation's context priority (3 first).
3. Add a second hop only through the target's own dependencies, and only their priority-3
   contracts and components.
4. Leave out source claims and functions; `why` reaches them when needed.
5. Cut at the budget. Ties break by ID, so the same graph always gives the same package.
6. Add the top of the `why` chain and the paths of the files that hold deeper truth.
7. Report an estimated token count.

Measured on this repository: `context C-intake --budget 16` gives 16 items in about 640 tokens.
Reading `PLAN.md` alone is about 11,000 words.

## Which retrieval method, when

S7 §17 asks to compare methods and not assume the graph always wins. They cooperate; each is the
first choice for a different question:

| Method | Best for | Weak at | In SEF |
|---|---|---|---|
| Lexical search (`rg`) | exact names, error strings, one known symbol | meaning, synonyms | always available; agents use it directly |
| Code indexing (graft, codegraph) | callers, callees, blast radius in code | intent, documents | one tool after `OD-17`, through `C-adapters` |
| Graph traversal | why, impact across intent, contracts, docs and evidence | facts never recorded | `why`, `impact`, `context` |
| Keyword and semantic search over Markdown (QMD: BM25, embeddings) | finding knowledge by words or meaning | exact structure, provenance | not built; decided (D-013): QMD with BM25 first if P7's retrieval evaluation shows a need (`OD-30`); the index is derived and rebuildable [^S9] |
| Compact repository maps (Aider-style) | first orientation in an unknown repo | depth | reference design only |
| A full source excerpt or document | when the compact view is not enough | size | every context package lists the deeper files |

Freshness comes from input hashes (`check`). Incremental compile is optional: a full compile takes
about a second today (`CQ-graph-incremental`). Provenance is on every node and edge. Confidence is
the origin rank; model-inferred edges are marked. Incomplete extraction shows as gaps (for example,
Beads' partly parsed help), never as silence.

## Delivery rules

- A SessionStart hook injects only state, next action and the package for the active node, within
  the startup budget (acceptance A7, under about one second).
- Injected context is scoped to the current project (`CQ-kernel-hook-scope`; a hook injected
  another repository's results into this session).
- Role-specific packages (`context <id> --role reviewer`) are proposed, not built.

[^S1]: S1: self-contained execution plans a fresh agent can continue from the repository alone.
[^S4]: S4 R-S4-17: knowledge authoring contracts capture when, how, why and where knowledge applies.
[^S5]: S5 R-S5-30: route new ideas into a change inbox where graph analysis determines their consequences.
[^S6]: S6 R-S6-17, R-S6-18, R-S6-40: change only the affected plan; never disrupt silently; graph-based context.
[^S7]: S7 §8, §14, §15, §16, §17 and the closing principle of architectural consequence discovery.
[^S8]: S8, owner asks for a prompt index and how to plan around contexts.
[^S9]: S9: QMD with keyword retrieval first; Beads as operational task state.
