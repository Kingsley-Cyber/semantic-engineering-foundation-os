# Codex build contract

**Status: accepted** (owner, 2026-12-04): D-015 (scope), D-016 (GitHub delivery), D-017 (open decisions during
runs), D-018 (sandbox) in [DECISIONS.md](DECISIONS.md). Phase-blocking decisions are settled (D-019, D-020), and
the private repo and first push are authorized (D-021). Codex commits through a writable `.git`, and a launcher starts
the runs with no one driving (D-022). [AGENTS.md](../AGENTS.md) states the rules every run follows.

Owner's words (I-073): "hey we are building the plan locally so codex can build it e2e autonomous and
commit on github for me"

The plan is the spec. Codex is the builder. Codex works through ExecPlans ([PLANS.md](PLANS.md)), one per
run, commits each verified step and pushes to a private GitHub repo. The owner decides; Codex never
accepts a decision.

## What blocked an unattended run (history, 2026-12-04)

Checked 2026-12-04 on this Mac. This table records the state before the build; the outcome is in
[Build outcome](#build-outcome-2026-12-06) below.

| # | Blocker | Evidence | Fix | Who |
|---|---|---|---|---|
| 1 | Every phase ends at an owner gate: the repo rules forbid commits, pushes and a GitHub repo without the owner's word. | `AGENTS.md`, `SESSION_STATE.md` stop conditions | `OD-31`, `OD-32` accepted, then `AGENTS.md` rewritten to match | owner |
| 2 | 25 open decisions; 9 block phases: P2 `OD-7`, `OD-8`; P3 `OD-3`, `OD-4`, `OD-18`; P5 `OD-17`; intake `OD-16`; everywhere `OD-1` (CLI name); GitHub `OD-2`. | `python3 tools/sef_graph.py gaps` | owner decides those in one batch; the rest follow `OD-33` | owner |
| 3 | No ExecPlans. Phases have a one-line "work" and "done when", not steps a fresh agent can follow. | `PLAN.md` §9 | [PLANS.md](PLANS.md) gives the rules; each run writes its phase's ExecPlan first, reviewed in the PR | Codex |
| 4 | Three phases write outside this repo: P1 links `~/.claude` and `~/.codex` (the config Codex itself runs on); P4 adopts the `language` repo; P8 upgrades adopted repos. | `PLAN.md` §9 | those steps stop for the owner (`OD-31`) | owner |
| 5 | The global Codex config is `approval_policy = "never"` with `sandbox_mode = "danger-full-access"`. An unattended run could write anywhere, so the limits in rows 1 and 4 would be written rules only. | `~/.codex/config.toml` | per-run `-s workspace-write` (`OD-34`); the global config is not changed | owner |
| 6 | No GitHub remote and no CI. | `git remote -v` is empty; no `.github/` | `OD-32`; the first ExecPlan adds CI | owner creates or authorizes the repo; Codex writes CI |
| 7 | CI cannot run the OKF check: `validate_okf.py` lives in `~/.claude/scripts` and moves under git only in P1. | file location | CI runs `check` and the tests until P1 | Codex |
| 8 | Some proofs need the owner or real time: "owner has reviewed" (P0, P0b); P4 "another LLM resumes work in `language`"; P9 "a real recurring failure is later caught". | `PLAN.md` §9, §10 | runs end those phases at "ready for owner" | owner |
| 9 | D-012 and NG-3: no agent runner inside SEF, no unbounded continuation loop. An end-to-end run must not become one. | `DECISIONS.md`, `PLAN.md` §2 | bounded runs: one ExecPlan per `codex exec`, stop on any failed gate; nothing of this ships in SEF (`OD-31`) | owner confirms |

State after the owner's decisions: rows 1, 2 and 9 are settled (D-015…D-020); row 5 is handled per run (D-018);
row 6 is settled by D-021 plus EP-00 (CI); row 3 is the work of each run; rows 4, 7 and 8 remain by design.

Checked and not blocking:
- `gitleaks` 8.30.1 found no secrets in the 4 commits or in the working tree.
- `gh` is logged in with the `repo` and `workflow` scopes.
- Codex CLI 0.157.1 has `exec`, `--worktree`, `-o`, `--output-schema` and `--json`. Its `goals`, `hooks` and `worktrees` features are enabled.

To know before a push: tracked evidence files contain `/Users/king` paths, which anyone with repo access will see.

## Run contract

### Starting the build (D-022)

```bash
python3 development/codex_build.py
```

The launcher runs one `codex exec` per ExecPlan, one after another. After each run it does four things:
1. It stops if `.git/hooks`, security-relevant git config or the launcher itself changed.
2. It runs `check`, and stops if that fails.
3. It pushes the `codex/` branch and opens its PR if the run could not.
4. It stops when no ExecPlan is active, a plan is blocked, a run made no progress, or a plan timed out twice.

Its record is `/tmp/codex-build/runs.jsonl`, and it is tested in `development/test_codex_build.py`.

### One run

```bash
codex exec -C <repo> -s workspace-write -c sandbox_workspace_write.network_access=true --add-dir <repo>/.git "Read AGENTS.md, then execute the active ExecPlan in development/execplans/."
```

`workspace-write` lets Codex edit only files under `-C` and any extra roots it is given. With the global
`approval_policy = "never"`, a write elsewhere fails instead of asking. Network stays on for `gh api`,
package installs and the push. Both behaviours are confirmed in Codex's source
(`codex-rs/prompts/templates/permissions/sandbox_mode/workspace_write.md`).

Verified on 2026-12-05:
- The `-c` override takes effect: the run header shows "network access enabled".
- `workspace-write` keeps `.git` read-only: EP-00's first run could not create `.git/index.lock`. Codex's source does
  this on purpose, because writable hooks would run outside the sandbox.
- `--add-dir <repo>/.git` makes it writable: a one-command run wrote `.git/sef_probe`. D-022 accepts that exposure,
  and the launcher's integrity check watches for it.

### Inside a run

1. Bootstrap from disk: `AGENTS.md` → `SESSION_STATE.md` → the active ExecPlan → `python3 tools/sef_graph.py check`.
2. If the phase has no ExecPlan yet, write one from [PLANS.md](PLANS.md) and `PLAN.md` §9, commit it, and go on.
3. Do the next unchecked Progress item. Run its verification. Record proof with `python3 tools/sef_graph.py evidence run`.
4. Update the ExecPlan (Progress with UTC time, Surprises & Discoveries, Decision Log) and `SESSION_STATE.md`,
   then run `compile` and `check`.
5. Commit on branch `codex/<EP-id>`, created from the current `HEAD` (the previous ExecPlan's branch; `main`
   for EP-00): one commit per verified step, with its Progress line in the same commit. PRs target `main`, and
   merging the last one merges the whole stack.
6. Repeat until the ExecPlan's acceptance passes or a stop condition fires.
7. At the end: run `gitleaks git`, push the branch, open or update the PR with `gh pr create` (if that fails, go on:
   the launcher opens the PR after the run), write Outcomes & Retrospective, and mark the next ExecPlan `active`.

### Owner steps never stop the build (D-026)

A step that only the owner can do does not stop the build:
1. Write it into `development/OWNER_STEPS.md`: phase, step, exact commands, how to verify, how to undo.
2. Finish and verify everything else the ExecPlan can do alone.
3. Mark the ExecPlan `done`, write the next ExecPlan and mark it `active`.

A phase needs the previous phase's in-repo deliverables, not its owner steps. Writes outside this repo and its
scratch folders are still never made by Codex: they become owner steps.

### Judgment, not stop-and-ask (D-028)

Runs have no human to answer. So Codex decides the four cases in `AGENTS.md` ("Judgment") itself, records each
call as an `assistant` row and in the Decision Log, and continues. Only the hard stops below end a run.

### Stop conditions

The run stops and reports in the PR and in `SESSION_STATE.md` when:
- a plan's acceptance cannot be met after the D-028 steps (another approach; blocked step; the rest finished);
- an open decision blocks the step and `OD-33` gives it to the owner;
- passing would mean weakening, skipping or mocking away a test, threshold or check, or changing one from an earlier
  plan (a test written in the same plan may be corrected: `PLANS.md` rule 5, D-024);
- `gitleaks` reports anything;
- anything would become public.

### Restart safety (`CQ-runner-restart-safe`)

Every step is committed together with its Progress line. A killed run restarts from the last commit and the
first unchecked item. The launcher proves it once, on the first run of the second ExecPlan: it kills that run
after its first new commit, runs it again, and checks that no step commit is duplicated.

### What Codex never does

- Mark a decision, requirement or idea `accepted`: only the owner does, through `D-###` rows
  (`RK-agent-self-acceptance`).
- Edit `sources/`, edit generated files by hand, or write `evidence.yaml` by hand.
- Push to `main`, force-push, delete branches or change repo visibility (if `OD-32`'s pick is accepted).
- Change `~/.codex`, `~/.claude` or any other repository.

## Phase autonomy

Owner steps go into `development/OWNER_STEPS.md` and never block the next phase (D-026).

| Phase | Codex alone | Owner step (queued) |
|---|---|---|
| P1 Harness under git | copy files in, write `install.py`, test it against a scratch home folder | run the real link step (it rewires the config Codex runs on) |
| P2 Kernel v0 | build and prove (a)–(d) on scratch repos | none: `OD-7`, `OD-8` decided (D-019) |
| P3 Baseline v1.0.0 | build the template; initialize scratch repos from it | none: `OD-3`, `OD-4`, `OD-18` decided (D-019) |
| P4 Adopt continuity | prepare the change for `language` as a patch | apply it; judge the resume test |
| P5 Graph v0 | run the bake-off on a clone; write the report | confirm the bake-off winner; Codex uses the report's pick as an `assistant` row meanwhile (D-017, D-020) |
| P6 Complete cycle | the full cycle on a scratch project | review A9, A10 |
| P7 Knowledge seed | cards, `validate_okf.py`, retrieval evaluation | review |
| P8 Audit + upgrade | build the tools; prepare the upgrade | apply it to adopted repos |
| P9 Observed view | build the tooling | real use over time |

## First run: EP-00 smoke test

EP-00 proved the loop before any phase started (PR #1):
1. Add CI: `check` and the tests, on Python 3.9 and 3.11.
2. Add `.gitignore` for run output.
3. Commit, push a branch, open a PR, and see CI pass.
4. Kill a run mid-step and restart it: no duplicate commit, no lost step.

The owner authorized the private GitHub repo and the first push before EP-00 (D-021).

## Build outcome (2026-12-06)

The build is complete. The launcher record is `/tmp/codex-build/runs.jsonl` on the build machine.

| Measure | Result |
|---|---|
| ExecPlans | EP-00…EP-09, all `done`; one PR each, #1–#10 |
| Launcher runs | 23 bounded `codex exec` runs |
| Security stops | 0: `.git/hooks`, security git config and the launcher never changed during a run |
| Restart test | passed in all 7 launcher starts (no duplicate step commits) |
| Changes to an existing test | 2, each approved by the owner: `d689add` (D-027) and `f933bf8` (D-045) |
| Owner steps queued | OS-1…OS-20 in [OWNER_STEPS.md](OWNER_STEPS.md); none stopped the build (D-026) |

Per-phase results are in `PLAN.md` §9.2 and [README.md](../README.md#what-each-phase-delivered).
The end-to-end audit after the build is [REPO_AUDIT.md](REPO_AUDIT.md).
