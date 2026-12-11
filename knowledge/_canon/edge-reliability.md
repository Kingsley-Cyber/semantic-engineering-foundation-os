---
type: Concept
title: Graph edge reliability
description: 'Explicit proposal: an edge''s origin and supporting evidence determine
  what it can establish.[^S5]'
tags:
- sef
- knowledge
status: stable
generated: false
verified: true
x-claim-status: inferred
x-design-status: proposed
x-documents:
- K-vocabulary
x-applies-when: Interpreting a graph relationship or changed supporting source
x-applies-where: Source-backed graph queries and architectural decisions
x-representations:
- Markdown
- source links
- graph documents edges
sources:
- id: S5
  title: Architecture intelligence proposal
  url: ../../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
- id: GRAPH
  title: Graph query implementation
  url: ../../kernel/graph.py
verified_at: '2026-12-10'
promoted_at: '2026-12-09'
x-promoted-by: mechanical-gate
x-source-hashes:
  S5: 13396445a0e6ef7f34a8b0a9d2eea8d242c18c3070020ce400d441d1b9a70da6
  GRAPH: 4ea830ceee0517f94e079bae638ea7332d896c58e8b82eeaf0f5c019ff96ff57
---

# Meaning and evidence

Explicit proposal: an edge's origin and supporting evidence determine what it can establish.[^S5]

| Status | Meaning in S5 |
|---|---|
| Declared | Established by an architectural contract |
| Extracted | Obtained through static analysis |
| Observed | Confirmed during execution |
| Inferred | Proposed through model interpretation |
| Stale | Supporting source changed |
| Unresolved | Existence or meaning remains unestablished |

# Interpreting a result

An extracted import does not prove a runtime call. Inferred ownership does not establish an accepted responsibility.[^S5]
Inspect the relationship type, source version and evidence before using it in a decision.
The current adapter retains provider_kind separately from normalized edge type. Inspect both when interpreting a calls edge.[^GRAPH]
Index initialization compares supporting source hashes and marks affected records stale.[^GRAPH]
Rebuilding restores the derivative's source alignment; it does not convert static extraction into runtime observation.

# Dependencies, limits and maintenance

Inferred guidance: use reliability alongside traceability when assessing a change's possible consumers.
Observed claims need execution evidence; accepted responsibilities need authoritative decisions.
The graph remains a rebuildable derivative of repository sources.[^S5]
No graph size, edge count or structural validation proves a correct architectural interpretation.
Review this card after changes to vocabulary, extraction adapters or freshness rules.

[^S5]: [S5, section 7: The graph should understand its own reliability](../../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md).
[^GRAPH]: [kernel.graph.index and Index.__init__](../../kernel/graph.py).
