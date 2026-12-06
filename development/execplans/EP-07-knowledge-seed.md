---
id: EP-07
phase: P7
objective: "Author source-backed OKF knowledge cards and prove retrieval with real questions and contrast cases"
state: done
requirements: [REQ-knowledge-authoring-contracts, REQ-single-source-integration, REQ-evidence-verified-completion]
authority: [D-013, D-015, D-016, D-017, D-018, D-019, D-026, D-028, D-042]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_evidence_replay
  - uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay tools.test_recovery_surface
  - uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_graph_cli tools.test_graph_alias tools.test_change_cli
  - python3 scripts/validate_okf.py prompts
  - python3 scripts/validate_okf.py architecture
  - python3 scripts/validate_okf.py knowledge
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "Next bounded run executes EP-08 from current HEAD; preserve OS-17 and prior owner outcomes"
---

# EP-07: Knowledge seed

D-042 accepts EP-06 with A9 partial and authorizes P7. This is the sole active plan for the next bounded run.
Create its branch from the EP-06 handoff HEAD. Do not start another launcher during the handoff run.

## Purpose / Big Picture

Deliver PLAN P7's knowledge seed and observed retrieval evidence.
Author 5–10 cards, as PLAN P7 specifies, using the smallest set that covers the admitted questions.
Candidate topics include harness engineering, ExecPlans, traceability, compaction, reward hacking, two-harness separation and baseline upgrades.
The two-harness rule separates development continuity from product runtime intelligence; it does not mean the two agent hosts.
Include three views of truth and edge reliability when the source-backed questions require them.
Valid Markdown proves structure only. Retrieval must return useful, correctly scoped source content.

## Progress

- [x] 2026-12-06T00:51:09.743808+00:00 Read accepted decisions, inventoried sources, and recorded intent-gap.md. Baseline gates pass.
- [x] 2026-12-06T00:51:09.743808+00:00 Froze queries.json and source-inventory.json before authoring five cards.
- [x] 2026-12-06T01:06:54.235924+00:00 Authored five draft cards; compared six frozen questions with retained failures and builder review. P8 planning applied retrieved guidance.
- [x] 2026-12-06T01:11:09.715963+00:00 Recorded passing local evidence and implementation CI; delivered draft PR #8. Activated self-contained EP-08 for the next run.

## Surprises & Discoveries

The first retrieval execution stopped at Q6: the new consumer parser assumed every returned file had YAML frontmatter.
`development/PLANS.md` has none. Its Markdown separator parsed as a string, causing AttributeError.
The corrected parser treats files without opening frontmatter as having no admission metadata; they still fail canon admission.
No assertion, query, source, method or acceptance criterion changed. retrieval-attempt1 preserves its driver and every completed command.
This execution failure is not a semantic rejection or successful comparison. The next attempt retains the same six questions.


EP-05 left graph use optional after its planners did not use the offered graph commands.
EP-06's authored mechanics pass. Three fresh recovery rounds ran; the final report omitted prior plan revision 1.
D-042 accepts that partial A9 result. OS-16 retains the limitation; no fourth recovery round is authorized.
Do not treat either result as knowledge retrieval benefit.

The second execution completed all commands, but rg preserved explicit file-argument order despite --sort path.
The frozen method requires path order. The final driver sorts the captured identities before applying the unchanged consumer filter.
`retrieval-attempt2` preserves all results and its driver; no result was dropped or graded as a successful path-order comparison.
This is the final execution under the repository's three-round fuse. No corpus or query tuning occurred.

## Decision Log

D-043 admits five cards and six frozen questions using existing graph edges and explicit OKF admission inspection.
D-044 retains plain search and optional graph retrieval; missing Q6 policy retrieval and recorder corrections remain explicit.

D-013 permits QMD only if P7's evaluation demonstrates a need. Start with available file and graph retrieval.
D-042 permits this phase without complete A9 proof. Preserve the partial result in any knowledge claim about recovery.
D-026 queues owner review. It does not turn missing executions into successful observations.
Record implementation choices as assistant decisions; never mark new knowledge accepted or stable without owner authority.

## Outcomes & Retrospective

Five source-backed cards validate. Both methods find all topic cards and reject unpromoted Q6 candidates.
Q4 retains an earlier graph distractor; Q6 policy-source retrieval remains missing. review.md reports every observation.
application.md records builder use in the P8 plan. No independent review, promotion or general retrieval benefit is claimed.
Commit cbb545f passes every implementation job on push 47591479149 and PR 47591483786.
Draft PR #8 delivers the phase. The owner-acceptance job retains D-022, D-024 through D-028 and D-042 failures.
OS-17 retains owner review and promotion. P8 is active for its next bounded run; this run executes no P8 work.
The final checkpoint records delivery and handoff; its own CI remains visible in PR #8.

