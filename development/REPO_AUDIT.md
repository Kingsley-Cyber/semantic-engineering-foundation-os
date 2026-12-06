# Repo audit: SEF-OS after the build

Audited 2026-12-06 by the supervising assistant (Claude), at the owner's request (I-080):
"hey when codex is done analyze it e2e and document and fix and ensure documentatiosn ont he repo is doens. and repo is done"

## Bottom line

- The repo is finished as far as an agent can take it. All nine gates pass (94 tests). `check` reports 0 errors.
- This pass found one real defect: SEF's own graph silently dropped 20 decision and idea rows,
  including the accepted decisions D-042 and D-045. It is fixed, and `check` now fails on that pattern.
- Every hand-written document now matches the build. Planning-era claims carry dated *As built* notes.
- What remains needs the owner: merges, the live link, live Claude-host proofs, the adoption patches
  and real use. The queue is OS-1…OS-20 in [OWNER_STEPS.md](OWNER_STEPS.md).

## Method

1. Map the tree, the entry documents, CI and the gate list (EP-09 `verification_required`).
2. Run the nine gates. Run each documented core `sef` command in a temporary repo. Run `install.py` and
   `--uninstall` against a temporary home folder.
3. Query SEF's own graph with `gaps`. Cross-check every ledger row against the graph nodes.
4. Scan 24 documents for stale claims on the local GPU (`qwen3.8-27b`). The leads are `inferred`;
   each one was confirmed by a targeted `grep` or by reading the line before any edit.
5. Check links and anchors in 223 documents. Check hygiene: junk files, file sizes, home paths, LAN addresses.
6. Refresh stale evidence only through `python3 tools/sef_graph.py evidence run`.

## Defects found and fixed

| # | Defect | Effect | Fix |
|---|---|---|---|
| F1 | `md_tables` stops at a blank line, so 17 DECISIONS rows (D-031…D-047) and 3 IDEAS rows (I-077…I-079) never reached `graph.json`. | `why`, `impact`, `gaps` and the views missed those decisions, including accepted D-042 and D-045. `check` reported 0 errors. | A ledger row outside its table is now a `check` error (closed world). The 15 blank lines were removed; no row text changed. All 126 rows are graph nodes. New test. |
| F2 | An idea status such as `accepted (D-045)` was read as `proposed`. | 3 idea nodes had the wrong status. | The parser reads the leading status word. New test. |
| F3 | CI never ran `tools.test_observed_cli`, `tools.test_observed_check`, `tools.test_observed_identity` or `validate_okf.py knowledge`. | A regression in P9 code or in the knowledge cards could merge unseen. All four were EP-09 gates. | Added to the `graph` and `check` jobs. |
| F4 | Copier 9.19.1 and OpenSpec 2.3.0 are pinned in the code but were recorded as unpinned and unverified. | `gaps` listed 2 unverified integrations. | Added both `--help` inventories and updated the tool and operation records. The help parser now reads the `Sub-commands:` header (Copier). New test. |
| F5 | Six built public operations were `proposed`. Code Review Graph was `defer`, not installed. `OP-observe` and `OP-gaps` were undocumented. | The operation and tool registries misstated the build. | `OP-init`, `OP-resume`, `OP-check`, `OP-snapshot`, `OP-gaps` and `OP-change-propose` are `implemented` with real syntax; resume and check carry a note on their narrower scope. Code Review Graph is `adopt` (D-031). `kernel/README.md` lists both operations. |
| F6 | `sef --help` had no text for init, resume, preflight, check, checkpoint, snapshot and hooks. | A user could not learn the core commands from the CLI. | Help text for each command and option, matched to the code. |
| F7 | The entry documents said "planning; nothing is installed or enforced yet". | A new agent or reader would misjudge the repo. | Rewrote `README.md`. Corrected `AGENTS.md`, `PLAN.md` (0.13.0, §9.2), `CODEX_BUILD.md`, `PLANS.md`, `OWNER_STEPS.md` and `kernel/README.md`. |
| F8 | Architecture documents 01–13 kept planning-era present tense: no hooks, Copier and OpenSpec not installed, A11 not measured, and more. | Misleading design statements. | A dated banner on each document, an *As built* note at each changed statement, and an as-built map in `architecture/index.md`. Components stay `proposed`. |
| F9 | `SESSION_STATE.md` had grown to 663 lines with several stale "Next action" sections. | The current next action was hard to find. | The history moved verbatim to `SESSION_LOG.md` (byte-identical, checked with `cmp`); a short current state replaced it (D-048). |
| F10 | 92 evidence records were stale. | Proof looked older than the code. | 52 re-runnable records were re-run through `evidence run`. The rest stay as history (below). |

## Open findings

