---
type: Concept
title: ExecPlans and compaction recovery
description: 'Explicit proposal: recover authority, inspect actual repository state,
  recover active work, check evidence freshness and continue the next authorized action.[^S1]'
tags:
- sef
- knowledge
status: stable
generated: false
verified: true
x-claim-status: inferred
x-design-status: proposed
x-documents:
- CON-execplan
x-applies-when: Resuming after compaction, a new session or a plan revision
x-applies-where: Repository authority, mapped plans and state
x-representations:
- Markdown
- source links
- graph documents edges
sources:
- id: S1
  title: Harness engineering proposal
  url: ../../sources/2026-12-04_S1_harness-engineering-proposal.md
- id: PLANS
  title: Accepted ExecPlan contract
  url: ../../development/PLANS.md
- id: D042
  title: Owner partial acceptance
  url: ../../development/DECISIONS.md
- id: R3
  title: Final recovery review
  url: ../../development/evidence/ep06/recovery-round3-review.md
verified_at: '2026-12-10'
promoted_at: '2026-12-09'
x-promoted-by: mechanical-gate
x-source-hashes:
  S1: 2e2c7dc87f48c33ff9a27e8e022b7b2be5ea15cc50b3f011ceb3e01e6ad8058c
  PLANS: 035dcd098fcc47ae1b7a07aa7a60df37c0f5be6d38db796f06b2b41b8561a667
  D042: b9e6c9c7a2f25b10a67cb908378840744eaf23227562371ff2cfc469599668f0
  R3: 0476ce97d074004108c885aff38996e0b4948d938613e7e43e47619e6a0429fe
---

# Recovery contract

Explicit proposal: recover authority, inspect actual repository state, recover active work, check evidence freshness and continue the next authorized action.[^S1]
An ExecPlan preserves objective, requirements, authority, decisions, rationale, assumptions, changes, failures, evidence, unresolved problems and next action.[^S1]
The accepted repository contract requires self-contained plans, timestamped progress and a commit for each verified step.[^PLANS]

# Application and dependencies

Inferred guidance: compare the active plan with its retained revisions and mapped source records.
A revision's identity matters separately from a link to its file. Preserve the next permitted action and stop condition.
Use Markdown plans, repository sources and Git evidence together. A conversation summary cannot replace their authority.[^S1]
This complements checkpoints and traceability. Recovery depends on readable source records and evidence tied to their current bytes.

# Observed limit

The final EP-06 answer omitted prior plan revision 1. It passed five of six frozen criteria under builder review.[^R3]
D-042 accepts P6 with A9 partial and permits P7. It authorizes no fourth recovery round.[^D042]
The older review's blocked-phase instruction predates D-042; retain its failed criterion without repeating that superseded phase state.
Successful source reads and provider exit zero did not prove complete recovery.[^R3]
This draft offers no guarantee of complete recovery after compaction.

# Maintenance

Inferred guidance: review this card after an authorized recovery evaluation or a change to plan or authority mappings.
Retain failures and distinguish owner acceptance from complete behavioral proof.

[^S1]: [S1, section 6: Make the repository survive compaction](../../sources/2026-12-04_S1_harness-engineering-proposal.md).
[^PLANS]: [Accepted ExecPlan rules](../../development/PLANS.md).
[^D042]: [D-042 in the decision register](../../development/DECISIONS.md).
[^R3]: [EP-06 round-3 criterion review](../../development/evidence/ep06/recovery-round3-review.md).
