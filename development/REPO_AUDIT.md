# Repo audit: SEF-OS after the build

Audited 2026-12-06 by the supervising assistant (Claude), at the owner's request (I-080):
"hey when codex is done analyze it e2e and document and fix and ensure documentatiosn ont he repo is doens. and repo is done"

## Bottom line

- The repo is finished as far as an agent can take it. All nine gates pass (95 tests). `check` reports 0 errors.
- The most serious defect: SEF's own graph silently dropped 20 decision and idea rows, including the
  accepted decisions D-042 and D-045. It is fixed, and `check` now fails on that pattern.
- `check` also passed a stale `graph.json`. It now compares the whole file with what compile writes.
- Every hand-written document now matches the build. Planning-era claims carry dated *As built* notes.
- The PR stack is merged to `main` in order, on the owner's word (OS-1).
- What remains needs the owner: live Claude-host proofs, the adoption patches and real use. The live link is
  done (OS-2, 2026-12-06).
  The queue is in [OWNER_STEPS.md](OWNER_STEPS.md).

## Method

1. Map the tree, the entry documents, CI and the gate list (EP-09 `verification_required`).
2. Run the nine gates. Run each documented core `sef` command in a temporary repo. Run `install.py` and
   `--uninstall` against a temporary home folder.
3. Query SEF's own graph with `gaps`. Cross-check every ledger row against the graph nodes.
4. Scan 24 documents for stale claims on the local GPU (`qwen3.8-27b`). The leads are `inferred`;
   each one was confirmed by a targeted `grep` or by reading the line before any edit.
5. Check links and anchors in 223 documents. Check hygiene: junk files, file sizes, home paths, LAN addresses.
6. Refresh stale evidence only through `python3 tools/sef_graph.py evidence run`.
7. An independent reviewer (Claude Sonnet, read-only) re-ran the gates, read every diff hunk and looked for
   weakened tests. Its verdict: pass with findings, nothing blocking. F11 follows from its first finding,
   F12 is its second, and O11 is a finding that stays open.
8. Check every commit of this pass on its own tree, in a clean worktree. `check` passes on each one.

## Defects found and fixed

