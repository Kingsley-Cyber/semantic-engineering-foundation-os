---
type: Architecture
title: "Worked end-to-end scenarios A to I"
description: "Deliverable 23: nine scenarios, each with owner experience, LLM behavior, software behavior, graph relationships, affected artifacts, authority boundaries and completion conditions; which parts ran for real."
tags: [sef, architecture, scenarios]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D23]
x-documents: [W-bootstrap, W-adopt, W-idea-intake, W-change-capture, W-knowledge-integration, W-resume, W-review, W-tool-update, W-upgrade]
---

# Worked end-to-end scenarios

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S7] §22 asks for nine scenarios, each told from seven angles. Each scenario below says what the
owner sees, what the model does, what code does, which graph relations carry it, what files change,
where authority stops, and how completion is observed. **Ran today** marks the parts that were
executed in this repository; everything else is design.

## A. Creating a new project

| Angle | |
|---|---|
| Owner | Says "initialize this project using my foundation" and describes the idea. |
| LLM | Drafts goals, requirements and a first plan, all `proposed`; asks only the decisions it cannot make. |
| Software | `sef init` (`OP-init`) renders the baseline (Copier), writes the manifest, installs hooks and skills, runs `compile`. |
| Graph | Goal ← `refines` ← Requirement ← `fulfills` ← Component; Phase `fulfills` Acceptance. |
| Artifacts | `AGENTS.md`, manifest, `development/`, `architecture/graph/*.yaml`, generated views. |
| Authority | The owner accepts goals and decisions; nothing is `accepted` without `accepted_by`. |
| Done when | `check` passes; a fresh agent explains the project correctly from the repo (acceptance A3). |
| Ran today | No (`W-bootstrap`, P3). This repository itself was set up by hand the same way. |

## B. Adopting an existing repository

| Angle | |
|---|---|
| Owner | Points SEF at a working repo; expects nothing renamed and nothing broken. |
| LLM | Drafts intent from READMEs, docs and code, marked `inferred`. |
| Software | `OP-adopt`: role map, adapters extract code and links, existing tests run through `evidence run`, `OP-drift` compares. |
| Graph | Code `implements` Component (extracted); Doc `documents` node; Evidence `validates` node. |
| Artifacts | Manifest and `architecture/graph/` added; no existing file moved. |
| Authority | Extracted facts never become intent without the owner. Existing governance stays governing. |
| Done when | Gaps list shows undocumented components and unimplemented requirements; baseline evidence is fresh; another agent resumes work (A1). |
| Ran today | Partly: `compile` extracts this repo's tables, links and Python functions; `gaps` reports the differences. |

## C. Ideating during implementation

| Angle | |
|---|---|
| Owner | Sends a new idea while an agent is coding. Gets an ID back; the agent keeps working. |
| LLM | Classifies the idea; proposes a response (absorb, queue, experiment, stop, park). |
| Software | `OP-idea` stores the words; `OP-change-propose` runs `impact`; the plan changes only by an approved revision. |
| Graph | Idea `affects` nodes; `implies` consequences. |
| Artifacts | Change record (today an `IDEAS.md` row), plan revision, change-log line. |
| Authority | Only the owner approves a revision; a critical correction may stop work. |
| Done when | The running agent picks up the revision at its next checkpoint; unrelated progress is kept (A10). |
| Ran today | By hand, many times: every owner input became an `I-###` row and a plan bump. The withdrawn book prompt and the near-duplicate re-sends were handled this way. |

## D. Changing a schema

| Angle | |
|---|---|
| Owner | Approves a change to a contract. |
| LLM | Reads the impact list; plans updates to each consumer, document and test. |
| Software | `impact <contract>` lists consumers, implementing code, documents to review and evidence that will go stale. |
| Graph | Component `consumes` Contract (impact flows to the consumer); Code `implements` Component; Doc `documents` Contract. |
| Artifacts | The contract, consumer code, documents, tests; evidence re-run. |
| Authority | Contract changes are high-risk: design note and owner decision before code. |
| Done when | Every listed consumer is updated or explicitly unaffected; documents reviewed; evidence fresh. |
| Ran today | Yes: `impact K-vocabulary` lists its consumers and the code that implements them ([queries view](views/queries.md), Q6–Q7). Tested in `test_contract_change_reaches_consumer`. |

