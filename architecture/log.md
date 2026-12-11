---
type: Log
title: "SEF architecture package log"
description: "Append-only history of the architecture package."
tags: [sef, architecture, log]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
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
- 2026-12-09 — Added [14-mechanical-promotion-and-counters.md](14-mechanical-promotion-and-counters.md) (I-084, D-050):
  two-stage mechanical OKF admission (`kernel/knowledge.py`), OKF tier and hash-drift bridge in `kernel/graph.py`,
  specificity retrieval with canon-policy fallback, and Per-Protocol forced-consumption A11 benchmark (`tools/eval_forced_graph.py`).
- 2026-12-10 — Extended [14-mechanical-promotion-and-counters.md](14-mechanical-promotion-and-counters.md) (I-085, D-051):
  closed-world `type: Schema` slot validation, typed `x-relations` edges (including SKOS), `sef knowledge export` and Python
  `load_concepts()` / `get_concept()` with canonical `SCHEMA-engineering-policy` and `POL-continuity-thresholds`.
- 2026-12-04 — v0.5.0 + v0.6.0 committed (D-008, `03df01c`). Owner approved the S9 recommendations:
  OD-19, OD-27, OD-28, OD-29, OD-30 decided (D-009…D-013), S9 tool verdicts accepted (D-014); OD-26 held back.
  Compiler: accepted "Settles OD-n" rows supersede the question; three of four contradictions settled.
- 2026-12-04 — Owner input I-073 (Codex builds the plan unattended, commits to GitHub): `development/CODEX_BUILD.md`
  and `development/PLANS.md` written; OD-31…OD-34, 5 consequences and 3 risks added; documents 11 and 13 updated.
- 2026-12-04 — Owner accepted the Codex build contract (D-015…D-018), the phase-blocking picks and OD-26 (D-019,
  D-020), and the private repo (D-021). All source tensions settled; 15 decisions open, none blocking a phase.
- 2026-12-05 — EP-00's first Codex run blocked by the read-only `.git`; D-022: `.git` writable for build runs, launcher
  `development/codex_build.py` (tested against a fake Codex), RK-git-write-escalation.
- 2026-12-06 — Repo-completion pass (I-080, D-048): an *As built* banner on documents 01–13 and a note
  wherever the build changed a present-tense statement; as-built map in `index.md`. Copier 9.19.1 and OpenSpec
  2.3.0 inventories added, so all 8 integrated operations verify. Six built public operations marked
  `implemented`; Code Review Graph recorded as adopted (D-031). `check` now fails when a ledger row sits
  outside its table: 20 DECISIONS and IDEAS rows had been dropped from the graph.