| # | Defect | Effect | Fix |
|---|---|---|---|
| F1 | `md_tables` stops at a blank line, so 17 DECISIONS rows (D-031…D-047) and 3 IDEAS rows (I-077…I-079) never reached `graph.json`. | `why`, `impact`, `gaps` and the views missed those decisions, including accepted D-042 and D-045. `check` reported 0 errors. | A ledger row outside its table is now a `check` error (closed world). The 15 blank lines were removed; no row text changed. Every ledger row is a graph node (128 now: 48 decisions, 80 ideas). New test. |
| F2 | An idea status such as `accepted (D-045)` was read as `proposed`. | 3 idea nodes had the wrong status. | The parser reads the leading status word. New test. |
| F3 | CI never ran `tools.test_observed_cli`, `tools.test_observed_check`, `tools.test_observed_identity` or `validate_okf.py knowledge`. | A regression in P9 code or in the knowledge cards could merge unseen. All four were EP-09 gates. | Added to the `graph` and `check` jobs. |
| F4 | Copier 9.19.1 and OpenSpec 2.3.0 are pinned in the code but were recorded as unpinned and unverified. | `gaps` listed 2 unverified integrations. | Added both `--help` inventories and updated the tool and operation records. The help parser now reads the `Sub-commands:` header (Copier). New test. |
| F5 | Six built public operations were `proposed`. Code Review Graph was `defer`, not installed. `OP-observe` and `OP-gaps` were undocumented. | The operation and tool registries misstated the build. | `OP-init`, `OP-resume`, `OP-check`, `OP-snapshot`, `OP-gaps` and `OP-change-propose` are `implemented` with real syntax; resume and check carry a note on their narrower scope. Code Review Graph is `adopt` (D-031). `kernel/README.md` lists both operations. |
| F6 | `sef --help` had no text for init, resume, preflight, check, checkpoint, snapshot and hooks. | A user could not learn the core commands from the CLI. | Help text for each command and option, matched to the code. |
| F7 | The entry documents said "planning; nothing is installed or enforced yet". | A new agent or reader would misjudge the repo. | Rewrote `README.md`. Corrected `AGENTS.md`, `PLAN.md` (0.13.0, §9.2), `CODEX_BUILD.md`, `PLANS.md`, `OWNER_STEPS.md` and `kernel/README.md`. |
| F8 | Architecture documents 01–13 kept planning-era present tense: no hooks, Copier and OpenSpec not installed, A11 not measured, and more. | Misleading design statements. | A dated banner on each document, an *As built* note at each changed statement, and an as-built map in `architecture/index.md`. Components stay `proposed`. |
| F9 | `SESSION_STATE.md` had grown to 663 lines with several stale "Next action" sections. | The current next action was hard to find. | The history moved verbatim to `SESSION_LOG.md` (byte-identical, checked with `cmp`); a short current state replaced it (D-048). |
| F10 | 92 evidence records were stale at the start. This pass's own edits made 61 more stale. | Proof looked older than the code. | Re-run only through `evidence run`: 52 records at the start, then 59 of the 61 after the edits, in two passes (43, then 42). The review fixes touched files that 26 refreshed records cite, so those ran twice. The rest stay as history (O6). |
| F11 | `check` compared `graph.json` with the compile output only through `meta.inputs`, the hashes of the record files. Compile also reads every document and evidence subject. | A stale `graph.json` passed `check`. The first code commit of this pass held one; it was rebuilt before the push. | `check` now compares the whole text, built by the same function that compile uses to write it. New test. |
| F12 | `05-architecture.md` gave `C-cli` the state "built". Eight commands have no operation record (O2), and two differ from theirs (O1). | The component looked complete against its own rule. | The state is now "partial" and names O1 and O2. |

## Open findings

| # | Finding | Why it stays open | Who |
|---|---|---|---|
| O1 | `sef impact` and `sef context` take a file path. Their operation records describe `<id\|diff>` and `--role`. | Changing the design or the CLI is a product decision. | owner |
| O2 | Eight built commands have no operation record: `preflight`, `checkpoint`, `hooks`, `index`, `overview`, `explain`, `relationships`, `consumers`. | `C-cli` says every command has a record first. Writing eight records is design work. | owner or a new ExecPlan |
| O3 | Nine public operations in the design are not built: `adopt`, `doctor`, `understand`, `idea`, `status`, `why`, `capture`, `docs sync`, `review`. | Out of the P0–P9 acceptance scope. | owner |
| O4 | Tracked files hold absolute home paths: 62 evidence files, 11 adoption files, 11 files in 7 skills, `registry.toml` and a few records. Three skills hold LAN addresses. | The repo is private. The skills are copies of the live harness, so editing them would change the owner's tools. | owner, before any change of visibility |
| O5 | Two harness skills hold links that do not resolve here: a `file:///` path in `cpcs-research` and an example link in `okf-authoring`. | Harness content, copied as-is in P1. | owner |
| O6 | 43 evidence records stay stale. | They are history. 40 were kept at the start: failing receipts, pinned commits, CI and hand-off records. Among them, `EV-ep06-round2-inputs` froze the hash of `tools/test_baseline.py` before the approved D-045 fix (`f933bf8`), so its replay now fails by design. `EV-ep09-ci` and `EV-ep09-final-proof` assert that `.github/workflows/check.yml` keeps its EP-09 bytes (`8d514a7`). F3 added two CI steps, so both now exit 1 by design. Since the skill hub (D-049), `EV-harness-inventory` stays stale too. It runs `verify-sources`, which compares a fresh capture of the live home with the inventory. The live harness changes after each record, for example in the skills that other repositories own. `status` and `sync` now handle that drift. | none |
| O7 | 17 evidence records hold a non-zero exit. | Each records a real failure during the build: the owner-acceptance guard and the CI runs that include it (7, by design until merge); EP-03 compatibility before D-027 and the Claude host login (3); EP-04 sandbox and pre-existing native-suite failures and early adoption attempts (4); the blocked A11 and recovery startups (2); one gate record whose two commands were joined into one, which `unittest` rejected with exit 2 (1). | none |
| O8 | The `owner-acceptance` CI job failed on every PR until the merge. | Resolved by the merge (OS-1). It now fails only on a PR that newly marks a decision row `accepted`, by design. | none |
| O9 | Windows is untested. The live host proofs ran on macOS only. | No Windows host in this setup. | owner |
| O10 | `gaps` lists 22 consequences with no owner, 15 open decisions that affect the design, 19 open risks and 8 contracts with no validation. | Design backlog from P0b, outside P0–P9 acceptance. | owner |
| O11 | The `sef --help` text has no test. | Each line was checked against the code. A test can show that each command has help text, not that the text stays true. It would go into `tools/test_kernel.py`, which 41 evidence records cite. | owner |
| O12 | `check` compares generated files only when `graph.json` exists. | `tools.test_evidence_replay` runs `check` on a fixture that was never compiled and expects exit 0. Changing this would change tested behavior. | owner |

