# Owner steps

Steps only the owner can do. They never stop the build (D-026): Codex writes each one here, finishes the rest of
its ExecPlan, and starts the next one. The owner does them in any order, at any time.

Rules for Codex: one row per step; give exact commands, how to verify, and how to undo. Never do a step from this
file yourself. Mark a row `done` only when the owner's result is on disk or in the PR.

| # | Phase | Step | Commands | Verify | Undo | Status |
|---|---|---|---|---|---|---|
| OS-1 | P0, P1 | Merge the PR stack in order (D-016). `owner-acceptance` fails until merge by design: it flags D-022, D-024 and later accepted rows. | Merge PR #1, then PR #2, then each later `codex/EP-*` PR, oldest first. | `git log origin/main` shows each ExecPlan's commits. | Revert the merge commit on GitHub. | open |
| OS-2 | P1 | Link the 56 inventoried host paths into this checkout. The installer backs up existing files, directories and links. Copied hook paths contain the recorded portability adaptations. | From `/Users/king/Documents/semantic-engineering-foundation-os`: `python3 install.py --home /Users/king --dry-run`, then `python3 install.py --home /Users/king` | Start fresh Claude Code and Codex sessions; confirm both start without hook errors. Run the undo command and confirm original paths are restored. Record both startup results and restoration here or in PR #2 before marking done. | From the same checkout: `python3 install.py --home /Users/king --uninstall`. Originals return from `/Users/king/.sef-install/backups`. | open |
