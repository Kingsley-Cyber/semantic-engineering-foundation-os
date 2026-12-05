# AGENTS.md — Semantic Engineering Foundation OS

Status: the plan is complete enough to build. Codex builds it through ExecPlans under the accepted build contract
(D-015…D-018). The architecture package and a graph prototype exist; nothing is installed or enforced yet.

## Read in this order

1. `development/SESSION_STATE.md` — where things stand and the next action.
2. `PLAN.md` — the plan. Claims cite sources `[S1]`–`[S9]`.
3. `development/IDEAS.md` — every idea and its status.
4. `development/DECISIONS.md` — only `accepted` rows are owner decisions.
5. `sources/INDEX.md` — verbatim inputs.
6. `prompts/index.md` — prompts that steer the work (OKF bundle; validate with `validate_okf.py prompts`).
7. `architecture/index.md` — the S7 architecture package: design, graph, views, open items (OKF bundle).
8. `tools/sef_graph.py` — run `check` before and `compile` after editing anything under `architecture/graph/`, `PLAN.md` tables, `DECISIONS.md` or `IDEAS.md`.
9. `development/CODEX_BUILD.md` — the build contract (accepted). `development/PLANS.md` — ExecPlan rules.
10. `development/execplans/` — the active ExecPlan is the work of the current run.

## Rules

- A new idea goes into `development/IDEAS.md` first (`I-###`, date, source, owner's words, class), then
  into `PLAN.md` with its ID, a `plan_version` bump and a change-log line (`PLAN.md` §12). Long inputs become a new `sources/S#` file.
- Never edit a file in `sources/`. Add a new source to correct one.
- Mark claims `explicit`, `inferred` or `assumed`, and designs `proposed` until the owner accepts them.
- Update `development/SESSION_STATE.md` at each material boundary and before ending a session.
- Never edit `architecture/graph/graph.json`, `architecture/views/` or `architecture/registries/`: they are generated.
  Evidence enters only through `python3 tools/sef_graph.py evidence run`; never edit `evidence.yaml` by hand.
- A document that explains graph nodes lists them in `x-documents` frontmatter.
- **In a Codex build run** (`development/CODEX_BUILD.md`, D-015…D-018): commit each verified step on a
  `codex/<EP-id>` branch, run `gitleaks git` before pushing, push only that branch, and open one PR per
  ExecPlan. Never push to `main`, force-push, delete branches, change repo visibility, or write an
  `accepted` row: only the owner accepts. Create each branch from the current `HEAD` (the previous ExecPlan's
  branch). Never change `.git/hooks`, git config (remotes, hooks, credentials, aliases, filters) or
  `development/codex_build.py`: the launcher stops the build if any of them changes (D-022).
- Outside a build run: no commits or pushes without the owner's word.
- No writes outside this repo and its scratch folders (`~/.claude`, `~/.codex`, other repositories) without the
  owner's word. P1's link step, P4 and P8 stop for the owner.
- Never weaken, skip or rewrite a test, threshold or check to pass. Stop after two failed attempts at a step.
