# Session state

Updated 2026-12-04 (plan v0.2.0). Phase **P0 — Plan**. Nothing is built. `PLAN.md` is the plan; this file is the
checkpoint a fresh session reads first after `AGENTS.md`.

## Owner contract

- Project name accepted: Semantic Engineering Foundation OS (D-001).
- Document every idea in this repo's plan; more ideas are coming (D-002).
- Authorized: writing planning files in this repo.
- Authorized: local commits of plan v0.1.0 (D-005) and v0.2.0 (D-006).
- Not authorized yet: further commits, creating the GitHub repo, pushing, moving or changing anything in
  `~/.claude`, `~/.codex` or other repos (P1 and later need the owner's go).

## Done (with evidence)

- Repo created at `~/Documents/semantic-engineering-foundation-os`. First local commit `8a350bc` (plan v0.1.0, D-005). No remote.
- Four sources copied byte-exact from the Claude Code transcript by script; hashes in
  `sources/MANIFEST.json` (S1 `e4d4b369e8e2…`, S2 `23051e3535b7…`, S3 `090dda8b7bc1…`, S4 `5a944c4dee08…`).
- `PLAN.md` v0.1.0, `development/IDEAS.md` (I-001…I-019), `development/DECISIONS.md` (D-001…D-005).
- S5 (Architecture Intelligence Graph proposal) copied byte-exact, hash `ff28dae64b1f…`; folded into
  `PLAN.md` v0.2.0 (§5.5 graph, §5.6 change management, G8–G10, A9–A12, OD-12…OD-15, roadmap P4–P9);
  ideas I-020…I-031 with the new Class column. Committed locally (D-006).
- Coverage pass: local model (qwen4-35b-a3b, 14.3 s) compared S1 and S4 with `PLAN.md` and returned
  2 gaps; both confirmed by grep and fixed (rationale + assumptions in session state; acceptance A8).
  S2 was mapped by hand into I-002…I-006. The pass is a lead list, not proof of full coverage.
- Repo check passed: relative links resolve, all 4 source hashes match `MANIFEST.json`.

## Not done / unverified

- Every design in `PLAN.md` §5 is a proposal; none is built or tested.
- Codex hook parity is inferred from binary strings only.
- The research claims in S5 (RepoGraph, Aider repo map, SCIP, Talk Like a Graph) are not checked here.
- The OKF v0.3 vs public OKF spec difference is not checked (OD-9).

## Open decisions

`PLAN.md` §11, OD-1 to OD-15, each with a recommended pick.

## Next action

Capture the owner's further ideas in `development/IDEAS.md` and fold them into `PLAN.md`. When the
owner says go, start **P1**: move skills, agents, hooks, scripts and global instructions under git
here, with `install.py` linking them back.

## Stop conditions

Stop and ask before: creating or pushing to a GitHub repo, committing, changing `~/.claude` or
`~/.codex`, or writing into any other repository.
