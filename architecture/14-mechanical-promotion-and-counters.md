---
type: Architecture
title: "Mechanical knowledge gate and capable counters"
description: "Two-stage OKF promotion gate, graph index tier bridge, specificity retrieval and Per-Protocol forced-consumption A11 measurement."
tags: [sef, architecture, knowledge, verification]
status: draft
generated: false
verified: false
created: "2026-12-09"
updated: "2026-12-10"
x-documents: [C-records, C-query, C-adapters, C-evidence, REQ-knowledge-authoring-contracts]
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S5
    title: "Architecture intelligence graph proposal"
    url: ../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md
---

# Mechanical knowledge gate and capable counters

> **Bottom line (I-084, D-050):** Model drafts propose; deterministic code checks and promotes grounded cards; owner decisions stay reserved for empirical holds, policy overrides and open disputes.[^S1][^S5]

## 1. Causal chain

1. **Unchecked drafts compound errors.** When downstream retrieval treats drafts and promoted cards alike, one unverified claim becomes the premise of the next step.
2. **Manual-only promotion starves the top tier.** A gate that blocks every factual card on manual review leaves `knowledge/_canon/` empty in daily work.
3. **An empty canonical tier distorts retrieval.** Consumers either fall back to unverified drafts or reject everything without returning the governing rule.
4. **An unused optional tool measures adoption, not capability.** In EP-05 (`A11`), ephemeral planners called `sef` zero times, so file-read counts measured voluntary CLI adoption (`0%`) rather than graph packet value.

## 2. Two-stage mechanical admission (`kernel/knowledge.py`)

| Stage | Command | Preconditions checked by code | Result |
|---|---|---|---|
| **Stage 1: Verify** | `./sef knowledge verify --write` | Closed-world OKF v0.3 schema, footnote closure, every declared source cited, in-repo source SHA-256 digests, valid internal links, optional `x-quotes` verbatim matches and existing `x-documents` graph nodes. | Marks card `verified: true` and records `x-source-hashes`; card stays in `knowledge/_drafts/`. |
| **Stage 2: Promote** | `./sef knowledge promote --auto` | All Stage 1 preconditions pass **and** no `x-awaiting` empirical wait or `x-contested` flag is set. | Moves card to `knowledge/_canon/`, sets `status: stable`, stamps `x-promoted-by: mechanical-gate`, and updates `knowledge/index.md` and `knowledge/log.md`. |
| **Hold / Override** | `./sef knowledge promote <card> --decision D-###` | Card carries `x-awaiting` (for example `OS-20`) or `x-contested: true`. | `--auto` keeps the verified card in `_drafts/` with its hold reason; `--decision` promotes only when `D-###` is `accepted` in `development/DECISIONS.md`. |

## 3. Graph index bridge and tier census (`kernel/graph.py`)

- **Native OKF tiers in `sef index`:** `kernel/graph.py` maps OKF frontmatter onto `knowledge` view nodes (`okf_tier`, `okf_status`, `verified`, `status: accepted|proposed|superseded`) instead of stamping every Markdown file `implemented`.
- **Automatic hash-drift staleness:** Recorded `x-source-hashes` bind to each node's `subjects` map. If an upstream source file changes after promotion, `sef index`, `sef gaps` and `sef knowledge retrieve --scope canon` mark the card `stale` and block canonical admission until re-verified.
- **Tier census in `sef gaps`:** `sef gaps` and `sef knowledge census` report `canon`, `verified_draft`, `unverified_draft`, `deprecated`, `stale_canon` and active holds on every run.

## 4. Retrieval specificity and governing policy fallback

- **Specificity ordering (`Q4` fix):** `sef knowledge retrieve` orders admitted candidates by epistemic and role specificity (`_canon` → `verified _drafts` → `unverified _drafts` → primary `sources/` and `skills/` → evidence → broad multi-node `architecture/` overview chapters), while preserving `baseline_path_order` for comparison.
- **Policy attachment on canon rejection (`Q6` fix):** When `--scope canon` rejects draft candidates or returns zero canonical cards, `retrieve` attaches `policy_sources` (`skills/okf-authoring/SKILL.md`, `## Canon quarantine`) alongside `rejected` receipts instead of stripping governance policy with rejected claim cards.

## 5. Typed concept schemas and direct code consumption (I-085, D-051)

- **Closed-world `type: Schema` validation:** Cards of `type: Schema` (such as `SCHEMA-engineering-policy`) declare `defines_type` and `fields` (`int`, `float`, `bool`, `str`, `enum`, `list`, `dict`, `node_ref`, `card_ref`). Any card carrying `data:` must match a canonical `type: Schema` card or inline `schema` field definitions; untyped `data` blocks, unknown extra keys and boolean-as-integer coercions fail `sef knowledge verify`.
- **Schema-first promotion and typed relations:** `sef knowledge promote --auto` promotes `type: Schema` drafts ahead of governed instance drafts, and validates `x-relations` edges (including SKOS `broader`, `narrower`, `related`) before projecting them into `sef index`.
- **Zero-LLM runtime consumption:** `kernel.knowledge.load_concepts()` / `get_concept()` and `./sef knowledge export` return deterministic typed `data` dictionaries from `knowledge/_canon/` (demonstrated on `POL-continuity-thresholds`) and fail closed whenever an upstream source file's SHA-256 hash drifts.

## 6. Capable counter: Per-Protocol forced-consumption `A11` (`tools/eval_forced_graph.py`)

Evaluating `sef context` (`48,560`-byte budget) and `sef impact` directly on the frozen URCP tasks (`development/evidence/forced-a11/receipt.json`) isolates graph packet efficacy from CLI adoption habits:

| Task | Mode | Unique files read | Production Python files | Total tokens | Gold file recall | Frozen criteria |
|---|---|---:|---:|---:|---:|---|
| `schema` (`Contract`) | EP-05 plain search | 36 | 23 | 142,178 | 4/4 (100%) | 5/5 PASS |
| `schema` (`Contract`) | **Forced `sef context` packet** | **7 (`-80.6%`)** | **4 (`-82.6%`)** | **14,310 (`-89.9%`)** | **4/4 (100%)** | **5/5 PASS** |
| `contrast` (`WebPlugin`) | EP-05 plain search | 26 | 18 | 166,448 | 2/2 (100%) | 4/4 PASS |
| `contrast` (`WebPlugin`) | **Forced `sef context` packet** | **8 (`-69.2%`)** | **6 (`-66.7%`)** | **12,941 (`-92.2%`)** | **2/2 (100%, 0 contaminations)** | **4/4 PASS** |

[^S1]: [S1: Harness engineering proposal](../sources/2026-12-04_S1_harness-engineering-proposal.md).
[^S5]: [S5: Architecture intelligence graph proposal](../sources/2026-12-04_S5_architecture-intelligence-graph-proposal.md).
