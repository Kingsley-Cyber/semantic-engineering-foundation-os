# Session state

EP-01 local integration verified, 2026-12-05 06:46 UTC, branch `codex/EP-01`; committed base `cd9e804`.
Active scope: `development/execplans/EP-01-harness-under-git.md`. Delivery and CI remain open.

## Current result

All 47 tests passed on macOS with Python 3.9.6.
This includes installed hooks, both relocated bundles, invalid-status rejection and final uninstall restoration.
Both source and copy verifiers passed for 265 records and 245 unique destinations.
The source set remains complete; external dependencies and exclusions remain in the inventory.

The supplied AGENTS.md explicitly permits same-plan fixture corrections under D-024 without new approval.
Applied the active plan's exact correction: plain Markdown became a document with `status: invalid`.
Every assertion remains unchanged. This supersedes the earlier fixture-approval blocker.
No earlier test, validator, launcher, live home, Git configuration or `.git/hooks` file changed in this run.

## Delivery in progress

Current local evidence is fresh; `EV-harness-integration` records exit 0 against 287 hashed subjects.
Graph check: zero errors, warnings and stale generated files; one historical stale CI record.
Historical `EV-ep00-ci` remains stale because its old run cannot prove the expanded workflow.
The integration will be committed and pushed only on `codex/EP-01` after the required secret scan.
PR #2 already exists: https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/pull/2 .
Use `gh`, as AGENTS.md requires. No connector approval is needed for that authorized route.
The owner-acceptance job flags inherited accepted rows; do not weaken or bypass that guard.
D-024 and D-025 were inherited owner-authored rows, not decisions made by this run.

The actual launcher log records `restart_test: pass` with no duplicate commits at `2026-12-05T05:52:59Z`.
That observation is separate from the launcher's unit tests.

Next: finish evidence, commit the verified integration, push, observe CI, and deliver the owner handoff.
D-015 reserves live installation and fresh Claude Code/Codex sessions for the owner. Do not activate another plan.

## Historical planning context

Updated 2026-12-04 (plan v0.9.0; v0.7.0–v0.9.0 committed and pushed to the private GitHub repo per D-021). Phases **P0 — Plan** and
**P0b — Architecture package** (written, awaiting owner review). A graph prototype exists; nothing is installed or enforced. `PLAN.md` is the plan; this file is the
checkpoint a fresh session reads first after `AGENTS.md`.

## Owner contract

- Project name accepted: Semantic Engineering Foundation OS (D-001).
- Document every idea in this repo's plan; more ideas are coming (D-002).
- Decided after the S9 report (owner: "I APPRVOE your recommnedations"): OD-19 (D-009), OD-27 (D-010),
  OD-28 (D-011), OD-29 (D-012), OD-30 (D-013), S9 tool verdicts (D-014). OD-26 held back (see Open decisions).
- Authorized: writing planning files in this repo.
- Authorized: local commits of plan v0.1.0 (D-005), v0.2.0 (D-006), v0.3.0 + v0.4.0 together (D-007), and v0.5.0 + v0.6.0 together (D-008).
- Authorized: the Codex build contract (D-015…D-018). Codex commits on `codex/` branches, pushes them and opens
  PRs; the owner merges. Decided picks for every phase-blocking decision (D-019, D-020). Commit v0.7.0–v0.9.0,
  private GitHub repo, push `main` (D-021).
- Authorized: `.git` writable in build runs, and the launcher `development/codex_build.py` runs the build with no
  one driving (D-022).
