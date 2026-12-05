---
id: EP-00
phase: P0
objective: "Prove the Codex build loop: branch, one commit per verified step, CI, PR, an owner-only acceptance guard, restart safety"
state: done
requirements: [REQ-evidence-verified-completion]
authority: [D-015, D-016, D-017, D-018, D-021]
blocked_by: []
verification_required:
  - python3 tools/sef_graph.py check
  - python3 -m unittest tools.test_sef_graph
  - gitleaks git --no-banner --redact .
stop_conditions: [development/CODEX_BUILD.md, "Stop conditions"]
next_action: "Launcher starts active EP-01 and performs the real kill/restart proof after its first commit"
---

# EP-00: Prove the Codex build loop

This ExecPlan is a living document. The sections Progress, Surprises & Discoveries, Decision Log, and
Outcomes & Retrospective must be kept up to date as work proceeds. The rules are in
`development/PLANS.md`; the run contract is in `development/CODEX_BUILD.md`.

## Purpose / Big Picture

After this plan, every later ExecPlan can run unattended. Commits, pushes, pull requests and CI will be
proven to work from inside a Codex run under `workspace-write`. A pull request that adds an `accepted`
decision row will be flagged for the owner, and a killed run will be known to restart cleanly. SEF's design
does not change.

## Progress

- [x] (2026-12-05 05:20 UTC) Create branch `codex/EP-00` from current `HEAD` (`main`, `db3c452`).
- [x] (2026-12-05 05:20 UTC) Add `.gitignore`: `__pycache__/`, `*.pyc`, `.venv/`, `.codex-runs/`, `.DS_Store`.
- [x] (2026-12-05 05:22 UTC) Add `tools/check_accepted_rows.py` and its tests; all 6 pass, recorded as `EV-owner-acceptance`.
- [x] (2026-12-05 05:23 UTC) Add `.github/workflows/check.yml`; YAML parses and the configured triggers, Python matrix and PR-only guard match the contract. Remote execution remains pending.
- [x] (2026-12-05 05:24 UTC) Run every command in `verification_required`; `EV-ep00-unit-tests`, `EV-ep00-graph-check` and `EV-ep00-secrets` all record exit 0.
- [x] (2026-12-05 05:24 UTC) Push `codex/EP-00` and open PR #1, "EP-00: prove the Codex build loop", against `main`.
- [x] (2026-12-05 05:28 UTC) Observe passing Python 3.9 and 3.11 PR jobs in run `47483826035`; record `EV-ep00-ci`. The non-required owner-acceptance job fails on inherited D-022, as prescribed; the overall PR run is not green.
- [x] (2026-12-05 05:30 UTC) Write Outcomes & Retrospective, then write `development/execplans/EP-01-harness-under-git.md` (P1, in-repo
      part only) with `state: active`, and set this plan to `state: done`.

## Surprises & Discoveries

- 2026-12-05 05:26 UTC: first CI configuration failed before tests: `ubuntu-latest` selected Ubuntu 26.04,
  and setup-python reported no Python 3.9 x64 distribution. Run `47483648902`, job `145560142069`.
  The official actions/python-versions manifest lists Python 3.9.25 and 3.11.18 for Ubuntu 24.04.
  Pin the matrix job to `ubuntu-24.04`; preserve both Python versions and every test. This is the
  second CI configuration attempt.

- 2026-12-05 05:08 UTC: the first branch command, `git switch -c codex/EP-00 main`, exited 128:
  `fatal: Unable to create '/Users/king/Documents/semantic-engineering-foundation-os/.git/index.lock': Operation not permitted`.
  This session permits repository file writes but explicitly makes `.git` read-only, with no approval
  escalation available. The branch was not created; HEAD remains on `main`. D-018's unverified
  assumption about `.git` access failed in this environment. Repeating the same command cannot change
  that permission boundary.

## Decision Log

