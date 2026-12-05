# AGENTS.md — Semantic Engineering Foundation OS

Status: planning repo (phases P0 and P0b). The architecture package and a graph prototype exist; nothing is installed or enforced.

## Read in this order

1. `development/SESSION_STATE.md` — where things stand and the next action.
2. `PLAN.md` — the plan. Claims cite sources `[S1]`–`[S9]`.
3. `development/IDEAS.md` — every idea and its status.
4. `development/DECISIONS.md` — only `accepted` rows are owner decisions.
5. `sources/INDEX.md` — verbatim inputs.
6. `prompts/index.md` — prompts that steer the work (OKF bundle; validate with `validate_okf.py prompts`).
7. `architecture/index.md` — the S7 architecture package: design, graph, views, open items (OKF bundle).
8. `tools/sef_graph.py` — run `check` before and `compile` after editing anything under `architecture/graph/`, `PLAN.md` tables, `DECISIONS.md` or `IDEAS.md`.

## Rules

- A new idea goes into `development/IDEAS.md` first (`I-###`, date, source, owner's words, class), then
  into `PLAN.md` with its ID, a `plan_version` bump and a change-log line (`PLAN.md` §12). Long inputs become a new `sources/S#` file.
- Never edit a file in `sources/`. Add a new source to correct one.
- Mark claims `explicit`, `inferred` or `assumed`, and designs `proposed` until the owner accepts them.
- Update `development/SESSION_STATE.md` at each material boundary and before ending a session.
- Never edit `architecture/graph/graph.json`, `architecture/views/` or `architecture/registries/`: they are generated.
  Evidence enters only through `python3 tools/sef_graph.py evidence run`; never edit `evidence.yaml` by hand.
- A document that explains graph nodes lists them in `x-documents` frontmatter.
- No commits, GitHub repo creation, pushes, or changes outside this repo without the owner's word.
