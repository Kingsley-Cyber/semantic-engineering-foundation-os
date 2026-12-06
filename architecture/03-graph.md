---
type: Architecture
title: "Architecture Intelligence Graph: format, vocabulary and views"
description: "Deliverables 3, 4 and 5: the machine-readable graph, what each node kind and relationship means, and the generated views."
tags: [sef, architecture, graph, vocabulary]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S5
    title: "Architecture intelligence graph proposal"
    url: ../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
  - id: S6
    title: "Upstream reuse proposal"
    url: ../sources/2026-12-04_S6_upstream-reuse-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
x-deliverables: [D3, D4, D5]
x-documents: [C-compiler, C-vocab, C-query, K-graph, K-vocabulary, K-record, RG-relationship-types, RG-reference-types, RG-ontology, CON-authority-order, CON-identity-over-dates, CON-four-truths]
---

# Architecture Intelligence Graph

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S5] proposed a graph that joins intent, semantics, architecture, implementation, operations and
evidence. [^S6] asked SEF to define what relationships such as `implements` and `supersedes`
mean. [^S7] §6 asks for the graph's actual semantics, not boxes and arrows. This document says
what was built.

## Deliverable 3: the graph

`architecture/graph/graph.json` is the canonical machine-readable graph. It is **generated**:
`python3 tools/sef_graph.py compile` writes it from authored records and extracted facts, and
writes nothing if any record is invalid.

| Input | Authority | What it adds |
|---|---|---|
| `PLAN.md` tables (§2 goals and non-goals, §3 principles, §9 phases, §10 acceptance, §11 open decisions) | authored | Goal, NonGoal, Principle, Phase, Acceptance, OpenDecision nodes, extracted from the existing tables (no copy kept elsewhere) |
| `development/DECISIONS.md`, `development/IDEAS.md` | authored | Decision and Idea nodes |
| `sources/*.md` + `MANIFEST.json` | authored, hashed | Source nodes; body hashes checked |
| `prompts/*.md` | authored | Prompt nodes |
| `architecture/register/register.yaml` | authored (model-assisted) | Claim nodes with code-checked quotes |
| `architecture/graph/{intent,architecture,operations,planning}.yaml` | authored | Requirements, components, contracts, registries, concepts, tools, operations, workflows, consequences, risks, and their edges |
| Every Markdown and Python file in the repo | extracted | Doc and Code nodes, `references` from Markdown links, `documents` from `x-documents` frontmatter, functions and `calls` from Python `ast`, `implements` from `sef-implements:` docstring tags |
| `architecture/graph/inventories/*.help.txt` | extracted | Upstream commands per pinned tool version |
| `architecture/graph/evidence.yaml` | observed | Evidence nodes with freshness by hash |

At P0b it held about 1,000 nodes and 1,800 edges; on 2026-12-06 it holds about 2,450 nodes and 11,100 edges. `meta.inputs` records the SHA-256 of every input;
there are no timestamps, so the same inputs always give the same file. `check` fails when
`graph.json` or any generated view differs from what `compile` would write.

## Deliverable 4: the vocabulary

`architecture/graph/vocabulary.yaml` is the **single schema authority** (`PR-one-schema-authority`).
It defines 26 node kinds and 22 relationship types. The [vocabulary view](views/vocabulary.md)
lists all of them; this section explains the parts that make the graph more than a picture.

### What every relationship type defines

S7 §6 asks for direction, valid endpoints, transitivity, conditions, scope, authority and traversal
behavior per relationship. Each relationship type in the vocabulary answers them:

| Rule | Values | Used by |
|---|---|---|
| **Direction** | every type reads `<from> <type> <to>`; `complements` and `contradicts` are symmetric | all queries |
| **Endpoints** | allowed `from` and `to` kinds | the compiler rejects, for example, a Goal that `fulfills` a Component |
| **Transitivity** | transitive: `requires`, `refines`, `supersedes`, `derives_from`, `part_of`; all others not | `impact` and `why` follow transitive chains; non-transitive ones stop after one hop |
| **Impact** (traversal for change) | `target_to_source`, `source_to_target`, `weak`, `origin_only`, `flag`, `none` | `impact`: which way a change travels |
| **Why** (traversal for explanation) | `forward`, `reverse`, `forward_leaf`, `reverse_leaf`, `none` | `why`: which way answers "why does this exist?" |
| **Context** | priority 0–3 | `context`: what an agent sees first under a budget |
| **Domain** | `intent`, `software`, `architecture`, `evidence`, `documentation`, `planning`, `any` | views and filters |
| **Authority** | each edge's `origin` and `status` (below) | lower origins never override higher ones |
| **Conditions** | optional edge attributes: `note`, `class`, `resolved_by` (closed-world checked) | `gaps`, views |

**Scope.** Every relationship is scoped to one repository. Cross-repository edges are not
supported; a fleet view (`OP-audit`) reads each repository's graph separately. This is a deliberate
limit, listed in [open items](13-open-items-and-adversarial.md).

**Concepts, components and operations.** S7 §6 asks that relationships between knowledge concepts,
software components and operations stay distinct. Software-only types (`implements`, `consumes`,
`produces`, `calls`) accept only software endpoints. General types (`refines`, `complements`,
`requires`) are shared, and their meaning is read with the endpoint kinds: `refines` between two
Concepts narrows a definition; between two Requirements it narrows an obligation. Queries can filter
by endpoint kind. If shared types cause confusion in practice, they split into domain-specific
types in a vocabulary minor version.

