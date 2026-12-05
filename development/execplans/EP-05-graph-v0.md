---
id: EP-05
phase: P5
objective: "Build and measure Graph v0 on a real Python repository, using one selected code-graph provider"
state: blocked
requirements: [REQ-repository-local-authority, REQ-design-implementation-observation-separation, REQ-bounded-graph-context, REQ-evidence-verified-completion, REQ-minimal-justified-tooling]
authority: [D-015, D-016, D-017, D-018, D-019, D-020, D-022, D-026, D-028]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "Restore a permitted fresh planner and run the frozen A11 comparison; keep P6 draft"
x-documents: [C-query, C-compiler, C-adapters, C-evidence, REQ-bounded-graph-context]
---

# EP-05: Graph v0

This living plan follows development/PLANS.md and development/CODEX_BUILD.md.

## Purpose / Big Picture

Deliver PLAN section 9 P5, including its real-repository impact contrast and A11 comparison.
The graph must recover useful dependencies and produce bounded task context from authoritative source files.
Graph size, connectivity, a valid schema or fluent model output cannot prove that outcome.
The graph stays optional unless A11 shows equal planning correctness with fewer files read or tokens.

## Progress

- [x] 2026-12-05T22:16:15+00:00: Read primary S5 research, survey reuse options and map current production paths.
- [x] 2026-12-05T22:16:15+00:00: Compare graft and CRG on captured URCP; select CRG 2.4.0 under D-031.
- [x] 2026-12-05T22:29:13+00:00: Public SQLite index, pinned CRG adapter, provenance, freshness and bounded context pass five public tests.
- [ ] Finish A11 after runtime recovery. Real URCP impact, contrast, bounded context, freshness and reproducibility pass.
- [x] 2026-12-05T22:34:55+00:00: All local gates pass: 48 prototype, 22 kernel, five graph tests, both OKF bundles and secret scan.
- [x] 2026-12-05T22:36:59+00:00: Pushed implementation 8492b00 and opened draft PR #6.
- [x] 2026-12-05T22:40:13+00:00: cb7de2a passes all implementation CI jobs on push 47577914662 and PR 47577920131.
- [x] 2026-12-05T22:40:13+00:00: Preserve OS-9 and blocked A11; leave EP-06 draft. Final evidence checkpoint changes no implementation.

## Surprises & Discoveries

The first implementation commit omitted the regenerated components registry. cb7de2a publishes that compiler output; both implementation CI runs then pass.

The public proof finds four schema importers; its unrelated query excludes every schema importer.
The measured context uses 47,327 of 48,560 bytes, including JSON metadata and the terminating newline.
Local model startup still returns HTTP 500. An alternate ornith model returns the same failure.
Fresh Codex cannot initialize its in-process app-server client: Operation not permitted.
The A11 task produced no answer or usage receipt. The other task/mode executions remain unrun.

EP-04's live adoption and fresh-language recovery remain owner actions, not completed observations.
URCP's native suite has environment failures recorded under OS-6 and compared without changing assertions.
Language forbids another fresh-maintainer evaluation without an explicit owner extension.
Do not spend that evaluation authorization on this graph phase or assume that it was granted.

## Decision Log

D-033 preserves the failed A11 runtime attempts and leaves that acceptance gap open.
D-031 selects CRG from the same-source comparison. D-032 records the failed GPU startup and direct-reading fallback.
The admitted index slice and frozen A11 criteria are in development/evidence/ep05/.

D-020 authorizes an evidence-based assistant choice between graft and Code Review Graph.
Record the winner in development/DECISIONS.md as assistant; never write an accepted row.
D-009 keeps Beads optional. EP-04's authored lifecycle trial does not establish parallel-agent benefit.
D-026 permits this phase after EP-04's in-repo delivery while OS-7 and OS-8 remain open.
Apply D-028 to environment failures and record each judgment. Preserve assertions and honest failure outputs.

## Outcomes & Retrospective

CRG powers the public SQLite path. Real URCP schema impact agrees with direct source inspection and graft.
A11 remains blocked before planning starts. No correctness, token-saving or adoption-value claim is justified.
Draft PR #6 delivers the implementation and evidence. All local gates and implementation CI pass.
EV-ep05-implementation-ci compares 380 implementation/proof subjects with tested cb7de2a.
The owner-acceptance job fails on inherited accepted rows. OS-1 retains review and merging.
EP-05 stays blocked, with only its A11 execution/comparison gap open. EP-06 remains draft.
The final checkpoint changes planning/evidence only. Inspect its own CI through PR #6.

## Context and Orientation

Read AGENTS.md, SESSION_STATE.md, PLAN sections 5.5, 5.7, 5.11, 9 and A11 in section 10.
Read S5 and S6 through sources/INDEX.md; preserve their original bytes.
Read architecture/index.md, the existing graph vocabulary and its query/context contracts.
Trace root sef into kernel/sef.py and trace tools/sef_graph.py's compiler, queries, evidence and context paths.
The current graph prototype is not proof that the required public Graph v0 path exists.
Use the intent-gap skill to distinguish working paths from documented plans and authored examples.
Use local GPU offload for bulk extraction, then check its decisive claims against sources and runtime behavior.

Existing code-view candidates include graft, codegraph, graphify, URCP context, SCIP and Tree-sitter.
Survey Aider's repo-map design without treating old activity or maintenance claims as current facts.
Inspect installed versions, command help and licenses. Use primary research and official tool sources.
PLAN requires the github-oss-radar / oss-scout reuse check before building an engine.
Find that skill locally; if unavailable, record the fact and perform the equivalent upstream inspection through gh.
Do not install host hooks, edit Git configuration or write to live external repositories.

