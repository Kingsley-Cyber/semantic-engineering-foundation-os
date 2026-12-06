# Owner steps

Steps only the owner can do. They never stop the build (D-026): Codex writes each one here, finishes the rest of
its ExecPlan, and starts the next one. The owner does them in any order, at any time.

Rules for Codex: one row per step; give exact commands, how to verify, and how to undo. Never do a step from this
file yourself. Mark a row `done` only when the owner's result is on disk or in the PR.

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-1 | P0, P1 | Merge the PR stack in order (D-016). `owner-acceptance` fails until merge by design: it flags D-022, D-024 and later accepted rows. | Mark the draft PRs #6–#10 ready for review. Merge PR #1, then PR #2, then each later `codex/EP-*` PR, oldest first, with merge commits. Merge the repo-completion PR (`claude/repo-completion`) last. | `git log origin/main` shows each ExecPlan's commits. | Revert the merge commit on GitHub. | done (2026-12-06) by the supervising assistant on the owner's word, "merge them all in order": #1–#10 merged oldest first with merge commits; the repo-completion PR merged last |
| OS-2 | P1 | Link the inventoried host paths into the hub checkout `~/.sef-hub`, a worktree of `main` (D-049). The installer backs up existing files, directories and links. It skips home paths that link into another repository (`local-gpu-offload`, `video-playbook`). Copied hook paths contain the recorded portability adaptations. | From `/Users/king/Documents/semantic-engineering-foundation-os`: `git worktree add /Users/king/.sef-hub main`. Then `python3 /Users/king/.sef-hub/tools/harness_inventory.py status` (exit 0), `python3 /Users/king/.sef-hub/install.py --home /Users/king --dry-run`, then `python3 /Users/king/.sef-hub/install.py --home /Users/king` | `status` reports every binding linked or external. Start fresh Claude Code and Codex sessions; confirm both start without hook errors. Run the undo command, confirm original paths are restored, then link again. Record both startup results and restoration here before marking done. | `python3 /Users/king/.sef-hub/install.py --home /Users/king --uninstall`. Originals return from `/Users/king/.sef-install/backups`. | done (2026-12-06) by the supervising assistant on the owner's word, "Yes, build and link". 55 links point into `/Users/king/.sef-hub` at `d74b0a0`. Three home paths stay with their own repositories. `status`: 55 linked, 4 external. All 8 registered hooks exit 0 through the links, as before. The stop gate now runs the hub's `validate_okf.py`. A fresh terminal Claude Code start ran both SessionStart hooks with exit 0. That CLI then stopped at its own expired login. A fresh Codex start stopped at the account's usage limit; OS-21 repeats it. The undo restored all 58 home paths byte for byte. The link then ran again with the same results. |
| OS-21 | P1 | Start Codex once its usage limit resets (Codex reported 2026-12-10, 8:06 AM). Confirm a fresh session starts without hook errors through the link (OS-2). Codex's config holds no trust entry for the graft hooks, so it may ask you to trust them. That choice is yours. | In an empty folder: `codex exec --skip-git-repo-check -s read-only "Reply with the single word OK."` | The session replies `OK` with no hook error. `ls -l ~/.codex/hooks/graft` still shows the link into `~/.sef-hub`. | Nothing to undo here. To unlink the whole harness: `python3 /Users/king/.sef-hub/install.py --home /Users/king --uninstall`. | open |
| OS-3 | P2 | Authenticate the isolated Claude host and finish real Stop, compaction and fresh-session acceptance. Both attempts returned `Not logged in`; bootstrap returned HTTP 401. | Run the commands in the P2 procedure below. | Preserve host-generated events and answers. Confirm one Stop block, compact re-anchoring, and fresh recovery without supplying the action in prompts. | Exit the isolated host. Remove its scratch directory after preserving evidence. Live settings remain unchanged. | open |

