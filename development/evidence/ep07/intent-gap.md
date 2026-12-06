# Codebase Intent Gap Analysis

**Verdict:** PASS
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-07-knowledge-seed.md
**Revision:** 8c2309c plus EP-07 cards, retrieval, review and P8 draft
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
| REQ-001 | Source-backed draft seed | Five cards, provenance and valid OKF | entrypoint: knowledge/index.md; wiring: five draft links with source footnotes and documents edges; outcome: five proposed cards; verification:PASS validate_okf.py knowledge, seven files, no warnings | WORKING | Seed is readable and discoverable | Frozen questions | Preserve draft status and the recorded proof | python3 scripts/validate_okf.py knowledge |
| REQ-002 | Actual retrieval with contrasts | Raw commands, returned identities and semantic review | entrypoint: rg and sef relationships; wiring: run_retrieval.py follows frozen methods; outcome: all topic cards found, canon candidates rejected, Q6 policy retrieval missing and Q4 distractor retained; verification:PASS audit.py; review.md grades every question without changing criteria | WORKING | Bounded discoverability proven; wider usefulness unknown | REQ-001 | None; preserve limitations | python3 development/evidence/ep07/audit.py |
| REQ-003 | Later useful application | Retrieved knowledge changes a concrete task | entrypoint: Q5/Q3 graph receipts; wiring: builder applies retrieved guidance; outcome: EP-08 requires version ownership, reviewable migration, override preservation and observed undo; verification:PASS application.md maps source passages to actual plan sections | WORKING | Later planning use observed, no causal benefit claim | REQ-002 | Preserve the plan application record and its limits | Inspect application.md, Q5/Q3 receipts and EP-08 |
| REQ-004 | Delivery and continuity | Gates, branch PR, queued owner review, next plan | entrypoint: gh run view and launcher active_plan; wiring: delivery.py checks raw CI, tested bytes and phase state; outcome: draft PR #8, implementation CI success, OS-17 open, EP-08 sole active; verification:PASS delivery.py | WORKING | In-repo phase delivered; owner review separate | REQ-001 through REQ-003 | Preserve queued review and prior limitations | python3 development/evidence/ep07/delivery.py |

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

Baseline graph check passed. The resumed check reports 65 historical stale evidence records, no errors and no stale generated files.
The unchanged frontmatter suites exit 0: 48 prototype, 24 kernel/recovery and seven graph/proposal checks.
Exact suite output is retained in baseline-prototype.log, baseline-kernel.log and baseline-graph.log.
Both existing OKF bundles and gitleaks pass. UV_CACHE_DIR=/tmp/sef-ep07/uv keeps downloads inside authorized scratch space.
Source extraction ran on the local GPU. Direct checks confirmed S1 sections 2/5/6, S4 section 8 and S5 sections 3/7.
The extraction wrongly inferred absent sources from omitted attachments. That claim is rejected; sources/INDEX.md lists S1 through S9.
queries.json and source-inventory.json preserve the source headings, comparison rules and 479 protected paths.
Final unchanged suites pass: 48 prototype, 24 kernel/recovery and seven graph/proposal checks; final-*.log preserves output.
audit.py exits 0: ten original sources, 479 protected paths, 268 archived files, six questions and 44 final commands.
The first execution failed parsing missing frontmatter. The second used argument order; final path sorting follows the frozen procedure.
Every attempt remains archived. No further retrieval round ran; the semantic review retains missing policy retrieval and the earlier distractor.
The local model supplied leads, not verification. Direct checks rejected its mistaken Q3 distractor identity and Q6 filter-change suggestion.

Push 47591479149 and PR 47591483786 complete all implementation jobs successfully on cbb545f.
The separate owner-acceptance job flags only D-022, D-024 through D-028 and supplied D-042; its raw failure is preserved.
ci-subjects.json binds 773 unchanged behavior and proof paths to that tested commit.
The final checkpoint changes delivery and planning records. delivery.py verifies the next plan using the unchanged launcher selector.

## Residual Unknowns

This authored corpus is a bounded seed evaluation, not an independent holdout or proof of general graph superiority.
A9 remains partial under D-042; OS-16 and all prior owner outcomes remain open.
Owner knowledge promotion is not authorized. No fresh recovery evaluation or live adoption occurs in EP-07.
Q6 returns no policy source; its correct rejection uses the predeclared consumer rule. Native graph canon admission is not implemented or claimed.
P8 is a written consumer artifact, not executed upgrade proof. OS-17 retains owner review and promotion.
Draft PR #8 delivers EP-07; owner-acceptance remains an inherited failure. No independent semantic acceptance is claimed.
