---
type: EngineeringPolicy
id: POL-continuity-thresholds
title: Continuity hook and snapshot thresholds
description: Typed operational parameters governing Stop-hook blocking, snapshot ref
  retention and Codex SessionEnd hook timeout.
tags:
- sef
- knowledge
- continuity
status: stable
generated: false
verified: true
x-documents:
- C-kernel
- K-session-state
x-relations:
  enables:
  - CON-execplan
  complements:
  - durable-execplans
  - traceability-and-truth
x-quotes:
- source: KERNEL
  quote: retention = continuity_policy(root)["snapshot_retention"]
- source: KERNEL
  quote: threshold = doc.get("hooks", {}).get("stop_changed_files", policy["stop_changed_files"])
- source: KERNEL
  quote: prefix = policy["bypass_prefix"]
- source: KERNEL
  quote: handler["timeout"] = policy["codex_session_end_timeout_sec"]
data:
  domain: continuity
  stop_changed_files: 3
  snapshot_retention: 20
  codex_session_end_timeout_sec: 3
  bypass_prefix: 'SEF trivial:'
  block_mode: block_once
  enforce_observed_runs: true
  governed_symbols:
  - PY:kernel/sef.py::snapshot
  - PY:kernel/sef.py::hook
  - PY:kernel/sef.py::hook_configuration
  - PY:kernel/sef.py::check
  related_concept: durable-execplans
sources:
- id: KERNEL
  title: Continuity kernel implementation
  url: ../../kernel/sef.py
- id: PLAN
  title: Accepted D-019 continuity thresholds
  url: ../../PLAN.md
verified_at: '2026-12-19'
promoted_at: '2026-12-10'
x-promoted-by: mechanical-gate
x-source-hashes:
  KERNEL: 4e44bbaa8221058c9a2006e1d5ac0b7fb4d0c4b7149c04b2b602bfd2dd11b290
  PLAN: 40178814e3184bd92a3b045f6e9af988e75f4e8e6e48acdabc2c55086882f070
---

# Operational thresholds

The Stop hook blocks once when `stop_changed_files` or more tracked files change since the last session-state write, unless the assistant replies with one `bypass_prefix` reason line. The current card value is `3`.[^KERNEL][^PLAN]
`sef snapshot` retains the newest `snapshot_retention` Git snapshot refs under `refs/sef/snapshots/` without moving `HEAD`. The current card value is `20`.[^KERNEL][^PLAN]
Codex `SessionEnd` hook registration sets `codex_session_end_timeout_sec`, and `sef check` enforces matching observed runs on `VERIFIED` traceability rows when `enforce_observed_runs` is true. The current timeout value is `3`.[^KERNEL]

# Code consumption

Runtime tools load these typed values from this card through `kernel.sef.continuity_policy()` and `kernel.knowledge.get_concept(root, "POL-continuity-thresholds")` or `./sef knowledge export --type EngineeringPolicy`.
Changing a value on this card changes kernel behavior without editing Python.
Any edit to `kernel/sef.py` or `PLAN.md` changes `x-source-hashes` and marks this policy `stale` until `sef knowledge verify` re-checks every verbatim quote and symbol anchor.[^KERNEL]

[^KERNEL]: [Continuity kernel thresholds in `kernel/sef.py`](../../kernel/sef.py).
[^PLAN]: [Accepted D-019 picks in `PLAN.md` §11](../../PLAN.md).
