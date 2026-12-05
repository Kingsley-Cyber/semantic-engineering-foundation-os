---
name: architecture-planning
description: "Plan requirements, ownership, dependencies and public contracts for an authorized project change."
---

# Architecture planning

Read foundation.toml role mappings, the owner objective, accepted decisions and current architecture.
Trace the actual entrypoint through its consumer to an observable outcome before proposing changes.
Map each requirement to one owner, contract, input, output, dependency and verifier.
Distinguish intended design, implemented wiring and observed behavior. Label assumptions and unresolved authority.
Keep product intelligence separate from the development harness. Preserve the existing application stack and domain vocabulary.
Admit only work needed to satisfy or prove the complete owner objective; record non-goals and compatibility constraints.
For OpenSpec changes, record impacted requirements, consumers, contracts and evidence in the design before implementation.
Write a self-contained plan with authorized scope, next action, verification and actual stop conditions.
