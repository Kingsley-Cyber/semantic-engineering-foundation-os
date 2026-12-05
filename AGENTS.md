# AGENTS.md — Semantic Engineering Foundation OS

Status: planning repo (phase P0). Nothing is built yet.

## Read in this order

1. `development/SESSION_STATE.md` — where things stand and the next action.
2. `PLAN.md` — the plan. Claims cite sources `[S1]`–`[S8]`.
3. `development/IDEAS.md` — every idea and its status.
4. `development/DECISIONS.md` — only `accepted` rows are owner decisions.
5. `sources/INDEX.md` — verbatim inputs.
6. `prompts/index.md` — prompts that steer the work (OKF bundle; validate with `validate_okf.py prompts`).

## Rules

- A new idea goes into `development/IDEAS.md` first (`I-###`, date, source, owner's words, class), then
  into `PLAN.md` with its ID, a `plan_version` bump and a change-log line (`PLAN.md` §12). Long inputs become a new `sources/S#` file.
- Never edit a file in `sources/`. Add a new source to correct one.
- Mark claims `explicit`, `inferred` or `assumed`, and designs `proposed` until the owner accepts them.
- Update `development/SESSION_STATE.md` at each material boundary and before ending a session.
- No commits, GitHub repo creation, pushes, or changes outside this repo without the owner's word.
