---
id: EP-09
phase: P9
x-documents: [OP-drift]
objective: "Connect intended behavior to observed execution and turn a documented recurring failure into an exercised check"
state: done
requirements: [G7, G9, A12, REQ-evidence-verified-completion]
authority: [D-010, D-015, D-016, D-017, D-018, D-019, D-026, D-028, D-042, D-045]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay tools.test_recovery_surface tools.test_audit_cli tools.test_upgrade_cli
  - uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_graph_cli tools.test_graph_alias tools.test_change_cli
  - uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_observed_cli tools.test_observed_check tools.test_observed_identity
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - python3 scripts/validate_okf.py knowledge
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "Owner reviews PR #10 and OS-20 during authorized real use; no next roadmap phase or runner is admitted"
---

# EP-09: Observed execution and learning

P9 must distinguish intended, implemented and observed behavior. Existing files and fluent summaries cannot prove actual execution.
The in-repository work is delivered. Full P9 acceptance remains partial until OS-20 observes later natural use.

## Purpose / Big Picture

Implement PLAN P9 and A12: an execution view from structured logs or traces, public sef flow and sef drift, and failure-to-check learning.
Keep the existing graph as a derivative. Preserve source identities, failed executions and uncertainty.
A real recurring failure must motivate a check that later detects that failure. An authored replay proves only the exercised detector.
Live use over time remains a separate owner outcome under D-026 when it cannot occur during this bounded run.

## Progress

- [x] 2026-12-06T01:58:02.250007+00:00 Inspect existing execution paths and failure records; freeze the behavior contract and learning case.
- [x] 2026-12-06T02:04:53.919672+00:00 Implement immutable ingestion, public flow/drift and source-backed observed graph relationships.
- [x] 2026-12-06T02:09:01.636280+00:00 Exercise failure-derived VERIFIED enforcement and archive actual receipt replay; queue later use as OS-20.
- [x] 2026-12-06T02:23:11.153931+00:00 Pass local gates, inspect implementation CI, deliver draft PR #10 and preserve OS-20 as an open outcome.

## Surprises & Discoveries

GitHub log retrieval first failed because its cache path was outside the sandbox. The job-logs API preserved the actual log.
The original CI workflow was restored byte-for-byte; new checks remain separate recorded local gates.

First review reproduced duplicate receipt aliases counting twice and ignored source files receiving false stale labels.
The adapter now rejects duplicate content identities and includes explicit source references in graph freshness inputs.
New regression tests cover both defects. All original tests remain unchanged.
The first complete gate run passed before these corrections; its receipts remain under final-gates.json.

The first recorder invocation treated an environment assignment as an executable. The retained log records its failure.
Using env fixes invocation without changing the recorder. Ten public observation and existing graph tests pass.
The initial documentation reference needed OP-flow in the operation registry; compilation now resolves it.

EP-08 delivered audit and guarded baseline migration mechanics. Its captured language migration retains 24 native test passes.
Its first migration attempts exposed actual Copier conflicts and duplicate TOML replay; the failed receipts remain under evidence/ep08.
Live adoption, live A5 and weekly scheduling remain unobserved under OS-7, OS-18 and OS-19.
A9 remains partial under D-042. P9 does not authorize another language recovery evaluation.

## Decision Log

D-047 implementation uses an explicit Observed runs table column. Each referenced run must match before VERIFIED passes.
Rows without that column retain their existing checks. No semantic answer grading or graph dependency enters sef check.
OS-20 preserves later natural use under D-026. Historical replay cannot close that acceptance.

D-047 admits contract.md, recovery-launch.json and cases.json before implementation. Original identities are frozen in originals.json.
The selected recurring failure is EP-06 app-server startup refusal. The successful contrast establishes only process completion.

D-010 keeps one graph and a deterministic kernel. D-026 queues owner-only observations without fabricating acceptance.
D-045 permits honest partial outcomes after the allowed attempts. It never permits weakening tests or relabelling failures.
Inspect candidate real failures before selecting the learning case. Record the choice as an assistant decision.
No timestamp cutoff, event quota, confidence threshold or performance budget is admitted without project authority or measured necessity.

## Outcomes & Retrospective

EP-09 is done under D-026; full P9 acceptance remains partial. A12 passes for the frozen mechanical contract.
Public observe, flow and drift preserve original receipts, statuses, source freshness and explicit uncertainty.
The existing graph receives observed relationships. Static references never establish historical executed-code identity.
F-001 connects both actual startup failures to a draft lesson and the public VERIFIED check.
Both failures are rejected; the permitted launch matches process expectations only. A9 remains partial under D-042.

Local results pass: 48 prototype, 28 kernel, seven graph/proposal and eight observation tests. All three OKF bundles pass.
Review corrected duplicate receipt identities and false stale labels for explicitly imported ignored sources.
Original tests, frozen contracts, sources, accepted decisions, protected launcher and CI workflow remain unchanged.
Gitleaks reports no leaks. All 473 protected original paths retain their hashes.

Implementation commit b7521f4 passes all implementation jobs on push 47597616217 and PR 47597619443.
verify_ci.py binds 151 runtime, test and proof paths to that commit. New observation tests ran locally on macOS.
The separate owner-acceptance job flags inherited D-022, D-024 through D-028, D-042 and D-045.
Its raw log is retained. Draft PR #10: https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/pull/10 .