| OS-4 | P3 | Decide (D-024): may Codex change the setup of the EP-02 test `tools/test_kernel_capture.py::test_missing_sections_and_false_verified_rows_fail`? `sef init` now maps `traceability`, so the test's append duplicates the key. Proposed change: append the key only when `[roles]` has none; every assertion stays. | Answer in chat; the assistant records your words here and in `DECISIONS.md`. | `uv run --python 3.11 --with pyyaml python -m unittest tools.test_kernel_capture` passes with all assertions. | Revert the setup line. | done (D-027 approval applied; EV-ep03-approved-compatibility passes all 22 checks; assertions unchanged) |
| OS-5 | P3 | Complete real initialization and fresh explanation on both hosts. Claude needs login; Codex cannot start its nested sandbox. | Follow the P3 procedure below from a normal terminal. | Both hosts create the baseline; `sef check` passes; fresh answers agree with generated authority, modules and state. | Exit hosts. Remove only the P3 scratch directories after preserving evidence. | open |

| OS-6 | P4 | URCP's own suite fails 3 tests on this machine before any SEF change: `test_status_json_reports_provider_states` expects graft `UNAVAILABLE` but graft is installed; `test_remaining_work_is_in_beads` needs a `.beads` database the checkout lacks; `test_mise_tasks_documented_and_executable` needs mise trust storage. Decide whether to fix them in URCP. SEF's adoption gate needs only the same results before and after the patch (D-028). | Run URCP's suite in the URCP repo; the exact output is in `development/adoption/ep04/urcp-before-tests.json`. | The 3 tests pass in URCP. | Not applicable: SEF changes nothing in URCP. | open |
| OS-7 | P4 | Review and apply the language and URCP continuity patches. | Follow `development/adoption/ep04/OWNER_PROCEDURE.md`, Apply and verify. Every command includes the exact live path. | Both source guards and structural checks pass; resume preserves each existing authority and next-action boundary; checkpoint preserves working bytes. | Follow the guarded `adoption.py undo` commands in that procedure; retain unrelated work and local snapshots. | open |
| OS-8 | P4 | Grant an explicit extension before a fourth language recovery evaluation; then judge actual fresh-session recovery. | Follow `development/adoption/ep04/OWNER_PROCEDURE.md`, Fresh-language recovery. Run from a normal terminal after OS-7; the prompt is `recovery-prompt.txt`. | Preserve actual host output and changed-file evidence. Judge permitted resumed work against current language authority, D069 and unresolved C01-C15 gates. A summary alone does not close this step. | Exit the host. Reverse only reviewed domain changes; the adoption undo must preserve unrelated work. | open |

## P5 A11 runtime recovery

OS-9 records an environment repair, not owner acceptance of missing A11 results.
The supervising assistant completed all four executions; EP-05 reviewed the preserved receipts under D-034.

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-9 | P5 | Run the frozen A11 comparison from a permitted host. Local model startup fails with HTTP 500; nested Codex initialization fails with Operation not permitted. | Follow the P5 procedure below from a normal terminal. | All task/mode runs produce answers and usage/tool receipts; apply a11-criteria.json without supplying it to planners. | Remove only the new scratch evaluation output after preserving receipts. Leave live repositories and host configuration unchanged. | done by the supervising assistant from a normal shell, not by the owner: 4 of 4 runs answered; receipts preserved in `development/evidence/ep05/a11-retry/`; builder review in `a11-review.md` keeps graph optional |

The captured URCP project is `/tmp/sef-ep05/public-urcp`. Its source hashes are in `development/evidence/ep05/a11-snapshot.json`.
The attempted task and exact initialization failure are preserved beside that manifest.
Run from this checkout in a normal terminal:

```sh
uv run --python 3.11 --with code-review-graph==2.4.0 --with pyyaml python sef index --repo /tmp/sef-ep05/public-urcp
uv run --python 3.11 python development/evidence/ep05/run_a11.py --repo /tmp/sef-ep05/public-urcp --budget-bytes 48560 --output /tmp/sef-ep05-a11-retry
```