## E. Adding operational knowledge

| Angle | |
|---|---|
| Owner | Teaches a new technique or concept. |
| LLM | Writes an OKF unit or a skill, with sources; links it to the concepts it refines. |
| Software | OKF validator; `compile` adds the node; context packages start including it. |
| Graph | Concept `refines` / `complements` Concept; Doc `documents` it; Skill under `K-skill`. |
| Artifacts | `knowledge/_drafts/` unit, later `_canon/`; or a `SKILL.md`. |
| Authority | Promotion to canon is an owner decision. |
| Done when | A later, unrelated task finds and uses it (A4), checked with real retrieval queries and negative cases. |
| Ran today | No new knowledge unit; the workflow and contract exist as records (Q10). |

## F. Compaction and fresh-session recovery

| Angle | |
|---|---|
| Owner | Does nothing. |
| LLM | Reads the injected state and context package; continues the next action. |
| Software | SessionStart hook injects state, next action, context package, stale evidence. |
| Graph | `context` around the active node; Evidence freshness by hash. |
| Artifacts | `SESSION_STATE.md`, snapshot ref. |
| Authority | The new agent inherits exactly the authorizations written in state. |
| Done when | The next action matches the state file without owner help (A1, A2). |
| Ran today | This session continued after a context compaction from a written summary and the repo files. The SEF hook itself is not built (P2). *As built:* EP-02 built it; Codex live recovery passes, and OS-3 holds the Claude proof. |

## G. Detecting false completion

| Angle | |
|---|---|
| Owner | Hears "done" from an agent. |
| LLM (reviewer) | Receives intent, diff, contracts and evidence; not briefed on what verdict to give. |
| Software | `ladder` shows the real level; `gaps` shows stale or missing evidence and integrations. |
| Graph | Evidence `validates` Component; Doc `documents` Component; Operation `implements` Component. |
| Artifacts | Review package; evidence records. |
| Authority | The builder never picks its own reviewer. |
| Done when | The ladder level and its evidence support the claim. |
| Ran today | Yes, in tests: `test_ladder_is_non_compensatory` (passing evidence but no document gives level `none`) and `test_evidence_goes_stale_when_subject_changes`. |

## H. Updating an integrated tool

| Angle | |
|---|---|
| Owner | Approves a tool upgrade. |
| LLM | Captures the new `--help`; reads the gap list. |
| Software | New inventory file; `compile` checks every integrated operation against it. |
| Graph | Operation `part_of` Tool; integrated Operation names `upstream_command`; Component `owns` Operation. |
| Artifacts | Inventory file, tool pin, affected adapters, skills and documents. |
| Authority | A tool's installer output is reviewed before it runs (`CQ-tool-installer-review`). |
| Done when | No "integrated operation not verified against its tool inventory" gap; compatibility evidence fresh. |
| Ran today | Yes: inventories for 8 tools; `test_integrated_operation_missing_from_inventory`; real finding: Gitleaks 8.30.1 has no `detect`. |

## I. Updating the foundation

| Angle | |
|---|---|
| Owner | Hears a new SEF version is out; chooses which projects take it. |
| LLM | Reads the migration notes and the project's overrides; proposes the diff. |
| Software | `OP-upgrade` applies the baseline diff; keeps local overrides; runs migrations; `check`. |
| Graph | Project manifest pins the baseline version; vocabulary version in `graph.json` meta. |
| Artifacts | Baseline files, manifest, migration log. |
| Authority | Project decisions and knowledge are never overwritten. Each project upgrades on its own. |
| Done when | Upgrade applied; overrides intact (A5); `check` passes. |
| Ran today | No (P8). A vocabulary migration path is a necessary, uncovered consequence (`CQ-vocab-migration`). |

[^S7]: S7 §22, tell the complete operational story.