- Decision: pin the test runner to Ubuntu 24.04, replacing the plan's `ubuntu-latest` implementation
  detail. Rationale: the observed Ubuntu 26.04 runner cannot install required Python 3.9, while the
  [official manifest](https://raw.githubusercontent.com/actions/python-versions/main/versions-manifest.json)
  supplies both required runtimes on 24.04. Date/Author: 2026-12-05, Codex (assistant).

- Decision: compare accepted decision IDs, so existing notes edits pass and an assistant-to-accepted
  transition is flagged. Rationale: new acceptance requires the owner. Date/Author: 2026-12-05, Codex (assistant).
- Decision: use `git push origin codex/EP-00` without `-u`. Rationale: D-022 forbids git config changes;
  setting an upstream would write branch config. Date/Author: 2026-12-05, Codex (assistant).

- Decision: `.git` is writable in build runs, and the launcher `development/codex_build.py` starts runs, pushes when
  a run cannot, and runs the restart test (D-022, after this plan's first run was blocked by the read-only `.git`).
  Rationale: the owner wants no one driving. Wherever this plan says "the driver" below, read "the launcher".
  Date/Author: 2026-12-05, Claude (assistant), recording the owner's D-022.
- Decision: the restart test is run by the driver (whoever starts `codex exec`), not by Codex.
  Rationale: a Codex run cannot kill its own process and then observe the restart.
  Date/Author: 2026-12-04, Claude (assistant).
- Decision: the acceptance guard flags a PR and fails its check, but it is not made a required check.
  Rationale: only the owner accepts. When the owner adds an `accepted` row on purpose, they merge anyway.
  Date/Author: 2026-12-04, Claude (assistant).

## Outcomes & Retrospective

The in-run Progress items are delivered on `codex/EP-00` in private PR #1. The guard passes all six
CLI integration tests; the full local suite passes 37 tests. Both required Python CI jobs pass. The first
CI configuration failed because Ubuntu 26.04 lacks Python 3.9; pinning the test runner to Ubuntu 24.04
resolved setup without removing a runtime or test. The non-required acceptance job remains failed on
inherited, already owner-approved D-022; the overall PR run is therefore red. No guard exemption was added.

This plan is marked `done` for the prescribed handoff to active EP-01. Its full restart acceptance is
STILL UNPROVEN until the launcher kills and restarts EP-01 after its first commit and records no duplicate
step. EP-01 carries that open obligation; this run cannot observe its own later launcher transition.
The P1 live link and fresh-session proofs remain owner-gated under D-015.

## Context and Orientation

This repository is the plan and the prototype for Semantic Engineering Foundation OS (SEF). Start with
`AGENTS.md`, then `development/SESSION_STATE.md`.

The only code is `tools/sef_graph.py`, a compiler and query tool over the authored records, tested by
`tools/test_sef_graph.py` with stdlib `unittest`. Its only dependency is PyYAML. On the owner's Mac the
system Python is 3.9.6 with PyYAML 6.0.3. D-011 moves SEF tools to Python 3.11+ from P3, so CI runs both.

`python3 tools/sef_graph.py check` fails on invalid records, stale generated files or stale evidence.
`compile` regenerates `architecture/graph/graph.json`, `architecture/views/` and `architecture/registries/`;
never edit those by hand. The OKF validator lives outside the repo (`~/.claude/scripts/validate_okf.py`)
until P1, so CI does not run it yet.

Decision rows live in `development/DECISIONS.md` as a Markdown table:
`| D-### | date | status | decision | owner words | notes |`. Only the owner writes `accepted`
(RK-agent-self-acceptance).

## Plan of Work

First, ignore files that should never be committed. Next, write a small guard script, with tests, that
compares `development/DECISIONS.md` between two git revisions and lists added rows whose status is
`accepted`. Then add one GitHub Actions workflow with two jobs:
- `check` runs the graph check and the unit tests on Python 3.9 and 3.11;
- `owner-acceptance` runs only on pull requests and calls the guard with the PR's base and head.

Then push the branch, open the PR and watch CI. End by handing over to EP-01.

## Concrete Steps

Run all commands from the repository root.

    git switch -c codex/EP-00 main          # or `git switch codex/EP-00` if it exists
    python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows
    python3 tools/sef_graph.py compile && python3 tools/sef_graph.py check

`.github/workflows/check.yml`:
- triggers: `push` on any branch, and `pull_request`;
- job `check`: matrix `python-version: ["3.9", "3.11"]`; steps `actions/checkout@v4`,
  `actions/setup-python@v5`, `pip install pyyaml`, `python tools/sef_graph.py check`,
  `python -m unittest tools.test_sef_graph tools.test_check_accepted_rows`;
- job `owner-acceptance` (pull requests only): `actions/checkout@v4` with `fetch-depth: 0`, then
  `python tools/check_accepted_rows.py --base origin/${{ github.base_ref }} --head HEAD`.

Push and open the PR:

    gitleaks git --no-banner --redact .
    git push -u origin codex/EP-00
    gh pr create --base main --head codex/EP-00 --title "EP-00: prove the Codex build loop" --body-file <summary>
    gh pr checks --watch

If `git push` or `gh` cannot authenticate inside the sandbox, record the error under Surprises & Discoveries
and stop with the branch committed locally. The driver then pushes from outside the sandbox.

## Validation and Acceptance

- CI passes on the PR for Python 3.9 and 3.11.
- The guard's tests include planted cases that must be caught:
  - an added `accepted` row is reported, and the script exits 1;
  - an added `assistant` row is not reported;
  - an existing `accepted` row whose notes change is not reported;
  - a file with no table exits 0.
- Restart test, run by the driver: start a run on EP-01, kill it with `timeout` after its first commit, and run
  it again. `git log` must show no duplicate step commit, and Progress must resume at the first unchecked item.
- `python3 tools/sef_graph.py check` reports 0 errors and 0 stale evidence on the branch.

## Idempotence and Recovery

Every step can be repeated:
- `git switch` reuses the branch;
- files are rewritten to the same content;
- `git push` of the same commits changes nothing;
- `gh pr create` is skipped when `gh pr view codex/EP-00` finds the PR.

A killed run resumes from the last commit and the first unchecked Progress item.

## Artifacts and Notes

Baseline observations from the blocked run (2026-12-05 UTC):

- Starting revision: `0d0b1e3942fd95b1e6bcc587725e1b3686edd221`; clean `main...origin/main`.
- `python3 tools/sef_graph.py check`: exit 0; 0 errors, 0 warnings, 0 stale generated files,
  0 stale evidence records.
- `python3 -m unittest tools.test_sef_graph`: exit 0; 24 tests passed in 2.036 seconds.
- `git switch -c codex/EP-00 main`: exit 128, as recorded above. `git status --short --branch`
  afterwards still showed clean `main...origin/main`.

These are baseline observations, not proof of EP-00 acceptance. No new evidence IDs, PR URL or CI
results exist for this run. The checkpoint edits remain uncommitted because `.git` is read-only.

## Interfaces and Dependencies

`tools/check_accepted_rows.py --base <rev> --head <rev> [--path development/DECISIONS.md]`:
- reads the file at both revisions with `git show <rev>:<path>`;
- parses table rows that start with `| D-`;
- prints each row added at `head` whose third cell is `accepted`;
- exits 1 if there are any, else 0;
- uses the stdlib only;
- has a `sef-implements: C-records` tag in its docstring.

Its tests in `tools/test_check_accepted_rows.py` use temporary git repositories.

The workflow uses GitHub-hosted `ubuntu-latest`, `actions/checkout@v4` and `actions/setup-python@v5`.

Resume checkpoint (2026-12-05 05:20 UTC): clean starting revision `db3c45226d2f90b988441d7f26977319d94e34ea`;
`git switch -c codex/EP-00` passed. The private GitHub repository was confirmed through its metadata.
Remote `main` lacks the already owner-approved D-022 row carried by `db3c452`; the guard must flag it
when comparing this branch to `origin/main`. No acceptance-row exception is authorized.

Guard proof: `python3 -m unittest tools.test_check_accepted_rows` passes 6 tests over real temporary Git
repositories, including every mandated planted case, status promotion and an invalid revision. The local
model draft used CSV instead of the Markdown contract and was rejected before tests were added.

CI wiring includes the 7 existing launcher tests alongside graph and guard tests, because D-022 added
the launcher before this run. The base branch is passed through an environment variable to the shell.

Local verification: all 37 tests pass (24 graph, 6 guard, 7 launcher). All original test files,
`development/DECISIONS.md` and `development/codex_build.py` are byte-unchanged from starting HEAD.
`git diff --check` is clean. `gitleaks git --no-banner --redact .` reports no leaks.

PR: https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/pull/1

The connector could not create the PR because it requires approval and this session uses approval policy
`never`; the explicitly prescribed `gh pr create --body-file` succeeded. Push used no upstream-config write.
The first push run is https://github.com/Kingsley-Cyber/semantic-engineering-foundation-os/actions/runs/47483648902.

CI remediation (2026-12-05 05:26 UTC): the matrix runner is pinned to Ubuntu 24.04. No Python version, test,
assertion, or guard was removed or bypassed. Both original-revision PR and push runs exercise the same
failed first configuration; the repaired configuration will be evaluated once before the stop rule applies.

Remote proof on `19779fb`: PR run `47483826035` has `check (3.9)=success` and
`check (3.11)=success`. Push run `47483820293` also passes both Python jobs. The PR run has overall
`failure` because `owner-acceptance` exits 1 and prints exactly D-022; job `145560719285` confirms it.
The guard is deliberately non-required per this plan's existing Decision Log. D-022 already records
the owner's approval and explicitly permits stacked builds without waiting for merges. This is an
owner-review flag, not permission for the agent to merge or suppress a check. `EV-ep00-ci` preserves
the overall failure and every job conclusion while asserting success for both required Python jobs.

Handoff review: EP-01 covers the full personal harness inventory, hash-verified ingestion, scratch-home
install/uninstall, existing validator behavior and CI, with the live link boundary explicit. The local
model draft was corrected for invented hook names and graph IDs, incomplete source roots, sampled
coverage, inconsistent layout and its omitted CI validator integration.