Examples of what these rules decide:

- `C-b requires C-a`: a change to `C-a` affects `C-b` (impact `target_to_source`). `C-a`'s `why`
  shows `C-b` as a dependent but does **not** borrow `C-b`'s reasons (`reverse_leaf`). A test
  proves it (`test_why_does_not_borrow_a_dependents_reasons`).
- `C-c complements C-a`: no impact at all. A test proves a change to `C-a` never reaches `C-c`.
- `C-x implies CQ-y`: the consequence is flagged only when `C-x` itself changes, not when something
  upstream of `C-x` changes (`origin_only`). Without this rule, one vocabulary change flagged dozens
  of unrelated consequences.
- `Doc documents X`: a change to `X` lists the document as possibly stale.

### Meta-ontology, ontology, taxonomy and types

S7 §7 asks how these relate. In SEF they map to concrete files, so none of them is a separate
system to maintain:

| S7 term | In SEF |
|---|---|
| Meta-ontology | the vocabulary: node kinds, relationship types and their rules. It is the "universal meta-ontology" S6 asks for, kept to what the queries use. |
| Ontology | a project's `Concept` nodes and their relations (`refines`, `complements`, `contradicts`) |
| Taxonomy | per-project concept schemes in SKOS style (`broader`/`narrower` via `refines`); no fixed taxonomy (`RG-taxonomy` deferred) |
| Type system, referenced types | node kinds with required fields (`RG-reference-types`) |
| Schemas | `Contract` nodes of type `structural`, each pointing at its file |
| Semantic definitions, governing contracts | `Contract` nodes of type `semantic` and `Principle` nodes |
| Architecture relationships | the edges between Components, Contracts and Operations |
| Actual code locations | extracted `Code` and `Function` nodes with file paths |
| Current implementation state, verification evidence | the ladder and `Evidence` nodes |
| Known failure modes | `Risk` nodes now; `FAILURES` → lessons → checks in P9. *As built:* EP-09 links `F-001` to a draft lesson and the `VERIFIED` check |

Heavier formalisms (OWL reasoning, RDF stores) were considered and not chosen: no query here needs
logical inference. LinkML stays an option only if it replaces the vocabulary (`OD-20`).

### Status, origin and authority

Every node and edge has a **status** (`proposed`, `open`, `accepted`, `rejected`, `superseded`,
`implemented`, `recorded`) and an **origin**, ranked highest first: `extracted`, `observed`,
`declared`, `generated`, `inferred`. A lower origin may add detail but never overrides a higher one
(`CON-authority-order`). Accepted facts stay apart from proposals: an authored node marked
`accepted` must name an accepted owner decision in `accepted_by`, or the compile fails.

### Closed-world validation

The compiler fails on: unknown kind, relation, status or origin; a missing required field; a
dangling endpoint; an endpoint of the wrong kind; a duplicate ID; an accepted item with no owner
decision; a quote not found in its source; a source whose body hash changed; a `resolved_by` or
`covered_by` that names nothing. Each case has a planted negative test in
`tools/test_sef_graph.py`.

### Time

Hashes and commits decide freshness; dates only order events and show age
(`CON-identity-over-dates`). Evidence is stale when a subject's hash changes, never because a date
passed.

## Deliverable 5: views

Views are generated Markdown with Mermaid diagrams, small enough to read. A view never tries to
show every node; the graph holds completeness, the views hold one question each.

| View | Answers |
|---|---|
| [Intent](views/intent.md) | Which requirements refine which goal |
| [Architecture](views/architecture.md) | Components, dependencies, contracts |
| [Operations](views/operations.md) | Which component owns which operation |
| [Code](views/code.md) | Extracted modules and functions, and what they implement |
| [Knowledge](views/knowledge.md) | Claims by source, concepts, cross-source tensions |
| [Planning](views/planning.md) | Phase order and what each phase proves |
| [Evidence](views/evidence.md) | Evidence records, freshness, completion ladder |
| [Documentation](views/documentation.md) | Which document explains which node |
| [Vocabulary](views/vocabulary.md) | The schema in human form |
| [Queries](views/queries.md) | The eleven questions of S7 §24, answered from the graph |

The four views of truth stay apart (`CON-four-truths`): intent (goals, requirements), design
(components, contracts), implementation (extracted code), and observation (evidence). In SEF's own
graph the observed view holds only command evidence. *As built:* in projects, `sef observe` archives
command receipts, and `sef flow` and `sef drift` compare them with intent (EP-09).

## Queries

| Command | Returns |
|---|---|
| `show <id>` | the node, its fields and edges |
| `why <id>` | the chain to requirements, goals and source quotes |
| `impact <id> [--depth N]` | affected nodes grouped by reason |
| `context <id> [--budget N]` | a bounded, ranked context package with deeper file paths |
| `gaps` | structural gaps (see [open items](13-open-items-and-adversarial.md)) |
| `ladder [id]` | the completion level per component |

The [queries view](views/queries.md) shows real output for each S7 §24 question.

[^S5]: S5, architecture intelligence graph: one connected representation; edge reliability status.
[^S6]: S6 R-S6-26: SEF must define the semantics of relationships like implements, derives and supersedes.
[^S7]: S7 §5, §6 and §24: build the graph, establish its semantics, demonstrate the queries.
