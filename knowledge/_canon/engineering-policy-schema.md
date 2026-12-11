---
type: Schema
id: SCHEMA-engineering-policy
title: Engineering policy concept schema
description: Closed-world typed fields for machine-consumable SEF operational policy
  concepts.
defines_type: EngineeringPolicy
tags:
- sef
- knowledge
- schema
status: stable
generated: false
verified: true
x-documents:
- C-kernel
- C-records
fields:
  domain:
    type: enum
    values:
    - continuity
    - knowledge
    - graph
    - baseline
    - verification
    required: true
  stop_changed_files:
    type: int
    required: true
    min: 1
    max: 100
  snapshot_retention:
    type: int
    required: true
    min: 1
    max: 500
  codex_session_end_timeout_sec:
    type: int
    required: true
    min: 1
    max: 30
  bypass_prefix:
    type: str
    required: true
    pattern: ^SEF [a-z]+:$
  block_mode:
    type: enum
    values:
    - block_once
    - block_always
    - warn_only
    required: true
  enforce_observed_runs:
    type: bool
    required: true
  governed_symbols:
    type: list
    item_type: node_ref
    required: true
    min_length: 1
  related_concept:
    type: card_ref
    required: false
sources:
- id: OKF
  title: OKF v0.3 authoring specification
  url: ../../skills/okf-authoring/SKILL.md
- id: KR
  title: Knowledge-representation modeling rules
  url: ../../skills/kr-modeling/SKILL.md
verified_at: '2026-12-10'
promoted_at: '2026-12-10'
x-promoted-by: mechanical-gate
x-source-hashes:
  OKF: 172f68c8ff9cc21b0160a2aad0c12fc252ac6e5035e5b3dc7f5a591d7c72fd5d
  KR: f71e97af55f0fb6bcc635e7fbd035768c78837baea7c54b205a85036eb030dc3
---

# Purpose

Defines closed-world typed slots so `EngineeringPolicy` concept cards serve both human/LLM prose readers and direct Python or JSON code consumers without prose scraping.[^OKF][^KR]

# Schema

```yaml
fields:
  domain:
    type: enum
    values: [continuity, knowledge, graph, baseline, verification]
    required: true
  stop_changed_files:
    type: int
    required: true
    min: 1
    max: 100
  snapshot_retention:
    type: int
    required: true
    min: 1
    max: 500
  codex_session_end_timeout_sec:
    type: int
    required: true
    min: 1
    max: 30
  bypass_prefix:
    type: str
    required: true
    pattern: "^SEF [a-z]+:$"
  block_mode:
    type: enum
    values: [block_once, block_always, warn_only]
    required: true
  enforce_observed_runs:
    type: bool
    required: true
  governed_symbols:
    type: list
    item_type: node_ref
    required: true
    min_length: 1
  related_concept:
    type: card_ref
    required: false
```

# Validation rules

Missing required fields, unknown extra keys, boolean-as-integer coercions, invalid enum values and unresolved graph symbol or card references fail `sef knowledge verify` before promotion.[^KR]

[^OKF]: [OKF v0.3 `# Schema` convention](../../skills/okf-authoring/SKILL.md).
[^KR]: [Closed-world slot validation](../../skills/kr-modeling/SKILL.md).
