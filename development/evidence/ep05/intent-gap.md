# Codebase Intent Gap Analysis

**Verdict:** PASS
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-05-graph-v0.md
**Revision:** 2906ef7 plus final planning/evidence checkpoint
**Audited at:** 2026-12-05T22:54:10.661326+00:00

## Intent Contract

Deliver optional Graph v0 for a real Python repository, through public sef commands.
Choose one extraction provider using the same captured sources and tasks.
Connect intent, architecture, Python code, planning and evidence in one derivative SQLite index.
Expose provenance and freshness; build deterministic bounded task packages.
Prove a schema-consumer impact and an unrelated contrast against inspected source and graft.
Measure plain and graph-assisted planning using fresh contexts, fixed criteria and actual receipts.
Deliver verified commits, one private PR, delivered-revision CI and the P6 plan.
Preserve original tests, source authority, continuity mappings and owner-only boundaries.

## Actual Runtime

`sef` imports `kernel.sef.main`, which registers and dispatches graph commands to `kernel.graph`.
`index` reads Git-visible working bytes, uses CRG 2.4.0 and publishes `.sef/local/graph.sqlite` atomically.
The prototype compiler supplies authored records. CRG owns Python extraction; its scratch database is removed after publication.
Queries read the published index and compare all source hashes. Changed supports qualify edges as stale.
`context` requires fresh inputs and measures its complete UTF-8 JSON output against the supplied budget.
`resume` continues loading foundation.toml mappings and the original state file.
The real proof uses captured URCP plus the reviewed EP-04 adoption patch, entirely in scratch.
Its four schema importers agree with source inspection and recorded graft edges. The unrelated query excludes them.
A11's permitted-host retry produces four fresh answers. Both graph-enabled runs use plain exploration only.
The receipt audit records actual reads and tokens; builder review applies every frozen content criterion.
D-034 closes the comparison with A11's optional fallback. Graph-assisted benefit remains unproven.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-EP05-provider | One selected provider | Same-source build and consumer receipts | entrypoint: CRG/graft commands in bakeoff.json; wiring: pinned installed providers; outcome: four matching schema imports, D-031; verification:PASS verify_bakeoff.py | WORKING | Provider choice supported | Captured source | No remaining implementation change; retain the cited proof | python3 development/evidence/ep05/verify_bakeoff.py |
| REQ-EP05-index | Public unified index | CLI reaches SQLite and authored/code views | entrypoint: sef index/overview/explain; wiring: kernel.sef.main to kernel.graph.index/dispatch; outcome: one SQLite file and preserved mappings; verification:PASS public-proof.json and tools.test_graph_cli | WORKING | Public graph available | Provider | No remaining implementation change; retain the cited proof | python -m unittest tools.test_graph_cli; python sef index; python sef overview |
| REQ-EP05-context | Bounded truthful context | Budget, required sources, omissions, stale rejection | entrypoint: sef context; wiring: Index.context; outcome: 47,327 bytes within measured 48,560-byte allowance; verification:PASS public-proof.json, deterministic output and stale rejection | WORKING | Mechanical context contract holds | Index | No remaining implementation change; retain the cited proof | python development/evidence/ep05/verify_public.py --output /tmp/sef-ep05-public-proof.json |
| REQ-EP05-impact | Real consumer contrast | Source-reviewed consumers and unrelated exclusion | entrypoint: sef impact; wiring: Index.impact typed traversal; outcome: four matching schema importers and disjoint unrelated consumers; verification:PASS public-proof.json | WORKING | Static impact established | Index | No remaining implementation change; retain the cited proof | python development/evidence/ep05/verify_public.py --output /tmp/sef-ep05-public-proof.json |
| REQ-EP05-A11 | Frozen same-task comparison and optional fallback | Fresh outputs, content review, actual read/token receipts | entrypoint: run_a11.py on permitted host; wiring: four fresh Codex processes; outcome: a11-retry/, all criteria pass under builder review, zero graph use, D-034 retains optional status; verification:PASS audit_a11.py and a11-review.md | WORKING | Comparison complete; graph benefit unproven | Preserved source and frozen criteria | No further experiment required for the optional outcome | python3 development/evidence/ep05/audit_a11.py; review all criteria in a11-review.md |
| REQ-EP05-delivery | Verified delivery | Local gates, branch PR, implementation CI | entrypoint: private draft PR #6; wiring: check.yml on push and PR; outcome: all implementation jobs pass on 2906ef7, 397 matching subjects; verification:PASS EV-ep05-reviewed-ci | WORKING | Comparison and implementation delivered | Reviewed evidence | No further implementation change required | Recorded CI subjects |