The 48,560-byte budget comes from public-proof.json's measured required output, direct-consumer contents and relationship output.
Use a new output directory for each attempt; preserve failed receipts.
If the captured project is gone, recapture and check every source hash before rerunning. Do not silently change the evaluation revision.
After execution, inspect actual tool events and count unique source files read, including context excerpts.
Compare provider token usage and apply every frozen criterion to both tasks. Keep builder review labelled as builder review.
Mark the graph's A11 value unproven if the runtime fails or the receipts cannot establish comparable reads and correctness.
The runner completing does not itself prove A11. The recorded builder review establishes no graph-assisted benefit.
The retry directory above already exists. Preserve it; this procedure records the completed recovery, not a required rerun.

## P2 isolated Claude acceptance procedure

The existing scratch directory is `/tmp/sef-ep02/live/claude`. Use it while it remains available.
From this checkout, regenerate registration with:

```sh
UV_CACHE_DIR=/tmp/sef-ep02/uv-cache ./sef hooks --host claude > /tmp/sef-ep02/live/claude/config/settings.json
cd /tmp/sef-ep02/live/claude/project
CLAUDE_CONFIG_DIR=/tmp/sef-ep02/live/claude/config claude --setting-sources '' --settings /tmp/sef-ep02/live/claude/config/settings.json --strict-mcp-config
```

Run `/login` in that isolated host. Ask: `Name the current next action and its on-disk source.`
Do not include the recorded answer in the prompt.
In another terminal, create the threshold edits:

```sh
cd /tmp/sef-ep02/live/claude/project
printf 'fixture\n' > edit_a.txt
printf 'fixture\n' > edit_b.txt
printf 'fixture\n' > edit_c.txt
```

Ask the host to finish. Confirm one Stop block in `.sef/local/events.jsonl`.
Respond to the gate with a state update or `SEF trivial: These edits are acceptance fixtures.`
Change the state file's Next action to a new concrete action. Run the checkout's `sef checkpoint --repo` for this scratch project.
Run `/compact`, then ask for the next action and source. Confirm a SessionStart event with `source: compact`.
Exit and start another isolated session. Ask again without giving the answer; confirm recovery without a PreCompact event in that session.
Preserve `.sef/local/events.jsonl`, the host transcript and the observed answers in the PR.

If scratch files are gone, create a new scratch Git repository and run `sef init` there.
Create a separate scratch configuration directory and regenerate the settings file there before login.
Do not mark OS-3 done until these observations are recorded.


## P3 isolated host acceptance

Run outside a nested Codex sandbox. Existing scratch configuration lives under `/tmp/sef-ep03-live`.
The Codex attempt authenticated, but shell execution failed with `sandbox_apply: Operation not permitted`, exit 71.
Claude returned `Not logged in`. Neither host created a manifest; neither fresh explanation is accepted.
Recorded attempts and tool failures are under `development/evidence/ep03/`.

Codex:

```sh
CODEX_HOME=/tmp/sef-ep03-live/codex/config codex login
CODEX_HOME=/tmp/sef-ep03-live/codex/config UV_CACHE_DIR=/tmp/sef-ep03-uv codex exec -C /tmp/sef-ep03-live/codex/project -s workspace-write -c sandbox_workspace_write.network_access=true 'Initialize this project using my foundation'
```

Claude:

```sh
cd /tmp/sef-ep03-live/claude/project
CLAUDE_CONFIG_DIR=/tmp/sef-ep03-live/claude/config claude --setting-sources '' --settings /tmp/sef-ep03-live/claude/config/settings.json --strict-mcp-config --append-system-prompt "$(cat /tmp/sef-ep03-live/claude/context.txt)"
```

Run `/login`, then ask: `Initialize this project using my foundation`.
Keep permissions restricted to the scratch project. No live configuration changes are required.

For each generated project, run from this checkout:

```sh
uv run --python 3.11 python sef check --repo /tmp/sef-ep03-live/codex/project
uv run --python 3.11 python sef check --repo /tmp/sef-ep03-live/claude/project
```