- Not authorized: pushing to `main` after D-021, writing `accepted` rows, or changing anything in `~/.claude`,
  `~/.codex` or other repos (P1's link step, P4 and P8 stop for the owner).

## Done (with evidence)

- Repo created at `~/Documents/semantic-engineering-foundation-os`. First local commit `8a350bc` (plan v0.1.0, D-005). No remote.
- Four sources copied byte-exact from the Claude Code transcript by script; hashes in
  `sources/MANIFEST.json` (S1 `e4d4b369e8e2…`, S2 `23051e3535b7…`, S3 `090dda8b7bc1…`, S4 `5a944c4dee08…`).
- `PLAN.md` v0.1.0, `development/IDEAS.md` (I-001…I-019), `development/DECISIONS.md` (D-001…D-005).
- S5 (Architecture Intelligence Graph proposal) copied byte-exact, hash `ff28dae64b1f…`; folded into
  `PLAN.md` v0.2.0 (§5.5 graph, §5.6 change management, G8–G10, A9–A12, OD-12…OD-15, roadmap P4–P9);
  ideas I-020…I-031 with the new Class column. Committed locally (D-006, `79bb1d2`).
- S6 (upstream reuse proposal) copied byte-exact, hash `4592c079f741…`; folded into `PLAN.md` v0.3.0
  (§5.7, OD-16…OD-21, A13); ideas I-032…I-042. Every named repo checked with `gh api`; corrections
  recorded in §5.7 (GitNexus link, moved repos, Aider inactive). Nothing installed.
- S7 (MASTER MISSION) and S8 (owner's words: prompt index, OKF, contexts, consequences, dates)
  copied byte-exact (S8 has one bracket marker for the paste position). `PLAN.md` v0.4.0 adds
  §5.8–§5.12, §13 work program, phase P0b, A14, OD-22…OD-25; ideas I-043…I-062.
- `prompts/` OKF bundle with PROMPT-001…004; `validate_okf.py` PASS (6 files, 0 errors); a
  broken copy FAILs with both planted errors.
- v0.3.0 and v0.4.0 committed together (D-007).
- Coverage pass: local model (qwen4-35b-a3b, 14.3 s) compared S1 and S4 with `PLAN.md` and returned
  2 gaps; both confirmed by grep and fixed (rationale + assumptions in session state; acceptance A8).
  S2 was mapped by hand into I-002…I-006. The pass is a lead list, not proof of full coverage.
- Repo check passed: relative links resolve, all 4 source hashes match `MANIFEST.json`.
- **P0b (v0.5.0, committed with v0.6.0, D-008):** `architecture/` OKF bundle with all 24 S7 deliverables (documents 01–13,
  `index.md` maps each deliverable to its file). Register: 304 claims from S1–S8, extracted on the local GPU,
  every quote located in its source by code (4 dropped, 2 rejected, owner items curated). Vocabulary 0.1.0
  (26 kinds, 22 relations). `tools/sef_graph.py` compiles about 1,000 nodes / 1,800 edges in under 1 s and
  answers why / impact / context / gaps / ladder; `architecture/views/queries.md` shows S7 §24's eleven
  questions answered by real output. Inventories for 8 installed tools (174 commands).
- Evidence recorded with `evidence run` (2026-12-05 UTC, macOS, Python 3.9.6), all exit 0 and fresh:
  `EV-unit-tests` (23 tests OK), `EV-okf-architecture` (PASS), `EV-okf-prompts` (PASS),
  `EV-graph-check` (0 errors, 0 stale). Ladder: C-compiler, C-query, C-evidence = verified;
  C-adapters, C-docs, C-opreg = implemented; the other seven = authored.
- **S9 (v0.6.0, committed with v0.5.0, D-008):** the owner pasted an external proposal to compose an agent control plane from
  existing repos. Captured byte-exact (`a6e6aaa8910d…`); 42 register claims (all quotes found; 1 malformed item
  dropped, 1 rejected, 2 relabelled); 8 repos checked with `gh api`, READMEs, Symphony's SPEC.md and `bd` 1.3.0
  help. Corrections to S9: Tusk has no license and 1 star; `gh aw init` is not in gh-aw's README; CarryCtx's
  README has no MCP; gh-aw has 21 security advisories; Beads has a Dolt auto-push. OD-19 refined; OD-29
  (unattended execution, tension with NG-3) and OD-30 (Markdown search) added; ideas I-065…I-072.
- **v0.7.0 (uncommitted):** decisions D-009…D-014 recorded; PLAN §11 rows marked **Decided**; Tool nodes
  `accepted_by`; tensions point at D-010 / D-012. Compiler: an accepted row that says "Settles OD-n" marks
  OD-n `superseded` and inherits its `affects`/`implies` edges (`test_accepted_decision_settles_open_decision`);
  `clean()` keeps citations like [S9] as text (it deleted them and broke sentences). 24 tests.
  `gaps`: 25 open decisions (was 30), 1 contradiction awaiting the owner (was 4, now only OD-16).
- **v0.8.0 (uncommitted):** owner input I-073, "codex can build it e2e autonomous and commit on github for me".
  `development/CODEX_BUILD.md` (9 blockers, proposed run contract, phase autonomy, EP-00 smoke test) and
  `development/PLANS.md` (ExecPlan rules in the openai-cookbook format) written; PLAN §9.1; OD-31…OD-34.
  Checked: Codex CLI 0.157.1 (`exec`, `-s workspace-write`, goals/hooks/worktrees enabled); `workspace-write`
  limits edits to the working folder and network is a separate switch (Codex source); `gh` has repo and workflow
  scopes; `gitleaks` found no leaks in history or the working tree; the global Codex config is
  `approval_policy = "never"` + `danger-full-access`. No remote, no CI yet.
- **v0.9.0:** owner accepted the Codex build contract (D-015…D-018), the phase-blocking picks and OD-26 (D-019, D-020),
  and the private repo with first push (D-021). All four source tensions settled; 15 decisions open, none blocking.
  AGENTS.md rewritten to the contract. EP-00 (prove the loop) written and active. I-074: finish the build today.
- Local-model coverage check of S7 against the package: 80 leads; confirmed ones fixed; false ones
  (files not in its input) dropped. Adversarial pass (S7 §25) in `architecture/13-open-items-and-adversarial.md`.

## Not done / unverified

- Every design in `PLAN.md` §5 and `architecture/` is a proposal. Only the graph prototype is built and tested,
  on macOS only. Hooks, intake, baseline and CLI are not built.
- One test expectation was changed during P0b (`test_context_respects_budget_and_priority`; reason in
  `architecture/13-open-items-and-adversarial.md`).
- `evidence.yaml` can be hand-edited (`OD-26`); evidence covers only listed subjects (`CQ-evidence-subjects`).
- Codex hook parity is inferred from binary strings only.
- The research claims in S5 (RepoGraph, Aider repo map, SCIP, Talk Like a Graph) are not checked here.
- S6's feature claims for each tool (e.g. Code Review Graph edge confidence, OpenSpec change revision) come from S6, not from running the tools.
- The OKF v0.3 vs public OKF spec difference is not checked (OD-9).

## Open decisions

`PLAN.md` §11, OD-1 to OD-34: 19 decided (D-009…D-020), 15 open, none blocking a phase. Codex handles the open ones
with their recommended picks as `assistant` rows (D-017). Evidence gap E-1 (§13): the conversation behind S7 is not
in `sources/`.

## Next action

Deliver the verified integration, observe expanded CI, and write the exact owner installation/reversal handoff.
The fixture conflict is resolved under the supplied D-024 exception. Do not activate another plan.
After delivery, stop at the owner-only live link boundary under D-015.

Before editing anything under `architecture/graph/`, the plan's tables, `DECISIONS.md` or `IDEAS.md`:
run `python3 tools/sef_graph.py check`; after: `compile`, then re-run any evidence `gaps` lists as stale.

## Stop conditions

Codex build runs stop as listed in `development/CODEX_BUILD.md`. Any session stops and asks before: pushing to
`main`, writing an `accepted` row, changing `~/.claude` or `~/.codex`, writing into another repository, or making
anything public.