## Directory Contract

`kernel/sef.py` owns CLI dispatch and continuity. Keep manifest roles authoritative.
`tools/sef_graph.py` owns existing vocabulary, authored records, prototype compilation and evidence recording.
kernel/graph.py owns provider import, SQLite queries and bounded context.
Provider artifacts and SQLite remain disposable; do not add a second editable schema authority.
`development/evidence/ep05` owns comparison receipts and executable acceptance.
`tools/` owns regression checks. Existing assertions remain unchanged.

## Remediation Order

1. Capture URCP; read primary research; compare installed graft and pinned CRG.
2. Admit the selected provider through public CLI, then verify derivative persistence and provenance.
3. Prove impact, bounded context, freshness and continuity; run the frozen planning comparison.
4. Run all gates; record evidence, deliver PR and activate P6 only when permitted by actual outcomes.

Each slice rolls back through its own commit. Scratch captures never modify live URCP.

## Verification Record

`python3 tools/sef_graph.py check`: exit 0; no errors, warnings or stale generated files.
The frontmatter prototype suite passed 48 tests; the kernel suite passed 22 tests.
Both OKF bundles passed. Baseline logs are in /tmp/sef-ep05.
`offload` failed twice on qwen4-35b-a3b and once on qwen3.8-27b with upstream HTTP 500.
No model output was produced. Direct source reading is the fallback.

## Residual Unknowns

A11 records graph access unused. It cannot attribute read/token differences to graph assistance.
Its optional fallback satisfies the comparison obligation; mandatory adoption remains unproven and is not claimed.
Context usefulness and symbol-level recall beyond the measured file imports remain unproven.
Implementation CI passes; the separate owner-acceptance job retains inherited accepted-row failures.
P6 is active for the next bounded run. This handoff executes no P6 work.
Earlier owner outcomes OS-1 through OS-8 retain their recorded state.

Current public proof: verify_public.py exits 0; four real schema consumers agree and stale support is rejected.
The context budget derives from measured required output, serialized consumer contents and relationship output.
Five authored public-CLI tests pass; these mechanics do not replace A11 or independent review.

cb7de2a passes implementation CI on push 47577914662 and PR 47577920131.
The initial missing-registry failure remains in ci-first-failure.log. The generated output is now published.

Resumed baseline: 48 prototype checks pass. The combined kernel/graph invocation omitted CRG and failed five graph checks.
The invocation error log remains preserved. Corrected validation supplies CRG 2.4.0 without changing any assertion.
All 161 scratch snapshot hashes and 13 copied receipt files match. Both OKF bundles and receipt secret scan pass.
EV-ep05-reviewed-gates preserves an invocation exit 2; shell operators were passed as unittest arguments.
The final invocation uses an explicit shell and the pinned dependencies. No test or assertion changed.
EV-ep05-review-final-gates passes all 48 prototype and 27 kernel/baseline/graph checks with their original assertions.

2906ef7 passes all implementation jobs on push 47579714759 and PR 47579718518.
The separate owner-acceptance job fails on inherited accepted decisions; OS-1 retains review and merging.
The final checkpoint changes planning and delivery evidence only. Its own CI remains visible in PR #6.
