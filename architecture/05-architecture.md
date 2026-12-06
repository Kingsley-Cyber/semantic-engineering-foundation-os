---
type: Architecture
title: "Refined architecture specification and repository organization"
description: "Deliverables 7 and 22: the thirteen components, their contracts and boundaries, and how the foundation repo and a project repo are laid out."
tags: [sef, architecture, components, contracts]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S3
    title: "Claude diagnosis and design"
    url: ../sources/2026-12-04_S3_claude-diagnosis-and-design.md
  - id: S4
    title: "Agent-ready baseline proposal"
    url: ../sources/2026-12-04_S4_agent-ready-baseline-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D7, D22]
x-documents: [C-records, C-vocab, C-compiler, C-query, C-kernel, C-intake, C-evidence, C-adapters, C-opreg, C-docs, C-cli, C-skills, C-baseline, K-record, K-vocabulary, K-graph, K-session-state, K-foundation, K-evidence, K-operation, K-context-package, K-change, K-adapter-output, K-skill, PR-simplicity, PR-reuse-connect-own-little]
---

# Refined architecture specification

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

## Shape in one paragraph

S7 §7 asks for the selected design and each part's responsibilities. [^S7]
Authored records are the only authority. One compiler turns them, plus facts extracted by adapters,
into a graph and generated views. A query engine answers questions over that graph. Around it sit a
continuity kernel (hooks and session state), an intake for owner ideas, an evidence ledger, a
documentation tracker, an operation registry, a thin CLI, a skills library and a baseline for
distribution. Code owns mechanics; the model owns meaning; the owner owns decisions. [^S3]

The [architecture view](views/architecture.md) draws the dependencies; the
[component registry](registries/components.md) lists each component's requirements, contracts and
completion level, generated from `architecture/graph/architecture.yaml`.

## Components

| ID | Responsibility | Does not | Depends on | State |
|---|---|---|---|---|
| `C-records` | Holds authored truth: sources (verbatim, hashed), ideas, decisions, plan tables, requirements, contracts, prompts, knowledge. | Hold anything generated. | — | exists (records in this repo) |
| `C-vocab` | One file defining node kinds, relations (endpoints, impact, why, context), statuses, origins. | Get copied into a second schema. | — | in use (`graph/vocabulary.yaml`) |
| `C-compiler` | Validates records closed-world; writes `graph.json`, views and registries; same inputs give the same output. | Write anything when a record is invalid. | `C-vocab`, `C-records` | in use (`tools/sef_graph.py`; CI since EP-00) |
| `C-query` | Answers `why`, `impact`, `context`, `gaps`, `ladder`; assembles bounded context packages. | Read files the graph does not point to. | `C-compiler` | in use for SEF's graph; project queries in `kernel/graph.py` (EP-05) |
| `C-kernel` | Hooks and session state that survive compaction and new sessions; host-independent contract with per-host adapters. | Depend on one host's hook (PreCompact is optional). | `C-records` | built (EP-02: `kernel/sef.py`, hooks); Claude live proofs open (OS-3) |
| `C-intake` | Captures owner ideas verbatim, classifies, runs impact, proposes a plan revision, notifies agents at the next checkpoint. | Change the active plan without an approved revision. | `C-query`, `C-records` | built as `sef change propose` with OpenSpec (EP-06) |
| `C-evidence` | Records evidence only by running commands against hashed subjects; marks stale evidence; computes the ladder. | Accept a typed-in claim as evidence. | `C-records` | in use (`evidence run`); project receipts through `sef observe` (EP-09) |
| `C-adapters` | Brings in extracted facts with tool, version and origin: code structure, Markdown links, Python `ast`, `--help` inventories, git history. | Decide meaning; treat a tool's output as authority over records. | — | partial (links, `ast`, inventories); code graph through code-review-graph (EP-05) |
| `C-opreg` | Keeps curated operation records apart from extracted upstream inventories; generates help; detects upstream drift. | Wrap every upstream command (`CQ-cli-wrap-all` is unnecessary). | `C-adapters` | partial (records + inventory check) |
| `C-docs` | Tracks what each document explains; lists documents a change makes possibly stale; regenerates generated docs. | Rewrite authored intent to match code (`PR-intent-is-not-rewritten-to-fit-code`). | `C-query` | partial (`x-documents`, impact) |
| `C-cli` | One thin public `sef` interface; every command has an operation record before it exists. | Hold logic of its own. | `C-query`, `C-opreg` | partial: `sef` built (EP-02…EP-09); 8 commands have no operation record, and `impact` and `context` differ from theirs ([REPO_AUDIT](../development/REPO_AUDIT.md) O1, O2) |
| `C-skills` | Agent Skills that teach the workflows; skills point at records. | Hold project truth. | — | under git (EP-01); universal skills added (EP-03); grows through `tools/harness_inventory.py` (D-049); linked live from `~/.sef-hub` (OS-2) |
| `C-baseline` | Versioned project template, manifest, install on macOS, Linux and Windows, reviewed upgrades, fleet audit. | Overwrite project decisions on upgrade. | `C-kernel`, `C-skills` | built (EP-03, EP-08: `baseline/` 1.1.0); Windows untested |

*As built (2026-12-06):* the State column shows the built state. Every component stays `proposed` until the
owner accepts it.

Every component fulfills at least one requirement; `why <component>` shows the chain to goals and
source quotes, and `gaps` would list a component with no reason.

## Contracts