OS-20 retains later natural recurrence and live deployment. Historical replay cannot satisfy later-use acceptance.
The new observation path remains unobserved on Linux and Windows. Earlier owner outcomes remain open.
No recovery evaluation, live project, host configuration, knowledge promotion or owner acceptance changed.
This final checkpoint records delivery and acceptance limits. P9 ends the roadmap; no next phase or runner is created.

## Context and Orientation

Read AGENTS.md, SESSION_STATE.md, PLAN sections 5.4, 5.5, 5.10, 9 and A12, and development/CODEX_BUILD.md.
Read kernel/graph.py, kernel/sef.py, architecture/graph/vocabulary.yaml, architecture/graph/operations.yaml and current evidence recording.
Inspect development/evidence/ep06 and ep08 command/event receipts, failed execution records, and existing failure/lesson procedures.
Use local GPU extraction first for repeated reading across many records. Confirm every selected source and event with targeted checks.
Only accepted decisions control conflicts. Keep planned flows, static code relationships and actual runtime events distinct.

## Plan of Work

Create codex/EP-09 from the current HEAD. Run the unchanged baseline gates and inventory public runtime wiring.
Write an intent-gap report with source-to-ingestion-to-query tracing, directory ownership and executable acceptance.
Select a real operation whose intended sequence and actual events can be compared without guessing semantic intent.
Freeze the source corpus, expectation authority and contrast cases before evaluating outputs.

Reuse existing structured command receipts where their fields suffice. Add only the event contract needed for the selected public path.
Persist original event bytes or immutable source references before deriving graph relationships.
Record observed edges with source hashes, execution status and supporting events. Never turn imports or inferred relationships into observed edges.
Keep missing observations unknown. Mark changed inputs stale by identity. Dates establish order and age only.

Expose sef flow to inspect the selected execution, supporting events, failures and source freshness.
Expose sef drift to compare explicit intended contracts with static implementation and observed execution.
Demonstrate an actual mismatch and a matching contrast through the public CLI. A fabricated trace is a fixture, not independent execution.
Use an authorized scratch capture if live writes are outside scope; preserve that limitation in the result.

Select a recurring failure documented by actual earlier occurrences. Trace it from the project failure record into a draft lesson.
Add the smallest deterministic check that detects the admitted mechanical condition without grading prose by keywords.
Exercise the check against retained real failure evidence and a corrected contrast, preserving original tests and outputs.
Observe a later real occurrence if one exists during authorized work. Do not deliberately sabotage live work or manufacture recurrence.
If later real use cannot be observed, record that acceptance gap and queue the exact owner observation under D-026.

Run each frontmatter gate and record evidence through tools/sef_graph.py evidence run. Inspect child exits.
Commit each verified step, scan secrets, push only codex/EP-09 and open one PR against main.
Review actual implementation CI and keep the separate owner-acceptance result visible.
P9 is the final roadmap phase. Do not create another active phase or continuation runner without a stated project outcome.

## Concrete Steps

```sh
git status --short --branch
git switch -c codex/EP-09
python3 tools/sef_graph.py check
```

Use /tmp/sef-ep09 for scratch and UV_CACHE_DIR=/tmp/sef-ep09/uv for dependency commands.
Preserve original test/source identities before edits. Add only checks that prove the admitted flow, drift and learning contract.
Update Progress and SESSION_STATE at material boundaries. Compile after graph or decision changes, then check before committing.
Run gitleaks before pushing. Use gh for GitHub; do not change Git hooks, Git configuration or the protected launcher.

## Validation and Acceptance

A12 requires an observable discrepancy between explicit intended behavior and actual execution, explained through source-backed public queries.
The matching contrast must not report the same discrepancy. Missing or stale observations must remain explicit.
Ingested events retain original provenance and status. Failed commands cannot become successful observations.
The lesson names actual recurring failure evidence. Its check catches the admitted condition and accepts the corrected contrast.
Replay proves the detector; only observed later use closes PLAN P9's later-occurrence acceptance.
All prior tests remain unchanged except explicit D-045 authority, and all material failures remain visible.
Live and time-dependent gaps stay open with exact owner procedures. In-repository completion must not be presented as complete live acceptance.

## Idempotence and Recovery

Reingestion must preserve original evidence and avoid duplicate logical events. Reject conflicting identities rather than replacing history.
Derived indexes can be rebuilt from unchanged sources. Preserve all unsuccessful attempts and their raw events.
Do not rewrite requirements to match observed code. Record unresolved mismatches and the smallest authorized correction.

## Artifacts and Notes

Keep frozen contracts, source identities, observed receipts, comparisons and lesson evidence under development/evidence/ep09.
Use the existing knowledge admission lifecycle; draft lessons are not owner-promoted canon.
Retain the full owner-step queue. End the bounded run after verified delivery and honest final outcome recording.

## Interfaces and Dependencies

kernel/sef.py owns public dispatch. kernel/graph.py owns the existing graph adapter and derived index.
Original trace or command receipts remain evidence sources. The graph stores references and observed relationships, not a competing event authority.
Reuse existing structural checks and evidence recording. Do not add a telemetry service or orchestration framework without demonstrated necessity.
