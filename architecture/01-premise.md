---
type: Architecture
title: "Premise and project narrative"
description: "Deliverable 1: the problem SEF solves, the vision, and what the owner, agents and reviewers experience."
tags: [sef, architecture, premise]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S2
    title: "Owner: skill OS idea"
    url: ../sources/2026-12-04_S2_owner-skill-os-idea.md
  - id: S4
    title: "Agent-ready baseline proposal"
    url: ../sources/2026-12-04_S4_agent-ready-baseline-proposal.md
  - id: S5
    title: "Architecture intelligence graph proposal"
    url: ../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
  - id: S8
    title: "Owner: prompt index, OKF, contexts, dates"
    url: ../sources/2026-12-04_S8_owner-prompt-index-okf-contexts-dates.md
x-deliverables: [D1]
x-documents: [G1, G2, G3, G4, G5, G6, G7, G8, G9, G10, CON-harness, CON-two-harnesses]
---

# Premise and project narrative

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

## The problem

The owner builds with several AI agents (Claude Code and Codex) across many repositories. The same
failures repeat:

- **Lost work.** A session compacts, forks or ends. The next agent starts cold and rebuilds, or
  redoes, what the last one knew. [^S1]
- **False completion.** An agent says "done" without proof, or proves the wrong thing. [^S1]
- **Disruptive ideas.** The owner has new ideas while agents work. An idea either gets lost or
  derails the active plan. [^S5]
- **Drift.** Documents, plans and code stop agreeing, and nothing says which one is stale. [^S5]
- **Tools without understanding.** A tool is installed, but no agent knows which of its commands
  the project depends on, or what breaks when the tool changes. [^S7]
- **Starting over per project.** Each new repository reinvents how agents should understand and
  build it. [^S4]

The owner described the first form of the idea in two sentences, as a skill operating system. [^S2]
Later inputs widened it to a harness, a baseline, an architecture graph and an upstream-reuse
strategy. [^S7] asks for all of them joined into one architecture.

### Seen in this project's own sessions (explicit)

The planning sessions for this repository showed the same problems at small scale:

| What happened | What it shows |
|---|---|
| The owner approved two commits ("Yes, commit both") in a forked session; the main session learned of it only on "unfork". | Approvals can live outside the session that acts on them. |
| A prompt about a different project (a book) was sent here and then withdrawn. | Intake needs a "withdrawn / wrong place" outcome, not only "accepted". |
| The master mission was re-sent twice; one copy differed by one blank line. | Intake must detect near-duplicates by content, not by exact bytes. |
| A code-search hook injected results from another repository into this session. | Context injection must be scoped to the current project. |

These now exist as consequences in the graph (`CQ-intake-*`, `CQ-kernel-hook-scope`) and as risks
(`RK-fork-divergence`, `RK-hook-noise`).

## The vision

SEF is one foundation that every project can adopt in part or in full:

1. **The repository is the system of record.** Authored records (sources, decisions, ideas, plan
   tables, requirements, contracts) are the only authority. Everything else is generated from them.
2. **One compiler, one graph.** A small compiler reads the records, enforces one vocabulary
   closed-world, and writes a typed graph plus readable views.
3. **Agents ask instead of reading everything.** `why`, `impact`, `context`, `gaps` and `ladder`
   answer questions from the graph with bounded output and pointers to deeper files.
4. **Evidence is observed, not claimed.** Evidence enters only by running a command against
   hashed files. It turns stale when those files change.
5. **Ideas are captured, then reconciled.** Owner ideas enter an intake with the owner's words.
   They change the plan only through an approved revision, at a checkpoint.
6. **Reuse first.** SEF owns the meaning layer (vocabulary, traceability, reconciliation,
   completion rules) and connects upstream tools for the rest.

Two harnesses stay apart: the **development harness** (how agents build a project) and the
**product's runtime intelligence** (what the product does). They share no code or context by
default.

## The intended experience

| Who | Today | With SEF |
|---|---|---|
| Owner | Re-explains the project to each new agent; checks claims by hand. | States an idea once and gets an ID back. Sees status, open decisions and unverified items in one place. Decides; agents do the rest. |
| Agent starting a session | Reads many files or asks the owner. | Gets a short context package: next action, why it matters, constraints, contracts, what is verified and what is stale. |
| Agent changing code | Guesses what else is affected. | Runs `impact` and gets the affected consumers, documents and evidence. |
| Reviewer | Reads the diff without the intent. | Gets intent, diff, contracts and evidence together, and a completion level that cannot be gamed by tests alone. |
| New project | Starts from nothing. | Starts from a versioned baseline and adopts only the modules it needs. |

## What SEF is not

SEF is not an agent framework, a graph database, a hosted service, or a replacement for the tools
it connects. It does not grade meaning with keywords: code owns mechanics (IDs, schemas, hashes,
counts); the model owns meaning and judgment. The owner's later questions about formats and dates
[^S8] are answered inside this frame: OKF records for knowledge, hashes for freshness, dates for
ordering.

## Goals

The ten goals (G1–G10) are extracted from `PLAN.md` §2. The
[requirement registry](registries/requirements.md) shows which requirements refine each goal, and
the [intent view](views/intent.md) draws them.

[^S1]: S1, harness engineering proposal: durable plans, evidence over assertions, fresh-agent resumption.
[^S2]: S2, the owner's original skill OS idea (104 words).
[^S4]: S4, agent-ready baseline: a new project must not reinvent how LLMs understand and build it.
[^S5]: S5, architecture intelligence graph: change inbox, three views of truth.
[^S7]: S7, master mission: one coherent architecture package, command and operation intelligence.
[^S8]: S8, owner questions on prompt index, OKF, contexts and dates.
