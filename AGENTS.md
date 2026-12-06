# AGENTS.md — Semantic Engineering Foundation OS

Status: built and merged (2026-12-06). Codex built phases P0–P9 through ExecPlans EP-00…EP-09 under the accepted
build contract (D-015…D-018, D-022); all ten are `done`. On the owner's word, the PR stack is merged to `main` in
order (OS-1). The harness is not linked into the live home folders yet: that is owner step OS-2 in
`development/OWNER_STEPS.md`.

## Read in this order

1. `development/SESSION_STATE.md` — where things stand and the next action.
2. `development/OWNER_STEPS.md` — steps only the owner can do, with commands, checks and undo steps.
3. `PLAN.md` — the plan. Claims cite sources `[S1]`–`[S9]`. §9.2 records the build outcome.
4. `development/IDEAS.md` — every idea and its status.
5. `development/DECISIONS.md` — only `accepted` rows are owner decisions.
6. `sources/INDEX.md` — verbatim inputs.
7. `prompts/index.md` — prompts that steer the work (OKF bundle; validate with `validate_okf.py prompts`).
8. `architecture/index.md` — the S7 architecture package: design, graph, views, open items and the as-built map (OKF bundle).
9. `tools/sef_graph.py` — run `check` before and `compile` after editing anything under `architecture/graph/`, `PLAN.md` tables, `DECISIONS.md` or `IDEAS.md`.
10. `development/CODEX_BUILD.md` — the build contract (accepted). `development/PLANS.md` — ExecPlan rules.
11. `development/execplans/` — EP-00…EP-09, all `done`. In a build run, the active ExecPlan is the work of that run.
12. `kernel/README.md` and `baseline/README.md` — the built `sef` CLI and the project baseline.
13. `development/REPO_AUDIT.md` — the end-to-end audit of the built repo and its open findings.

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
- The harness copies (`skills/`, `agents/`, `global/`, `scripts/`, `kernel/hooks/`) become the owner's live tools
  once linked (OS-2, D-049). Edit them only when the owner asks: an edit reaches every host at once. Commit them
  with `python3 tools/harness_inventory.py save` in the hub checkout `~/.sef-hub` (`README.md`, The harness hub).
- No writes outside this repo and its scratch folders (`~/.claude`, `~/.codex`, other repositories) without the
  owner's word. Steps only the owner can do (P1's link step, P4, P8, reviews) go into
  `development/OWNER_STEPS.md` with exact commands and the undo. They never stop the build (D-026): finish the plan,
  mark it `done`, and start the next one.
- Never weaken, skip, xfail, hardcode or mock away a test, threshold or check to make it pass. A test written in
  the current ExecPlan may be corrected when its assertion stays at least as strict; record the before, after and
  reason under Surprises & Discoveries. This includes a fixture or expected value that does not match the
  documented behavior. Such a correction needs no new approval: record it and continue. A test or check from an
  earlier ExecPlan or from `main` changes only as D-028 allows.
- **Judgment (D-028).** Act like a professional engineer: understand the intent, decide, execute. In this repo the
  owner has explicitly instructed the following; it replaces the stop-and-ask reply in `~/.codex/AGENTS.md` for these
  four cases only. Record each call as an `assistant` row in `development/DECISIONS.md` and in the Decision Log,
  then continue:
  1. A test from an earlier plan or `main` may get setup, fixture, path or environment-handling changes when every
     assertion stays unchanged. Record before, after and reason.
  2. A failure that exists before your change, or comes from this machine (installed tools, missing local data,
     sandbox limits), is judged by a before-and-after gate on the unchanged suite: same passes, same failures, same
     reasons. Put its cause into `development/OWNER_STEPS.md`.
  3. An unclear spec gets the reading that best serves `PLAN.md` and the phase's acceptance. Write the reason down.
  4. A step that fails twice gets another approach. If that fails too, mark the step blocked, finish the rest, and
     stop the plan only when its acceptance cannot be met.
  5. An assertion from an earlier plan or `main` that contradicts accepted `PLAN.md` text or an accepted decision
     is replaced by a check that is at least as strict and matches that text (D-045). Quote the accepted text and
     record before, after and reason. If the accepted text does not settle it, the assertion stays.
  6. When a plan's acceptance still fails after the allowed attempts, record the result honestly as partial or
     failed with its evidence, add an owner review row to `development/OWNER_STEPS.md`, mark the plan `done` with
     the gap stated in Outcomes & Retrospective and the PR, and start the next plan (D-045). Never call it a pass.
  Hard stops stay: changing, deleting or weakening an assertion or expected value to pass; skipping, xfailing or
  mocking away a failing test; hiding or faking a tool or environment; hardcoding for test inputs; writing an
  `accepted` row; writing outside this repo and its scratch folders; pushing to `main`, force-pushing or making
  anything public; leaking secrets.
- Use the `gh` CLI for GitHub. Do not use a GitHub connector tool: it needs approval, and build runs answer "never".
- Write every report, PR description and ExecPlan narrative in the owner's format (D-025): bottom line first;
  ASD-STE100 (sentences of 20 words or fewer, one idea each, active voice); one purpose (to understand or to act);
  complex ideas split into atomic parts, built layer by layer; cause and effect told like a story; honest and concise.