| ID | Type | Governs | Owner | Consumers |
|---|---|---|---|---|
| `K-record` | structural | OKF v0.3 frontmatter for Markdown; id/kind/title/status for YAML; provenance tag | `C-records` | `C-compiler` |
| `K-vocabulary` | semantic | `vocabulary.yaml`: meaning, endpoints and propagation of every kind and relation | `C-vocab` | `C-compiler`, `C-query`, `C-adapters` |
| `K-graph` | structural | `graph.json`: meta (vocabulary version, input hashes, counts), nodes, edges with status and origin | `C-compiler` | `C-query`, `C-docs`, `C-cli`, `C-intake` |
| `K-session-state` | semantic | `SESSION_STATE.md`: plan revision, what is authorized, done with evidence, unverified, next action, stop conditions | `C-kernel` | `C-kernel`, `C-skills` |
| `K-foundation` | structural | project manifest: baseline version, role-to-file map, modules, pinned tools, overrides (format: `OD-4`) | `C-baseline` | `C-kernel` |
| `K-evidence` | structural | `evidence.yaml`: command, exit, UTC time, host, subject hashes, output tail, what it validates | `C-evidence` | `C-compiler` |
| `K-operation` | operation | operation fields from S7 §9: purpose, owner, set, tool and version, inputs, side effects, exit codes, idempotency, recovery | `C-opreg` | `C-compiler`, `C-cli` |
| `K-context-package` | interface | what an agent receives: node, why, constraints, contracts, dependencies, docs, evidence freshness, open decisions, deeper paths, token estimate | `C-query` | `C-kernel`, `C-skills` |
| `K-change` | semantic | an idea or change: owner words, kind (including `withdrawn`), class, affected nodes, response, plan revision | `C-intake` | `C-records` |
| `K-adapter-output` | interface | extracted nodes and edges with tool, version and input hash | `C-adapters` | `C-compiler`, `C-opreg` |
| `K-skill` | interface | `SKILL.md` with name and description (Agent Skills standard) | `C-skills` | `C-baseline` |

A contract change is the main case for `impact`: `impact K-vocabulary` lists every consumer, the
code that implements them and the documents to review ([queries view](views/queries.md), Q6–Q7).

## Design choices and why

| Choice | Why | Alternative kept open |
|---|---|---|
| One JSON file for the graph | About 1,000 nodes compile in about a second; no server to run. | SQLite when one file is too large (`OD-12`). |
| YAML for authored graph records, Markdown tables where they already exist | No duplicate copies; the plan's tables stay the authority for goals, phases and decisions. | `OD-22`, `OD-23`. |
| Vocabulary as the only schema | One authority; a JSON Schema can be generated from it later. | LinkML only if it replaces the vocabulary (`OD-20`). |
| stdlib `unittest`, PyYAML as the only dependency | Runs with no install beyond PyYAML; PEP 723 header for `uv run`. | pytest later if needed. |
| Python 3.9-compatible prototype | System Python here is 3.9.6. | Decided (D-011): Python 3.11+ through `uv run` from P3 (`CQ-toml-python`). |

## Deliverable 22: repository organization

### This foundation repository (2026-12-04, before the build)

*As built:* the current layout is in [README.md](../README.md#layout).

```
semantic-engineering-foundation-os/
├── AGENTS.md  CLAUDE.md  README.md  PLAN.md
├── sources/          verbatim inputs, hashed (never edited)
├── prompts/          prompt index (OKF bundle)
├── development/      SESSION_STATE · IDEAS · DECISIONS
├── architecture/     this package (OKF bundle)
│   ├── graph/        vocabulary + authored YAML + inventories + evidence.yaml + graph.json (generated)
│   ├── register/     register.yaml (claims with checked quotes)
│   ├── views/        generated views
│   └── registries/   generated registries
└── tools/            sef_graph.py + tests
```

### Proposed foundation layout after P1–P3

```
├── skills/           Agent Skills (C-skills)
├── hooks/            kernel hooks per host (C-kernel)
├── baseline/         project template + migrations/<version> (C-baseline)
├── knowledge/        _canon/ (stable) and _drafts/ (draft) OKF bundles
└── tools/sef/        the compiler, queries and CLI as one package
```

`OD-3` (one repository or two) decides whether `baseline/` lives here or apart. *As built:* D-019 kept one
repository; hooks live in `kernel/hooks/`, and the CLI is `sef` plus the `kernel/` modules.

### A project repository on SEF

Reconciled with `PLAN.md` §5.3 [^S4]. A directory exists only when it has a purpose.

```
<project>/
├── AGENTS.md                 short entry; CLAUDE.md points at it
├── foundation.toml           K-foundation (format: OD-4)
├── development/              SESSION_STATE · DECISIONS · IDEAS or change records (OD-16) · plans
├── architecture/graph/       authored YAML records + evidence.yaml; graph.json generated
├── architecture/views/       generated (never edited)
├── .agents/skills/           repo-local skills
└── knowledge/                only for knowledge-driven projects
```

A simple project can adopt only `development/` and the kernel. The graph is a module, not a
requirement (see [adversarial pass](13-open-items-and-adversarial.md), question 5).

[^S3]: S3, Claude's diagnosis: the kernel stays simple code that owns mechanics; meaning belongs to the library.
[^S4]: S4, agent-ready baseline: project layout and modules.
[^S7]: S7 §7, refine the semantic engineering foundation; §9 operation fields.
