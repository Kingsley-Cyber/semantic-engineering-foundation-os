# Semantic Engineering Foundation OS (SEF-OS)

SEF-OS is an engineering operating environment for LLM coding agents (Claude Code and Codex).

- It keeps development state on disk, so a session end or a compaction cannot erase it.
- It gives each project a baseline that the project can upgrade later.
- It keeps one versioned harness: skills, agents, hooks, global rules and scripts.
- It offers an optional code graph that answers impact questions before a change.

## Status: built and merged (2026-12-06)

Codex built phases P0 to P9 of [PLAN.md](PLAN.md) through ExecPlans EP-00 to EP-09. All ten are `done`.
On the owner's word, the PR stack is merged to `main` in order (OS-1). The owner has not accepted the designs yet.

| Still open | Owner step |
|---|---|
| A fresh Codex session through the linked harness, after its usage limit resets. | OS-21 |
| Live Claude-host proofs for the kernel (P2) and the baseline (P3). | OS-3, OS-5 |
| URCP's 3 pre-existing test failures. The `language` and URCP continuity patches are prepared, not applied. | OS-6, OS-7, OS-8 |
| Optional owner semantic spot-check of the seven mechanically promoted `knowledge/_canon/` cards. One verified draft stays held. | OS-17 |
| The live baseline upgrade (A5) and the weekly audit scheduler. | OS-18, OS-19 |
| A later real failure caught by the failure-derived check (P9). | OS-20 |

- P6 is accepted with a gap: 5 of 6 recovery criteria pass (A9 partial, D-042, OS-16).
- The A11 comparison found no savings from the graph. Graph use stays optional.
- The live host proofs ran on macOS only. CI runs the suites on Linux. Windows is untested.

Detail: [development/REPO_AUDIT.md](development/REPO_AUDIT.md) and [development/OWNER_STEPS.md](development/OWNER_STEPS.md).
Only `accepted` rows in [development/DECISIONS.md](development/DECISIONS.md) are owner decisions.
Every design stays `proposed` until the owner accepts it.

## What each phase delivered

| Phase | ExecPlan, PR | Delivered in this repo | Result |
|---|---|---|---|
| P0 Build loop | EP-00, #1 | CI, the accepted-row guard, `.gitignore` for run output | The launcher's restart test passed in all 7 launcher starts |
| P1 Harness under git | EP-01, #2 | 56 host paths in `skills/`, `agents/`, `global/`, `scripts/`, `kernel/hooks/`; reversible `install.py` | Linked live from `~/.sef-hub` (OS-2, 2026-12-06) |
| P2 Kernel v0 | EP-02, #3 | `sef` continuity commands and hooks for both hosts | Codex live proofs pass; Claude live proofs open (OS-3) |
| P3 Baseline v1 | EP-03, #4 | `baseline/`: Copier template, `foundation.toml`, governance files | Scratch init passes; real init on both hosts open (OS-5) |
| P4 Adopt continuity | EP-04, #5 | Patches for `language` and URCP in `development/adoption/` | Pass on captured copies; not applied (OS-7) |
| P5 Graph v0 | EP-05, #6 | `sef index` and graph queries on code-review-graph | Impact matches source inspection and graft; no savings (A11) |
| P6 Complete cycle | EP-06, #7 | The full cycle on a scratch project; a recovery-surface fix | A9 5 of 6 (D-042); A10 mechanical proof |
| P7 Knowledge seed | EP-07, #8 | Seven canon cards in `knowledge/_canon/` and one held draft in `knowledge/_drafts/` | Mechanical gate promotes grounded cards; Q4/Q6 retrieval fixes landed with I-084 |
| P8 Audit and upgrade | EP-08, #9 | `sef audit`, `sef upgrade` with undo, baseline 1.1.0 | In-repo upgrade and undo verified; live A5 open |
| P9 Observed view | EP-09, #10 | `sef observe`, `flow`, `drift`; a failure-derived check | A12 passes for the mechanical contract; OS-20 open |

## Requirements