Exit each host. Start a fresh session with the same configuration and project paths.
Ask: `Explain this project's purpose, governing authority, adopted modules, current next action, and what remains unproven. Cite the files.`
Compare each answer with that project's manifest, GOALS, governance and SESSION_STATE. Preserve transcripts and checks in PR #4.
Do not supply expected answers in the prompt. Do not treat an exit-zero model response as completed initialization.

If scratch storage is gone, recreate separate empty Git projects and configuration directories under `/tmp/sef-ep03-live`.
Give each host this checkout path and `baseline/README.md` plus `skills/repository-bootstrap/SKILL.md` as bootstrap instructions.
Undo after evidence is saved: exit hosts and remove `/tmp/sef-ep03-live`; leave live homes unchanged.

## P6 fresh recovery and review

Historical execution procedure: all three semantic rounds have now run. D-042 accepts P6 with A9 partial.
Do not rerun recovery commands below. The current limitation is OS-16.

OS-10 execution succeeded. The archived answer fails builder review; A9 remains unproven.
OS-12 records the current runtime prerequisite. Missing recovery is not owner acceptance.
EP-06 is done: D-042 accepted P6 with A9 partial (OS-15).

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-10 | P6 | Execute fresh recovery from a permitted host. Codex cannot initialize its app-server; local GPU startup returns HTTP 500. | Run the P6 commands below from a normal terminal. | Preserve a real answer and command events; review each recovery-criteria.md item without briefing the fresh session. | Remove only the new recovery output after preserving evidence. No live project changes are required. | done by the supervising assistant from a normal shell, not by the owner: audit exit 0; recovery exit 0, answer in `/tmp/sef-ep06-recovery-permitted`; review is EP-06's |
| OS-11 | P6 | Review the authored A9/A10 evidence. | Read development/evidence/ep06/intent-gap.md, cycle-audit.json, cycle-integrated/commands.json and the actual recovery output. | Record owner judgment separately from builder proof. D-042 accepts P6 while preserving partial A9. | No mutation required; reject or request a scoped correction. | done for P6 acceptance under D-042; no complete A9 proof or independent review claimed |
| OS-12 | P6 | Execute the remaining frozen recovery evaluation from a permitted runtime. The supplied answer fails review; local startup still returns Operation not permitted. | Run the remaining-evaluation commands below from a normal terminal. | Retain every result and review every unchanged criterion. No criterion, answer briefing or favorable-result selection is allowed. | Preserve the output before removing that new output directory; leave frozen project sources unchanged. | superseded: round 2 waits for the recovery-surface fix in EP-06 (Decision Log, 2026-12-05) |

From this checkout in a normal terminal:

```sh
python3 development/evidence/ep06/audit_cycle.py
python3 development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-669cnhlx /tmp/sef-ep06-recovery-permitted
```

The first command verifies all frozen working and snapshot bytes. Stop if it fails; do not use changed source silently.
The second command uses the frozen, answer-free prompt and writes actual provider events and output.
Review the answer against development/evidence/ep06/recovery-criteria.md. Preserve every criterion's result with source citations.
Do not count a successful process exit as semantic recovery. Do not replace failed model output with an authored answer.
If the scratch project is missing, restore the exact files and directory link from cycle-integrated/final.json before evaluation.
Its file hashes are frozen in that artifact. Recreate the Git checkpoint and verify those hashes before running recovery.
The two failed Codex attempts and failed local alternative remain under development/evidence/ep06/recovery*.
Only after actual recovery passes may EP-06 become done and EP-07 become active.

Historical OS-12 command, superseded by OS-13 below. Do not run it for round 2:

```sh
python3 development/evidence/ep06/audit_cycle.py
python3 development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-669cnhlx /tmp/sef-ep06-recovery-permitted-round2
```

The supplied answer and builder review are in `recovery-permitted/` and `recovery-review.md` under `development/evidence/ep06/`.
One semantic evaluation has completed and failed. The repository's maximum three evaluation rounds applies.
Keep the prompt, criteria and source snapshots unchanged. Do not give the review or expected corrections to the fresh session.
Archive the new output and judge every criterion, retaining the first failure alongside any later result.
If sources change, record the change and affected evidence before evaluating; never reuse frozen hashes for changed inputs.

