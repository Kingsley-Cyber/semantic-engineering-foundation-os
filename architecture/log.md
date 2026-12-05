---
type: Log
title: "SEF architecture package log"
description: "Append-only history of the architecture package."
tags: [sef, architecture, log]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-04"
---

# Log

- 2026-12-04 — Register built: 304 claims from S1–S8 extracted on the local GPU (qwen4-35b-a3b);
  every quote located in its source by code; 4 quotes dropped; owner items curated; 2 rejected.
- 2026-12-04 — Vocabulary 0.1.0 (26 node kinds, 22 relationship types), intent, architecture,
  operations and planning records authored; `tools/sef_graph.py` compiler, queries and evidence
  command written with stdlib tests (23 at the end of P0b).
- 2026-12-04 — Upstream facts checked with `gh api`; `--help` inventories captured for 8 installed
  tools (174 commands).
- 2026-12-04 — Fixes from running the queries: `why` stopped borrowing dependents' reasons;
  `impact` flags implied consequences only from the changed decision; contradiction settlement
  states; upstream commands excluded from the undocumented-operation gap.
- 2026-12-04 — Documents 01–13 written for the 24 deliverables. Local-model coverage check of S7
  against the package; confirmed leads fixed; adversarial pass (S7 §25) recorded in document 13.
- 2026-12-04 — Extractor fix: class methods and their `sef-implements:` tags are now read (they were
  silently skipped). Ladder levels of C-adapters, C-docs and C-opreg rose to `implemented` as a result.
- 2026-12-04 — S9 added (compose an agent control plane): 42 register claims, 8 repos checked upstream,
  9 Tool nodes, OD-29 and OD-30, tension S9 vs NG-3; documents 02, 07, 09, 11 and 13 updated.
