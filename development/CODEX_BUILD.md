# Codex build contract

**Status: accepted** (owner, 2026-12-04): D-015 (scope), D-016 (GitHub delivery), D-017 (open decisions during
runs), D-018 (sandbox) in [DECISIONS.md](DECISIONS.md). Phase-blocking decisions are settled (D-019, D-020), and
the private repo and first push are authorized (D-021). [AGENTS.md](../AGENTS.md) states the rules every run follows.

Owner's words (I-073): "hey we are building the plan locally so codex can build it e2e autonomous and
commit on github for me"

The plan is the spec. Codex is the builder. Codex works through ExecPlans ([PLANS.md](PLANS.md)), one per
run, commits each verified step and pushes to a private GitHub repo. The owner decides; Codex never
accepts a decision.

## What blocks an unattended run today

Checked 2026-12-04 on this Mac.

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

### One run

```bash
codex exec -C ~/Documents/semantic-engineering-foundation-os -s workspace-write -c sandbox_workspace_write.network_access=true "Read AGENTS.md, then execute the active ExecPlan in development/execplans/."
```

`workspace-write` lets Codex edit only files under `-C` and any extra roots it is given. With the global
`approval_policy = "never"`, a write elsewhere fails instead of asking. Network stays on for `gh api`,
package installs and the push. Both behaviours are confirmed in Codex's source
(`codex-rs/prompts/templates/permissions/sandbox_mode/workspace_write.md`). Two things are still unverified
until the first run: whether `.git` is writable under `workspace-write`, and that the `-c` override takes effect.

### Inside a run

1. Bootstrap from disk: `AGENTS.md` → `SESSION_STATE.md` → the active ExecPlan → `python3 tools/sef_graph.py check`.
2. If the phase has no ExecPlan yet, write one from [PLANS.md](PLANS.md) and `PLAN.md` §9, commit it, and go on.
3. Do the next unchecked Progress item. Run its verification. Record proof with `python3 tools/sef_graph.py evidence run`.
4. Update the ExecPlan (Progress with UTC time, Surprises & Discoveries, Decision Log) and `SESSION_STATE.md`,
   then run `compile` and `check`.
5. Commit on branch `codex/<EP-id>`: one commit per verified step, with its Progress line in the same commit.
6. Repeat until the ExecPlan's acceptance passes or a stop condition fires.
7. At the end: run `gitleaks git`, push the branch, open or update the PR, write Outcomes & Retrospective,
   and mark the next ExecPlan `active`.

### Stop conditions

The run stops and reports in the PR and in `SESSION_STATE.md` when:
- a gate fails twice on the same step;
- a step needs a write outside this repo or its scratch folders;
- an open decision blocks the step and `OD-33` gives it to the owner;
- passing would mean weakening, skipping or rewriting a test, threshold or check;
- `gitleaks` reports anything;
- anything would become public.

### Restart safety (`CQ-runner-restart-safe`)

Every step is committed together with its Progress line. A killed run restarts from the last commit and the
first unchecked item. The smoke run proves this: kill a run mid-step, rerun it, and find no duplicate commit
and no lost step.

### What Codex never does

- Mark a decision, requirement or idea `accepted`: only the owner does, through `D-###` rows
  (`RK-agent-self-acceptance`).
- Edit `sources/`, edit generated files by hand, or write `evidence.yaml` by hand.
- Push to `main`, force-push, delete branches or change repo visibility (if `OD-32`'s pick is accepted).
- Change `~/.codex`, `~/.claude` or any other repository.

## Phase autonomy

| Phase | Codex alone | Owner step |
|---|---|---|
| P1 Harness under git | copy files in, write `install.py`, test it against a scratch home folder | run the real link step (it rewires the config Codex runs on) |
| P2 Kernel v0 | build and prove (a)–(d) on scratch repos | decide `OD-7`, `OD-8` before the run |
| P3 Baseline v1.0.0 | build the template; initialize scratch repos from it | decide `OD-3`, `OD-4`, `OD-18` before the run |
| P4 Adopt continuity | prepare the change for `language` as a patch | apply it; judge the resume test |
| P5 Graph v0 | run the bake-off on a clone; write the report | decide `OD-17` from the report |
| P6 Complete cycle | the full cycle on a scratch project | review A9, A10 |
| P7 Knowledge seed | cards, `validate_okf.py`, retrieval evaluation | review |
| P8 Audit + upgrade | build the tools; prepare the upgrade | apply it to adopted repos |
| P9 Observed view | build the tooling | real use over time |

## First run: EP-00 smoke test

EP-00 proves the loop before any phase starts:
1. Add CI: `check` and the tests, on Python 3.9 and 3.11.
2. Add `.gitignore` for run output.
3. Commit, push a branch, open a PR, and see CI pass.
4. Kill a run mid-step and restart it: no duplicate commit, no lost step.

EP-00 needs the GitHub repo first, created by the owner or by Codex if `OD-32` allows it.
