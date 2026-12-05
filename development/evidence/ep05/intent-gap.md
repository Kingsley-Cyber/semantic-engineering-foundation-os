# Codebase Intent Gap Analysis

**Verdict:** FAIL
**Repository:** /Users/king/Documents/semantic-engineering-foundation-os
**Plan:** development/execplans/EP-05-graph-v0.md
**Revision:** e6127886bbb3c243cfb5f0b2e3fa44044e90425d; EP-05 branch
**Audited at:** 2026-12-05T22:15:00Z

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

`sef` imports `kernel.sef.main`; its parser exposes continuity commands only.
`resume` loads foundation.toml mappings and the original state file.
`tools/sef_graph.py` loads authored records and extracts local files into its in-memory Graph.
`compile` emits graph.json and Markdown views. Its queries bypass the public CLI.
The prototype has no SQLite path or external Python provider registration.
Existing edge `status` records design acceptance; `origin` records extraction provenance.
Neither field alone establishes current evidence freshness for a code-graph consumer.

## Gap Matrix

| ID | Requirement | Expected evidence | Observed evidence | Status | Impact | Dependency | Smallest remediation | Verifier |
|---|---|---|---|---|---|---|---|---|
| REQ-EP05-provider | One selected provider | Same-source build and consumer receipts | Installed graft 0.18.0; CRG absent | MISSING | Extraction unproven | Research | Run both on captured URCP | Bake-off receipts |
| REQ-EP05-index | Public unified index | CLI reaches SQLite with all required views | `rg` of kernel/sef.py parser finds continuity commands only | MISSING | Graph unavailable publicly | Provider | Add one graph module and dispatch | Public command integration |
| REQ-EP05-context | Bounded truthful context | Budget, required sources, omissions, stale rejection | Prototype context counts nodes; no public package | PARTIAL | Agent context unproven | Index | Package typed context with explicit byte budget | Public budget/freshness proof |
| REQ-EP05-impact | Real consumer contrast | Source-reviewed consumers and unrelated exclusion | No public impact command | MISSING | Required acceptance absent | Index | Execute on captured schema | Real-repository proof |
| REQ-EP05-A11 | Same-task planning comparison | Fresh outputs and read/token receipts | No EP-05 comparison | MISSING | Adoption remains optional | Context | Freeze criteria and run both modes | Comparison receipts |
| REQ-EP05-delivery | Verified delivery | Local gates, branch PR, implementation CI | Baseline passes; no EP-05 changes delivered | PARTIAL | Delivery incomplete | Other rows | Verify, commit, push and inspect CI | Recorded CI subjects |

## Directory Contract

`kernel/sef.py` owns CLI dispatch and continuity. Keep manifest roles authoritative.
`tools/sef_graph.py` owns existing vocabulary, authored records, prototype compilation and evidence recording.
The admitted graph adapter will own provider import, SQLite queries and bounded context.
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

A11 needs an executing fresh model; local model startup currently fails.
Provider recall, context sufficiency and delivered CI remain unmeasured.
Earlier owner outcomes OS-1 through OS-8 retain their recorded state.