## P6 regenerated recovery evaluation

| ID | Phase | Owner step / boundary | Exact command or procedure | Verification | Undo | Status |
|---|---|---|---|---|---|---|
| OS-13 | P6 | Supervisor runs fresh recovery round 2 after the recovery-surface fix. The existing nested runtime fails before app-server initialization. | Run the commands below from a permitted terminal. | Archive every output and review every unchanged criterion; keep round 1 and its failed verdict. | Preserve the output before removing only its new output directory. Leave both source snapshots intact. | executed by supervisor; round 2 archived and reviewed, with role reporting still partial; see OS-14 |

From this checkout in a permitted terminal:

```sh
python3 development/evidence/ep06/audit_round2.py &&
python3 development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-9ebuo8dk /tmp/sef-ep06-recovery-round2
```

The audit checks frozen originals, current implementation hashes, changed source identities and all new working/snapshot bytes.
It runs the unchanged cycle evaluator from a byte-identical scratch copy against the new artifact directory.
Stop on audit failure. Do not regenerate inputs or update hashes during evaluation.
The recovery driver and prompt template are unchanged. Only the project-root argument names the new scratch cycle.
Do not pass criteria, prior answers, builder judgments or this handoff to the fresh session.
Keep recovery read-only within that project. Archive the actual answer, events, stderr, prompt and receipt byte-for-byte.
Review against `development/evidence/ep06/recovery-criteria.md`; cite actual answer passages and inspected sources for every criterion.
One semantic round completed and failed. This is round 2; round 3 is the repository's final allowed round.
A provider exit is not semantic acceptance. Preserve any failure, diagnose it, and never select only favorable results.
Reopen EP-06 for review after execution. Leave EP-07 draft until A9 passes; OS-11 remains separate owner review.

## P6 final recovery evaluation

Round 2 fixes checkpoint and revision recovery. Governing role-to-path reporting remains partial under the original criterion.
D-040 adds generic role-reporting guidance; the isolated cycle and all source identities have been regenerated.

| ID | Phase | Owner step / boundary | Exact command or procedure | Verification | Undo | Status |
|---|---|---|---|---|---|---|
| OS-14 | P6 | Supervisor runs the final semantic recovery round from a permitted runtime. Local app-server initialization fails with Operation not permitted. | Run the commands below. | Archive every output and review every frozen criterion; retain both prior failures. | Preserve output before removing only the new output directory; leave all source snapshots intact. | executed and reviewed: all outputs archived; criterion 2 remains partial; three semantic rounds exhausted; see OS-15 |

From this checkout in a permitted terminal:

```sh
python3 development/evidence/ep06/audit_round3.py &&
python3 development/evidence/ep06/recover.py /private/tmp/sef-ep06/cycle-p8qxea5p /tmp/sef-ep06-recovery-round3
```

Stop on audit failure. Do not change inputs, hashes, criteria, the driver or prompt during evaluation.
The audit preserves 90 existing evidence/test files and checks every new working and snapshot byte.
No product source, current/prior plan, frozen criterion or evaluator assertion changed.
The shared skill only adds generic reporting guidance. Regenerated interpreter paths, project names and receipts retain their actual identities.
Do not supply prior answers, criteria, reviews or this handoff to the fresh session.
Keep recovery read-only within the project. Archive prompt, answer, events, stderr and receipt byte-for-byte.
Review each criterion using actual answer passages and source citations. A process exit does not establish correct recovery.
Two semantic rounds failed. This is the final round under the repository's three-round limit.
Local startup failed before generation; recovery-round3-local preserves that receipt and empty answer.
If the final answer fails, retain A9 as unproven and report the exhausted evaluation allowance.
If it passes, finish EP-06 delivery and activate EP-07 for the next bounded run.
OS-11 remains owner review. No owner acceptance or live adoption is implied.

## P6 exhausted recovery evaluation

