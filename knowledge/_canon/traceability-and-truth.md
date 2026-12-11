---
type: Concept
title: Traceability and three views of truth
description: 'Explicit proposal: connect each requirement to implementing files, applicable
  contracts, observable evidence and remaining limitations.[^S1]'
tags:
- sef
- knowledge
status: stable
generated: false
verified: true
x-claim-status: inferred
x-design-status: proposed
x-documents:
- CON-reward-hacking
x-applies-when: Assessing whether an implemented requirement achieves its outcome
x-applies-where: Requirement reviews, implementation and acceptance evidence
x-representations:
- Markdown
- source links
- graph documents edges
sources:
- id: S1
  title: Harness engineering proposal
  url: ../../sources/2026-12-04_S1_harness-engineering-proposal.md
- id: S5
  title: Architecture intelligence proposal
  url: ../../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
- id: RULES
  title: Repository integrity rules
  url: ../../AGENTS.md
verified_at: '2026-12-10'
promoted_at: '2026-12-09'
x-promoted-by: mechanical-gate
x-source-hashes:
  S1: 2e2c7dc87f48c33ff9a27e8e022b7b2be5ea15cc50b3f011ceb3e01e6ad8058c
  S5: 13396445a0e6ef7f34a8b0a9d2eea8d242c18c3070020ce400d441d1b9a70da6
  RULES: bcdd1654b63f07fcdad48356c7efc486042385fb99aaffce0d2496e3532788d8
---

# Meaning and purpose

Explicit proposal: connect each requirement to implementing files, applicable contracts, observable evidence and remaining limitations.[^S1]
S5 separates three views: designed architecture states intent; implemented architecture records source inspection; observed architecture records execution.[^S5]
An expected writer module can exist while runtime traces reveal extra inference calls.[^S5]

# Applying the distinction

Inferred guidance: begin with the requested behavior. Follow its public entrypoint to implementation and its resulting evidence.
Modules and passing structural checks prove only their exercised claims. They cannot alone make an outcome VERIFIED.
If observed behavior disagrees with the requirement, keep that requirement unverified.
A completion report must retain failed outcomes and missing evidence. The repository forbids weakening tests to manufacture success.[^RULES]
This makes reward hacking visible: a favorable metric cannot replace the user's requested outcome.

# Dependencies and limits

Traceability supports impact analysis and later verification.[^S1]
It depends on governed requirements, inspected implementation and evidence with identifiable sources.
This card proposes review guidance; it does not implement runtime drift detection or prove complete traceability coverage.
Inferred maintenance: revisit links after requirement, implementation, contract or evidence changes.

[^S1]: [S1, section 5: Requirement-to-implementation traceability](../../sources/2026-12-04_S1_harness-engineering-proposal.md).
[^S5]: [S5, section 3: Intended architecture versus actual architecture](../../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md).
[^RULES]: [Repository test-integrity and authority rules](../../AGENTS.md).
