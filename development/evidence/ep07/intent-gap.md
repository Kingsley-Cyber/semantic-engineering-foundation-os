# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-07-knowledge-seed.md
**Revision:** 626970a2988601eff4b51350c81fd62647103e99 plus EP-07 admission records
**Audited at:** 2026-12-06

## Intent Contract

Author the minimum five source-backed draft cards allowed by PLAN P7.
Prove their retrieval on frozen questions, including epistemic contrasts and canonical rejection.
Use the cards in the later P8 planning task; record exactly what that application establishes.
Keep owner promotion separate, retain every failed retrieval, deliver one PR, and prepare P8 without executing it.
No new search service, alternative knowledge authority, runtime changes, recovery trial or original test edit is admitted.

## Actual Runtime

`rg` reads source files directly. `sef relationships` dispatches through `kernel.sef.main` to `kernel.graph.dispatch`.
`kernel.graph.index` reuses the authored compiler, which extracts `x-documents` and Markdown references.
It publishes `.sef/local/graph.sqlite`; `Index.related` returns incident edges with supporting hashes and freshness.
The graph marks file existence as implemented. That field does not establish knowledge admission or semantic truth.
The evaluation consumer must inspect OKF status and canon location for the canonical query.
No knowledge bundle or foundation.toml exists here. PLAN P7 explicitly authorizes this library seed; project adoption is unnecessary.
Search scope: `rg --files`, kernel/graph.py, scripts/validate_okf.py and the repository's three knowledge skills.
No chunked RAG consumer was found. It remains unavailable in this comparison.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | Source-backed draft seed | Five cards, provenance and valid OKF | knowledge directory absent before admission; source-inventory.json preserves source hashes | MISSING | Nothing to retrieve | Frozen questions | Author five cards with index and log | python3 scripts/validate_okf.py knowledge |
| REQ-002 | Actual retrieval with contrasts | Raw commands, returned identities and semantic review | queries.json freezes six questions, gold sections, corpus, methods and rubric before cards exist | MISSING | Usefulness unproven | REQ-001 | Run plain search and public graph queries; review all outputs | Archived receipts and retrieval review |
| REQ-003 | Later useful application | Retrieved knowledge changes a concrete task | P8 planning remains pending | MISSING | Retrieval alone cannot prove use | REQ-002 | Apply upgrade and evidence guidance when authoring P8 | Consumer receipt and P8 plan |
| REQ-004 | Delivery and continuity | Gates, branch PR, queued owner review, next plan | codex/EP-07 created from handoff HEAD; baseline passes | PARTIAL | Phase cannot close yet | REQ-001 through REQ-003 | Verify, deliver, queue owner review, activate P8 | GitHub CI and active-plan selection |

## Directory Contract

`knowledge/_drafts` owns the five authored cards; index.md and append-only log.md own bundle navigation and history.
Sources remain authoritative at their existing paths. Cards cite them and describe their epistemic limits.
Existing vocabulary owns graph identity; cards use documents edges without creating new concepts or a second schema.
`development/evidence/ep07` owns frozen evaluation inputs, receipts, metrics and builder review.
`kernel/graph.py` owns the unchanged public graph interface. No production adapter changes are needed at admission.
`development/execplans` owns phase execution. OWNER_STEPS.md retains promotion and external write boundaries.
No canon directory is created without an admitted record.

## Remediation Order

1. Freeze the five topic questions and the additional canon-only contrast before writing cards.
2. Author and structurally validate the five cards; compile their existing graph links.
3. Execute both methods, review actual semantics and record later P8 planning use.
4. Run gates, deliver the PR, queue review and activate P8 for its next bounded run.

Rollback: revert the isolated EP-07 commits. All host configuration and external repositories remain untouched.

## Verification Record

Baseline graph check exits 0 with 63 historical stale evidence records and no errors or stale generated files.
The unchanged frontmatter suites exit 0: 48 prototype, 24 kernel/recovery and seven graph/proposal checks.
Exact suite output is retained in baseline-prototype.log, baseline-kernel.log and baseline-graph.log.
Both existing OKF bundles and gitleaks pass. UV_CACHE_DIR=/tmp/sef-ep07/uv keeps downloads inside authorized scratch space.
Source extraction ran on the local GPU. Direct checks confirmed S1 sections 2/5/6, S4 section 8 and S5 sections 3/7.
The extraction wrongly inferred absent sources from omitted attachments. That claim is rejected; sources/INDEX.md lists S1 through S9.
queries.json and source-inventory.json preserve the source headings, comparison rules and 479 protected paths.

## Residual Unknowns

This authored corpus is a bounded seed evaluation, not an independent holdout or proof of general graph superiority.
A9 remains partial under D-042; OS-16 and all prior owner outcomes remain open.
Owner knowledge promotion is not authorized. No fresh recovery evaluation or live adoption occurs in EP-07.