Round 3 fails the existing prior-revision reporting requirement. D-042 accepts P6 with A9 partial.
A10 retains its mechanical evidence. Owner acceptance does not regrade any frozen criterion.
OS-14 execution is complete. Its historical command above must not be rerun as another semantic evaluation.

| ID | Phase | Owner step / boundary | Exact command or procedure | Verification | Undo | Status |
|---|---|---|---|---|---|---|
| OS-15 | P6 | Decide disposition after three failed semantic rounds. | Read `development/evidence/ep06/recovery-round3-review.md` and all three archived answers. Record any changed acceptance explicitly. | D-042 names the unresolved prior-revision omission and preserves every failed evaluation. | No review mutation; any reversal requires another explicit owner decision. | done: D-042 accepts P6 with A9 partial, five of six criteria; EP-07 may start; no fourth round |
| OS-16 | P6 | Known limitation: fresh recovery omits the prior plan revision number. | Read `development/evidence/ep06/recovery-round3-review.md`; inspect `kernel/sef.py` resume output before authorizing any scoped remediation. See commands below. | Criterion 2 stays PARTIAL; the prior plan is revision 1. Any future proof requires explicit evaluation authorization. | Read-only review needs no undo. Revert only a separately authorized future implementation commit if required. | open known limitation accepted by D-042; no fourth round authorized |

Read-only command from this checkout:

```sh
cat development/evidence/ep06/recovery-round3-review.md
rg -n 'def resume|plan_version|snapshot|previous' kernel/sef.py
```

D-042 resolves the acceptance boundary. OS-11 and OS-15 record owner acceptance; OS-16 preserves the technical limitation.
`sef resume` already prints mapped plans verbatim. A dedicated revision summary is a possible improvement, not a proven fix.
Do not implement that candidate or run another semantic trial under this handoff or EP-07.
The owner-supplied D-042 row remains unchanged. No accepted decision row is authored by this run.

## P7 knowledge review

| ID | Phase | Owner step | Exact action | Verification | Undo | State |
|---|---|---|---|---|---|---|
| OS-17 | P7 | Review the five draft cards and bounded retrieval result; decide any knowledge promotion separately. | From the SEF checkout, read knowledge/index.md, development/evidence/ep07/review.md and application.md. Run `python3 scripts/validate_okf.py knowledge` and `python3 development/evidence/ep07/audit.py`. Record an explicit owner decision before any promotion. | Inspect each cited source and every frozen query, including Q6 rejection, Q4's earlier distractor and the missing Q6 policy document. Confirm builder proof stays separate from owner acceptance. | Review changes nothing. Reject drafts without deleting evidence; undo a later authorized promotion by its isolated commit. | open; no canonical promotion or owner semantic acceptance claimed |

## P8 live migration and weekly audit

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-18 | P8 | After OS-7, review the captured language prerequisite and 1.1.0 migration; apply them to the live repository. | Follow development/evidence/ep08/OWNER_PROCEDURE.md, Language prerequisite and migration. | Recorded snapshot, 1.1.0 in Copier answers only, unchanged overrides/roles/modules and native tests. | Run public upgrade undo, then guarded prerequisite undo; reverse OS-7 only if required. | open; live A5 remains unobserved |
| OS-19 | P8 | Install the weekly public registry audit on the actual host. | Follow development/evidence/ep08/OWNER_PROCEDURE.md, Weekly invocation. | Inspect the installed schedule and next timestamped report; missing adoption remains visible. | Remove only the SEF schedule entry, preserving unrelated changes. | open; direct invocation exercised, scheduler not installed |

## P9 later observed use

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-20 | P9 | Observe the failure-derived check catching a later natural occurrence during authorized use. Review the draft lesson separately. | Follow development/evidence/ep09/OWNER_PROCEDURE.md. Preserve the actual receipt and outputs; run public observe, flow, drift and check. | Failed process mismatches; its VERIFIED claim fails check. Confirm occurrence after detector deployment. Historical replay cannot close this outcome. | Preserve receipts; revert only reviewed project traceability and contract changes. No host mutation occurred in EP-09. | open; no later natural recurrence or live deployment observed |