## Gates

Run on 2026-12-06 on macOS (system Python 3.9.6; Python 3.11 through uv), on the final tree of this pass.
The exact commands are in [README.md](../README.md#check).

| Gate | Result | Seconds |
|---|---|---|
| `python3 tools/sef_graph.py check` | 0 errors, 0 warnings, 0 stale generated files | 5 |
| Prototype suites (system Python 3.9) | 52 tests OK, including 4 new tests from this pass | 45 |
| Kernel, baseline, recovery, audit and upgrade suites (Python 3.11, Copier 9.19.1) | 28 tests OK | 85 |
| Graph and change-proposal suites (code-review-graph 2.4.0, OpenSpec 2.3.0) | 7 tests OK | 12 |
| Observation suites | 8 tests OK | 6 |
| `validate_okf.py prompts`, `architecture`, `knowledge` | PASS, PASS, PASS | 1 or less each |
| `gitleaks git --no-banner --redact .` | no leaks found | 6 |

`graph.json` compiled under Python 3.9 and under Python 3.11 is byte-identical, so the stricter `check` gives one
answer on both CI versions.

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
| `8b042cd` | F1–F6: graph row loss, idea status, Copier and OpenSpec, help text, CI |
| `fb624b1` | F5 (operation records), F7–F9: documents, ledger rows I-080 and D-048 |
| `47ce71f` | Re-run 43 evidence records that this pass made stale |
| `97a18ae` | F11, F12, O11, O12 and this audit's counts; re-run the 42 evidence records that were stale after the fixes |
| last commit | OS-1 done: status lines say merged, O8 resolved; re-run the 12 evidence records these edits made stale |

## Provenance

- No `accepted` row was written. D-048 is an `assistant` row. I-080 holds the owner's words verbatim.
- Nothing was written outside this repo and its scratch folders. During the audit, nothing was merged or pushed
  to `main`. Then, on the owner's word ("merge them all in order"), PRs #1–#10 were merged oldest first with merge
  commits, and this PR last (OS-1).
- Evidence entered only through `evidence run`. Generated files came only from `compile`.
- The local GPU produced leads only. Every fix rests on a line read or a command run in this pass.
- Before the push, the first code commit was rebuilt with the generated files that compile writes for its own
  tree. No pushed commit was rewritten.
- `operations.yaml` records Code Review Graph as `adopt` through D-031, an `assistant` row. Accepted D-020 gives
  that choice to the P5 bake-off and asks for the winner as an `assistant` row. The tool stays `proposed`.