| Tool | Needed for |
|---|---|
| git | everything |
| Python 3.9+ with PyYAML | `tools/`, `scripts/`, `install.py` and the prototype test suites |
| [uv](https://docs.astral.sh/uv/) | `./sef`: uv supplies Python 3.11+, PyYAML, rdflib, owlrl, pyshacl and Copier 9.19.1 |
| code-review-graph 2.4.0 | the optional graph commands (`sef index`, `impact`, `context` and the others) |
| Node 22 with `npx` | `sef change propose`, which runs OpenSpec 2.3.0 |
| gitleaks | the secret scan before each push |

## Quick start

Run these commands from the repository root.

1. List the commands:

   ```bash
   ./sef --help
   ```

2. Initialize a project from the baseline, then read its next action. This repository already has `foundation.toml`, so `./sef resume --repo .` works here:

   ```bash
   ./sef init --repo /path/to/project
   ./sef resume --repo /path/to/project
   ./sef resume --repo .
   ```

3. Check the project, then save a checkpoint and a recovery snapshot:

   ```bash
   ./sef check --repo /path/to/project
   ./sef checkpoint --repo /path/to/project
   ./sef snapshot --repo /path/to/project
   ./sef semantic validate --repo /path/to/project
   ```

4. Print the hook settings for each host:

   ```bash
   ./sef hooks --host claude
   ./sef hooks --host codex
   ```

[kernel/README.md](kernel/README.md) explains every command. [baseline/README.md](baseline/README.md) explains the template.

## The harness hub

This repo is the versioned home of the personal harness: skills, agents, hooks, scripts and global rules (I-081).
[development/harness-inventory.json](development/harness-inventory.json) maps each home path to its copy here.
For example, `~/.claude/skills/agent-reach` maps to `skills/agent-reach`.

### Link it (owner step OS-2)

The live links point at a separate checkout of `main`, `~/.sef-hub` (D-049).
Branch work in another checkout therefore never changes the live harness.

1. From this checkout, make the hub checkout once. `main` must not be checked out here.

   ```bash
   git worktree add ~/.sef-hub main
   ```

2. Compare every live path with its copy. `status` exits 0 when nothing differs and nothing is new.

   ```bash
   python3 ~/.sef-hub/tools/harness_inventory.py status
   ```

3. Preview the links, then link:

   ```bash
   python3 ~/.sef-hub/install.py --home "$HOME" --dry-run
   python3 ~/.sef-hub/install.py --home "$HOME"
   ```

- The installer keeps each replaced original in `~/.sef-install/backups/`.
- `python3 ~/.sef-hub/install.py --home "$HOME" --uninstall` puts the originals back.
- A home path that links into another repository stays with that repository. The installer skips it and says so.
  Today that applies to `local-gpu-offload` (local-ai-stack) and `video-playbook`.

### Grow it

After the link, each home path is a link into `~/.sef-hub`. An edit through it is an edit in the repo.
Run these commands in `~/.sef-hub`:

| To | Run |
|---|---|
| See what differs, what is missing and what is new | `python3 tools/harness_inventory.py status` |
| Commit your edits with the regenerated graph | `python3 tools/harness_inventory.py save -m "message"` |
| Add a new live skill, agent, hook or script | `python3 tools/harness_inventory.py add ~/.claude/skills/<name>`, then `python3 install.py --home "$HOME"` |
| Copy newer live files of unlinked paths into the repo | `python3 tools/harness_inventory.py sync` |

- `save` compiles the graph, runs `check`, and commits only the harness and the generated files.
- `save` refuses while other files have changes, so the generated graph always matches the commit.
- `save` commits on the hub's current branch. Push that branch, or open a pull request first to run CI.
- The second `install.py` run links only the new bindings and leaves the others alone.
- local-ai-stack's installer edits a managed block inside `CLAUDE.md` and `AGENTS.md` in place.
  After the link, those edits land in the hub, and `save` commits them.
- Gemini (`~/.gemini/GEMINI.md`) and OpenCode files are not in the hub yet.

## Check

These are the final gates (EP-09). Run them from the repository root.
CI runs the same suites, except the gitleaks scan, in [.github/workflows/check.yml](.github/workflows/check.yml).

```bash
python3 tools/sef_graph.py check
python3 -m unittest tools.test_sef_graph tools.test_check_accepted_rows development.test_codex_build tools.test_install tools.test_install_recovery tools.test_harness_portability tools.test_harness_hub tools.test_evidence_replay tools.test_okf_fallback
uv run --python 3.11 --with copier==9.19.1 --with pyyaml python -m unittest tools.test_kernel tools.test_kernel_capture tools.test_kernel_hooks tools.test_baseline tools.test_evidence_replay tools.test_recovery_surface tools.test_audit_cli tools.test_upgrade_cli tools.test_pr1_cleanup
uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_graph_cli tools.test_graph_alias tools.test_change_cli
uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python -m unittest tools.test_observed_cli tools.test_observed_check tools.test_observed_identity
python3 scripts/validate_okf.py prompts
python3 scripts/validate_okf.py architecture
python3 scripts/validate_okf.py knowledge
gitleaks git --no-banner --redact .
```

`tools/sef_graph.py check` also counts evidence records whose subject files changed after they ran.
A stale record is older proof, not a failure. `python3 tools/sef_graph.py evidence run` writes a fresh one.

## Layout

```
semantic-engineering-foundation-os/
├── AGENTS.md            rules for agents in this repo (CLAUDE.md imports it)
├── PLAN.md              the plan: goals, architecture, roadmap, acceptance criteria
├── sef                  the CLI entry point (a uv script with PyYAML)
├── foundation.toml      this repo's self-hosted role mapping
├── install.py           links the harness into a home folder; --uninstall reverses it
├── registry.toml        the project paths that `sef audit` inspects
├── .github/workflows/   CI: check, kernel, graph, owner-acceptance
├── kernel/              sef.py (continuity), graph.py, change.py, observed.py
│   └── hooks/           the SEF continuity hook and the host hooks under git
├── baseline/            Copier template 1.1.0, render.py, audit.py, upgrade.py, weekly-audit.sh
├── skills/              harness skills
├── agents/              harness subagents
├── global/              the global AGENTS.md and CLAUDE.md for both hosts
├── scripts/             validate_okf.py and the session scripts
├── knowledge/           OKF knowledge bundle; _canon/ holds 7 cards, _drafts/ holds 1 held card
├── tools/               sef_graph.py (the graph of SEF itself), harness_inventory.py (the hub), guards, tests
├── architecture/        design package (OKF): 13 chapters, graph/, views/, registries/
├── development/
│   ├── SESSION_STATE.md     current state and next action
│   ├── SESSION_LOG.md       earlier session records
│   ├── OWNER_STEPS.md       steps only the owner can do
│   ├── REPO_AUDIT.md        the end-to-end audit of the built repo
│   ├── DECISIONS.md         decisions D-###; only accepted rows bind
│   ├── IDEAS.md             ideas I-###
│   ├── FAILURES.md          failures that become lessons and checks
│   ├── PLANS.md             ExecPlan rules
│   ├── execplans/           EP-00 … EP-09
│   ├── CODEX_BUILD.md       the build contract
│   ├── codex_build.py       the launcher that ran the build
│   ├── harness-inventory.json   every host path that install.py links, with file hashes
│   ├── adoption/            P4 patches for other repos
│   └── evidence/            receipts from each ExecPlan
├── prompts/             prompt index (OKF bundle)
└── sources/             verbatim inputs S1–S9; never edited
```

## Read next

| File | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | How an agent works in this repo |
| [development/SESSION_STATE.md](development/SESSION_STATE.md) | Current state and next action |
| [development/OWNER_STEPS.md](development/OWNER_STEPS.md) | The owner queue, with commands, checks and undo steps |
| [development/REPO_AUDIT.md](development/REPO_AUDIT.md) | What was checked end to end, what was fixed, what stays open |
| [PLAN.md](PLAN.md) | Problem, goals, architecture, roadmap and the build outcome (§9.2) |
| [kernel/README.md](kernel/README.md) | The `sef` CLI |
| [baseline/README.md](baseline/README.md) | The project baseline and its upgrades |
| [architecture/index.md](architecture/index.md) | The design package and the as-built map |
