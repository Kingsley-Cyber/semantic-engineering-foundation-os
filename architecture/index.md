---
type: Index
title: "SEF architecture package"
description: "Entry point for the S7 architecture package: the 24 deliverables, where each one lives, and how to regenerate and check the graph."
okf_version: "0.3"
tags: [sef, architecture, index]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
---

# SEF architecture package

This bundle answers the master mission [^S7]: one architecture package with a machine-readable
graph, human-readable documents and generated views. It is phase P0b of `PLAN.md`. Everything here
is `proposed` unless an accepted decision in `development/DECISIONS.md` says otherwise.

## As built (2026-12-06)

Codex built P0–P9 through ExecPlans EP-00…EP-09 (`PLAN.md` §9.2). Chapters 01–13 stay the P0b design record of
2026-12-04. Where the build changed a present-tense statement, the chapter carries an *As built* note. Status
fields stay `proposed`: only the owner accepts a design.

| Design part | Built as | ExecPlan |
|---|---|---|
| `C-records`, `C-vocab`, `C-compiler`, `C-query`, `C-evidence` for SEF itself | `tools/sef_graph.py` and `architecture/graph/` | P0b prototype; CI since EP-00 |
| `C-kernel` | `kernel/sef.py`, `kernel/hooks/continuity.py` | EP-02 |
| `C-cli` | `sef` and the `kernel/` modules | EP-02…EP-09 |
| `C-skills` and harness distribution | `skills/`, `agents/`, `global/`, `scripts/`, `install.py`, `tools/harness_inventory.py` | EP-01, EP-03; hub commands D-049 |
| `C-baseline` | `baseline/`: Copier template 1.1.0, `audit.py`, `upgrade.py` | EP-03, EP-08 |
| `C-adapters` (code graph) | `kernel/graph.py` on code-review-graph 2.4.0 (optional) | EP-05 |
| `C-intake` | `kernel/change.py`: `sef change propose` with OpenSpec 2.3.0 | EP-06 |
| Observed view for projects | `kernel/observed.py`: `sef observe`, `flow`, `drift` | EP-09 |
| Knowledge seed and mechanical gate | `kernel/knowledge.py` (`sef knowledge`), `knowledge/_canon/` (7 cards incl. `Schema` and typed `EngineeringPolicy`) + `_drafts/` (1 held card), [14-mechanical-promotion-and-counters.md](14-mechanical-promotion-and-counters.md) | EP-07; I-084, I-085, D-050, D-051 |
| Adoption of other repos | `development/adoption/`: patches, not applied | EP-04 |

## Read in this order

1. [Premise and narrative](01-premise.md): the problem and the intended experience.
2. [Architecture specification](05-architecture.md): components, contracts, repository layout.
3. [Graph](03-graph.md): what the graph is and what its relations mean.
4. [Queries view](views/queries.md): the graph answering S7 §24's eleven questions.
5. [Open items and adversarial pass](13-open-items-and-adversarial.md): what is not settled.

## The 24 deliverables

| # | Deliverable | Where |
|---|---|---|
| 1 | Premise and project narrative | [01-premise.md](01-premise.md) |
| 2 | Consolidated knowledge and decision register | [02-register.md](02-register.md), [register (generated)](registries/register.md), `register/register.yaml` |
| 3 | Canonical Architecture Intelligence Graph | `graph/graph.json` (generated), described in [03-graph.md](03-graph.md) |
| 4 | Graph schema and semantic vocabulary | `graph/vocabulary.yaml`, [vocabulary view](views/vocabulary.md), [03-graph.md](03-graph.md) |
| 5 | Graph visualization views | [views/](views/queries.md): intent, architecture, operations, code, knowledge, planning, evidence, documentation, vocabulary, queries |
| 6 | Architectural gap analysis | [04-gap-analysis.md](04-gap-analysis.md) |
| 7 | Refined architecture specification | [05-architecture.md](05-architecture.md), [component registry](registries/components.md) |
| 8 | Registry architecture | [06-registries-and-operations.md](06-registries-and-operations.md), [registry of registries](registries/registries.md) |
| 9 | Command and operation architecture | [06-registries-and-operations.md](06-registries-and-operations.md), [operation registry](registries/operations.md) |
| 10 | Upstream tool integration matrix | [07-upstream-matrix.md](07-upstream-matrix.md), [tool registry](registries/tools.md) |
| 11 | Reverse-engineering architecture | [08-adoption-documentation-change.md](08-adoption-documentation-change.md) |
| 12 | Documentation architecture | [08-adoption-documentation-change.md](08-adoption-documentation-change.md), [documentation view](views/documentation.md) |
| 13 | Change capture and documentation sync | [08-adoption-documentation-change.md](08-adoption-documentation-change.md) |
| 14 | Architectural code-planning workflow | [09-planning-ideation-knowledge-context.md](09-planning-ideation-knowledge-context.md) |
| 15 | Continuous ideation and change reconciliation | [09-planning-ideation-knowledge-context.md](09-planning-ideation-knowledge-context.md) |
| 16 | Knowledge-engineering lifecycle | [09-planning-ideation-knowledge-context.md](09-planning-ideation-knowledge-context.md) |
| 17 | Graph-assisted context delivery | [09-planning-ideation-knowledge-context.md](09-planning-ideation-knowledge-context.md) |
| 18 | Agent continuity and autonomy contracts | [10-continuity-distribution-governance.md](10-continuity-distribution-governance.md) |
| 19 | Cross-platform implementation and distribution | [10-continuity-distribution-governance.md](10-continuity-distribution-governance.md) |
| 20 | Code review and completion governance | [10-continuity-distribution-governance.md](10-continuity-distribution-governance.md), [evidence view](views/evidence.md) |
| 21 | Implementation sequence and milestones | [11-roadmap.md](11-roadmap.md), [planning view](views/planning.md) |
| 22 | Proposed repository organization | [05-architecture.md](05-architecture.md) |
| 23 | Worked end-to-end scenarios | [12-scenarios.md](12-scenarios.md) |
| 24 | Unresolved decisions, risks, assumptions, evidence gaps | [13-open-items-and-adversarial.md](13-open-items-and-adversarial.md) |

## What is authored and what is generated

| Path | Authority |
|---|---|
| `01-*.md` … `13-*.md`, `index.md`, `log.md` | authored |
| `graph/vocabulary.yaml`, `graph/{intent,architecture,operations,planning}.yaml` | authored |
| `register/register.yaml` | authored (model-assisted; quotes checked by code) |
| `graph/inventories/*.help.txt` | captured tool output |
| `graph/evidence.yaml` | observed; written only by `evidence run` |
| `graph/graph.json`, `views/`, `registries/` | generated; never edit |

## Regenerate and check

From the repository root (Python 3.9+ with PyYAML):

```bash
python3 tools/sef_graph.py compile
python3 tools/sef_graph.py check
python3 -m unittest tools.test_sef_graph
python3 ~/.claude/scripts/validate_okf.py architecture
```

[^S7]: S7 §23 lists the 24 deliverables; §24 the graph quality requirements; §25 the adversarial refinement.