## Context and Orientation

Read AGENTS.md, SESSION_STATE.md, PLAN sections 5.7, 5.9, 9 and 10, and accepted D-013.
Read D-042, OS-16 and the EP-06 round-3 review before describing continuity guarantees.
Read architecture/09-planning-ideation-knowledge-context.md and the knowledge lifecycle sources it cites.
Use skills/okf-authoring/SKILL.md, skills/knowledge-integration/SKILL.md and skills/retrieval-eval/SKILL.md.
Inspect actual knowledge directories, scripts/validate_okf.py, kernel/graph.py and existing graph vocabulary before implementation.
Do not create a second knowledge authority or a search service without measured need.

## Plan of Work

Create codex/EP-07 from current HEAD after activation. Preserve unrelated changes and run baseline gates.
Map each question to verbatim sources and accepted decisions. Distinguish explicit, inferred and assumed claims.
Freeze at least five questions with a negative or contrast case, as the repository retrieval-eval skill requires.
Keep exact commands, expected source sections, distractors and a reason for each retrieval method.
Use PLAN P7's card range and retrieval-eval's minimum query count; add no arbitrary ranking cutoff or success threshold.
Do not infer universal usefulness from a small authored evaluation.

Author the minimum admitted cards under knowledge/_drafts with sources, footnotes, applicability, limits and maintenance implications.
Preserve the original sources and existing vocabulary. Add an index and log only as the bundle contract requires.
Validate the bundle, then execute plain search and existing graph-aware retrieval against the frozen questions.
Compare ordinary chunked retrieval only if the project actually has it. Record unimplemented methods as unavailable.
Measure returned source identities, gold presence, precision and distractor ordering from actual receipts.
Review semantic usefulness against the source and question; never grade prose by keyword count.

If plain search satisfies the questions, retain that result and stop adding retrieval machinery.
Keep recovery remediation outside this phase. Knowledge retrieval evidence cannot close OS-16 or prove A9 recovery.
If an observed gap requires QMD, document the gap under D-013 before integrating its keyword index.
Keep any index derived and rebuildable. Prove the same frozen query through the public retrieval path.
Do not tune questions, drop failures or promote drafts to improve results.

## Concrete Steps

After activation, from this checkout:

    git status --short --branch
    git switch -c codex/EP-07
    python3 tools/sef_graph.py check

Run every applicable frontmatter gate before changing implementation. The knowledge gate begins when the bundle exists.
Keep scratch data and caches under /tmp/sef-ep07.
Record exact retrieval commands and observed output under development/evidence/ep07.
Use tools/sef_graph.py evidence run for accepted implementation claims and inspect each recorded child exit.
Update Progress and SESSION_STATE at verified boundaries; compile, check and commit each verified slice.
Run gitleaks before pushing only codex/EP-07. Open one PR against main and inspect its implementation CI.

## Validation and Acceptance

The source-backed cards satisfy PLAN P7's count and validate with the existing OKF checker.
Every frozen question has actual retrieval output and explicit gold/distractor review.
Negative cases preserve draft/canon and epistemic boundaries. Report retrieval failures instead of substituting schema validity.
No original test or acceptance criterion changes. Required gates pass or retain D-028 before/after environment evidence.
Owner knowledge promotion and review remain separate from mechanical and builder proof.

## Idempotence and Recovery

Retain frozen questions, source hashes, raw outputs and unsuccessful attempts.
Resume from the last verified slice and first unproven criterion. Never overwrite prior evaluation receipts.
Revert the isolated card or adapter commit to undo; live projects and host configuration remain untouched.

## Artifacts and Notes

Keep the source inventory, intent gap, frozen queries, results and review in development/evidence/ep07.
Record owner review with exact paths and an undo in OWNER_STEPS.md.
After executable acceptance and delivery pass, mark EP-07 done and activate a self-contained P8 audit/upgrade plan.
Leave P8 execution to its next bounded run.

## Interfaces and Dependencies

Knowledge Markdown and its sources own meaning. scripts/validate_okf.py owns structural validation.
The existing graph vocabulary and kernel/graph.py own graph retrieval. No alternative schema or database is admitted by default.
tools/sef_graph.py records evidence; host models perform semantic interpretation without granting authority.