| # | Finding | Why it stays open | Who |
|---|---|---|---|
| O1 | `sef impact` and `sef context` take a file path. Their operation records describe `<id\|diff>` and `--role`. | Changing the design or the CLI is a product decision. | owner |
| O2 | Eight built commands have no operation record: `preflight`, `checkpoint`, `hooks`, `index`, `overview`, `explain`, `relationships`, `consumers`. | `C-cli` says every command has a record first. Writing eight records is design work. | owner or a new ExecPlan |
| O3 | Nine public operations in the design are not built: `adopt`, `doctor`, `understand`, `idea`, `status`, `why`, `capture`, `docs sync`, `review`. | Out of the P0–P9 acceptance scope. | owner |
| O4 | Tracked files hold absolute home paths: 62 evidence files, 11 adoption files, 11 files in 7 skills, `registry.toml` and a few records. Three skills hold LAN addresses. | The repo is private. The skills are copies of the live harness, so editing them would change the owner's tools. | owner, before any change of visibility |
| O5 | Two harness skills hold links that do not resolve here: a `file:///` path in `cpcs-research` and an example link in `okf-authoring`. | Harness content, copied as-is in P1. | owner |
| O6 | 40 evidence records stay stale. | They are history: failing receipts, pinned commits, CI and hand-off records. `EV-ep06-round2-inputs` froze the hash of `tools/test_baseline.py` before the approved D-045 fix (`f933bf8`), so its replay now fails by design. | none |
| O7 | 17 evidence records hold a non-zero exit. | Each records a real failure during the build: the owner-acceptance guard and the CI runs that include it (7, by design until merge); EP-03 compatibility before D-027 and the Claude host login (3); EP-04 sandbox and pre-existing native-suite failures and early adoption attempts (4); the blocked A11 and recovery startups (2); one gate record whose two commands were joined into one, which `unittest` rejected with exit 2 (1). | none |
| O8 | The `owner-acceptance` CI job fails on every PR until the merge. | By design: it flags accepted rows for the owner (OS-1). | owner |
| O9 | Windows is untested. The live host proofs ran on macOS only. | No Windows host in this setup. | owner |
| O10 | `gaps` lists 22 consequences with no owner, 15 open decisions that affect the design, 19 open risks and 8 contracts with no validation. | Design backlog from P0b, outside P0–P9 acceptance. | owner |

## Gates

Run on 2026-12-06 on macOS (system Python 3.9.6; Python 3.11 through uv), before the final evidence refresh.
The exact commands are in [README.md](../README.md#check).

| Gate | Result | Seconds |
|---|---|---|
| `python3 tools/sef_graph.py check` | 0 errors, 0 warnings, 0 stale generated files | 5 |
| Prototype suites (system Python 3.9) | 51 tests OK, including 3 new tests from this pass | 46 |
| Kernel, baseline, recovery, audit and upgrade suites (Python 3.11, Copier 9.19.1) | 28 tests OK | 87 |
| Graph and change-proposal suites (code-review-graph 2.4.0, OpenSpec 2.3.0) | 7 tests OK | 12 |
| Observation suites | 8 tests OK | 6 |
| `validate_okf.py prompts`, `architecture`, `knowledge` | PASS, PASS, PASS | 1 |
| `gitleaks git --no-banner --redact .` | no leaks found | 6 |

## Smoke runs

| Run | Result |
|---|---|
| `./sef init`, `resume`, `preflight`, `check`, `checkpoint`, `snapshot` on a fresh temporary repo | all exit 0; `check` prints `OK: structural checks passed` |
| `./sef hooks --host claude` and `--host codex` | exit 0; Claude settings hold SessionStart, UserPromptSubmit, Stop, PreCompact and SessionEnd |
| `python3 install.py --home <temp>`, then `--uninstall` | 56 links made; 0 left after uninstall; originals restored |
| Links and anchors in 223 documents | 0 broken, except the two harness links in O5 |

## Hygiene

- No junk files are tracked (`.DS_Store`, `__pycache__`, `*.pyc`, backups).
- The largest tracked files are `architecture/graph/graph.json` (about 3.7 MB, generated),
  `architecture/graph/evidence.yaml` (about 1.2 MB) and three copies of one EP-07 retrieval output (about 0.8 MB each,
  one per attempt).
- Home paths and LAN addresses: see O4.

## Changes in this pass

| Commit | What |
|---|---|
| `023d9db` | Refresh 52 stale evidence records through `evidence run` |
| `4565c78` | F1–F6: graph row loss, idea status, Copier and OpenSpec, help text, CI |
| documents commit | F5 (operation records), F7–F9: documents, ledger rows I-080 and D-048 |
| evidence commit | Re-run the evidence records that this pass made stale |

## Provenance

- No `accepted` row was written. D-048 is an `assistant` row. I-080 holds the owner's words verbatim.
- Nothing was written outside this repo and its scratch folders. Nothing was merged or pushed to `main`.
- Evidence entered only through `evidence run`. Generated files came only from `compile`.
- The local GPU produced leads only. Every fix rests on a line read or a command run in this pass.