## Plan of Work

First verify existing gates and record source identities for a real Python repository.
Use a scratch copy with relevant working bytes; do not substitute an invented fixture for real-repository acceptance.
Read RepoGraph, SCIP, Aider's repo-map design and Talk Like a Graph from primary sources.
Separate the research findings from hypotheses about this implementation.

Run graft and Code Review Graph against the same source revision and tasks.
Record actual commands, versions, outputs, source hashes, unsupported cases and operational costs.
Compare consumers against direct source inspection and grep; distinguish static extraction from observed execution.
Choose one provider using this evidence. Keep one code-view integration rather than duplicate hooks or indexes.
Survey other named tools for reuse; do not create competing providers without a demonstrated contract gap.

Map missing behavior onto the existing kernel, graph and adapter boundaries before adding files.
Keep one reproducible SQLite index for intent, architecture, Python code, planning and evidence views.
Preserve the existing semantic vocabulary and source authority. Generated records never become a second mutable canon.
Every edge carries its reliability status, source path and source version or hash.
Use declared, extracted, observed, inferred, stale and unresolved as PLAN defines them.
Do not call static imports observed behavior or promote LLM guesses into accepted intent.

Expose overview, explain, relationships, consumers, impact, resume and gaps through public sef commands.
Preserve the existing continuity resume behavior and manifest mappings.
Build deterministic task packages containing TASK, AUTHORITY, SEMANTICS, ARCHITECTURE, CODE, IMPACT and OPEN.
Resolve exact references and aliases, traverse typed edges, include required contracts, and rank optional context.
Use an explicitly supplied budget or a measured derivation. Never invent a default quota or acceptance threshold.
Account for omitted content and stale inputs; do not hide missing context behind a successful command exit.

For acceptance, select an actual schema with consumers in the captured repository.
Run sef impact for that change and compare named consumers with grep, source review and graft output.
Run the unrelated-change contrast and confirm it does not report those consumers.
Keep authored fixtures only for narrow mechanics, labeled separately from this real-repository proof.
Rebuild from recorded sources and prove stale support cannot retain an unqualified current status.

For A11, use the same tasks and correctness criteria for plain exploration and graph-assisted planning.
Freeze criteria before comparing results. Measure files read or tokens using actual receipts.
Use fresh contexts without supplying expected answers or the builder's verdict.
Record model/provider identity, prompts, source hashes, outputs, failures and review limitations.
If graph planning is less correct or does not reduce reads/tokens, retain optional status and report that outcome.
Do not replace the comparison with schema validation, graph counts or a hand-authored successful response.

## Concrete Steps

From this checkout:

    git status --short --branch
    git switch -c codex/EP-05
    python3 tools/sef_graph.py check

If already on codex/EP-05, resume its committed Progress without recreating the branch.
Run all frontmatter gates; use UV_CACHE_DIR=/tmp/sef-ep05-uv for disposable dependency caches.
Inspect public tool help before constructing bake-off commands. Record exact commands after resolving installed interfaces.
Write a contract and gap matrix before implementation. Admit one dependency-ready slice at a time.
Record executable proof through tools/sef_graph.py evidence run; inspect the recorded child exit.
After each verified slice, update this plan and SESSION_STATE, compile, check and commit.
Run gitleaks, push only codex/EP-05, update its PR and inspect implementation CI for the delivered revision.

## Validation and Acceptance

The provider choice has a reproducible same-repository comparison and an assistant decision row.
The public commands reach one index and preserve authoritative source mappings and continuity behavior.
Edges expose provenance, reliability and freshness. Context stays within its justified budget.
The real schema-change impact matches checked consumers; the unrelated contrast excludes them.
A11 records actual same-task results and keeps the graph optional unless its stated criterion holds.
All original assertions remain intact. Pre-existing environment failures retain D-028 before/after evidence.
Implementation gates and delivered-revision CI pass; owner-acceptance remains separately reported.

## Idempotence and Recovery

Rebuild derivative indexes from pinned sources. Preserve native working files, tests and repository authority.
Keep caches in scratch storage. Capture tool outputs before discarding any trial directory.
Use D-028's alternate approach after repeated failures; stop only when required acceptance cannot be met.
Queue genuine owner-only actions with exact commands and undo under D-026; continue independent work.

## Artifacts and Notes

Public integration: public-proof.json and verify_public.py. Unified authored/code index: EV-ep05-unified.
A11 startup failure: a11-attempt.json, its exact prompt, source snapshot and EV-ep05-a11-blocked.
run_a11.py preserves fresh process outputs and stops on failure; successful outputs still require frozen-criteria review.
OS-9 identifies the permitted-host retry. EP-06 remains draft until this plan can finish its comparison.

Create only artifacts that prove this phase: source identities, research notes, bake-off receipts, integration and A11 evidence.
Keep secrets and unrelated private source data outside Git history. Do not edit generated graph files by hand.
After verified delivery, mark EP-05 done and activate a self-contained P6 complete-cycle ExecPlan.
Preserve P6's source change, implementation, evidence, change capture and A9/A10 acceptance requirements.
Leave P6 execution to its next bounded launcher run.

## Interfaces and Dependencies

kernel/sef.py owns public CLI dispatch and existing continuity behavior.
tools/sef_graph.py and the admitted adapter boundary own graph compilation, provenance and derived queries.
The selected provider owns Python code extraction. Repository records continue to own intent and acceptance.
SQLite is derivative storage. Host models interpret bounded context but do not decide deterministic freshness or authority.
