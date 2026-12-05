# Session state

Updated 2026-12-04 (plan v0.6.0, committed locally together with v0.5.0, D-008). Phases **P0 — Plan** and
**P0b — Architecture package** (written, awaiting owner review). A graph prototype exists; nothing is installed or enforced. `PLAN.md` is the plan; this file is the
checkpoint a fresh session reads first after `AGENTS.md`.

## Owner contract

- Project name accepted: Semantic Engineering Foundation OS (D-001).
- Document every idea in this repo's plan; more ideas are coming (D-002).
- Authorized: writing planning files in this repo.
- Authorized: local commits of plan v0.1.0 (D-005), v0.2.0 (D-006), v0.3.0 + v0.4.0 together (D-007), and v0.5.0 + v0.6.0 together (D-008).
- Not authorized yet: further commits, creating the GitHub repo, pushing, moving or changing anything in
  `~/.claude`, `~/.codex` or other repos (P1 and later need the owner's go).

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

`PLAN.md` §11, OD-1 to OD-30, each with a recommended pick. P0b changed the picks of OD-12, OD-14, OD-20,
OD-22, OD-23 to match what was built. Most urgent: OD-16, OD-17, OD-7, OD-8, OD-26, OD-27, OD-28, OD-29. Evidence gap E-1 (§13): the conversation
behind S7 is not in `sources/`.

## Next action

1. Owner reviews `architecture/` (start at `architecture/index.md`) and the open decisions above.
2. When the owner says go for building, start **P1**: move skills, agents, hooks, scripts and global
   instructions under git here, with `install.py` linking them back.

Before editing anything under `architecture/graph/`, the plan's tables, `DECISIONS.md` or `IDEAS.md`:
run `python3 tools/sef_graph.py check`; after: `compile`, then re-run any evidence `gaps` lists as stale.

## Stop conditions

Stop and ask before: creating or pushing to a GitHub repo, committing, changing `~/.claude` or
`~/.codex`, or writing into any other repository.
