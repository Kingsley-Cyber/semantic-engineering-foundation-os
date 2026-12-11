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
  quote: 'for old in refs[:-20]:  # D-019 retains twenty snapshot refs.'
- source: KERNEL
  quote: 'threshold = doc.get("hooks", {}).get("stop_changed_files", 3)  # D-019'
- source: KERNEL
  quote: trivial = message.startswith("SEF trivial:")
- source: KERNEL
  quote: 'handler["timeout"] = 3  # Documented maximum; Codex''s default is one second.'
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
verified_at: '2026-12-10'
promoted_at: '2026-12-10'
x-promoted-by: mechanical-gate
x-source-hashes:
  KERNEL: 6bac1cc913a389d04b452eed4b3750bd548019138a180a58af5a4b95e1322309
  PLAN: 40178814e3184bd92a3b045f6e9af988e75f4e8e6e48acdabc2c55086882f070
---

# Operational thresholds

The Stop hook blocks once when `3` or more tracked files change since the last session-state write, unless the assistant replies with one `SEF trivial: <reason>` line.[^KERNEL][^PLAN]
`sef snapshot` retains the newest `20` Git snapshot refs under `refs/sef/snapshots/` without moving `HEAD`.[^KERNEL][^PLAN]
Codex `SessionEnd` hook registration sets a `3`-second timeout, and `sef check` enforces matching observed runs on `VERIFIED` traceability rows.[^KERNEL]

# Code consumption

Runtime tools and tests load these typed values directly with `kernel.knowledge.get_concept(root, "POL-continuity-thresholds")` or `./sef knowledge export --type EngineeringPolicy`.
Any edit to `kernel/sef.py` or `PLAN.md` changes `x-source-hashes` and marks this policy `stale` until `sef knowledge verify` re-checks every verbatim quote and symbol anchor.[^KERNEL]

[^KERNEL]: [Continuity kernel thresholds in `kernel/sef.py`](../../kernel/sef.py).
[^PLAN]: [Accepted D-019 picks in `PLAN.md` §11](../../PLAN.md).
