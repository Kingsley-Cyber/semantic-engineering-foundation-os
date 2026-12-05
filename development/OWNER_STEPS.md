# Owner steps

Steps only the owner can do. They never stop the build (D-026): Codex writes each one here, finishes the rest of
its ExecPlan, and starts the next one. The owner does them in any order, at any time.

Rules for Codex: one row per step; give exact commands, how to verify, and how to undo. Never do a step from this
file yourself. Mark a row `done` only when the owner's result is on disk or in the PR.

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-1 | P0, P1 | Merge the PR stack in order (D-016). `owner-acceptance` fails until merge by design: it flags D-022, D-024 and later accepted rows. | Merge PR #1, then PR #2, then each later `codex/EP-*` PR, oldest first. | `git log origin/main` shows each ExecPlan's commits. | Revert the merge commit on GitHub. | open |
| OS-2 | P1 | Link the 56 inventoried host paths into this checkout. The installer backs up existing files, directories and links. Copied hook paths contain the recorded portability adaptations. | From `/Users/king/Documents/semantic-engineering-foundation-os`: `python3 install.py --home /Users/king --dry-run`, then `python3 install.py --home /Users/king` | Start fresh Claude Code and Codex sessions; confirm both start without hook errors. Run the undo command and confirm original paths are restored. Record both startup results and restoration here or in PR #2 before marking done. | From the same checkout: `python3 install.py --home /Users/king --uninstall`. Originals return from `/Users/king/.sef-install/backups`. | open |
| OS-3 | P2 | Authenticate the isolated Claude host and finish real Stop, compaction and fresh-session acceptance. Both attempts returned `Not logged in`; bootstrap returned HTTP 401. | Run the commands in the P2 procedure below. | Preserve host-generated events and answers. Confirm one Stop block, compact re-anchoring, and fresh recovery without supplying the action in prompts. | Exit the isolated host. Remove its scratch directory after preserving evidence. Live settings remain unchanged. | open |

## P2 isolated Claude acceptance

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
| OS-4 | P3 | Decide (D-024): may Codex change the setup of the EP-02 test `tools/test_kernel_capture.py::test_missing_sections_and_false_verified_rows_fail`? `sef init` now maps `traceability`, so the test's append duplicates the key. Proposed change: append the key only when `[roles]` has none; every assertion stays. | Answer in chat; the assistant records your words here and in `DECISIONS.md`. | `uv run --python 3.11 --with pyyaml python -m unittest tools.test_kernel_capture` passes with all assertions. | Revert the setup line. | open |
