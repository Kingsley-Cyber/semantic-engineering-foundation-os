---
x-documents: [W-adopt, C-kernel, K-foundation]
---
# Live adoption and recovery

Live adoption and useful fresh-language recovery remain unproven. These procedures belong to the owner under D-026.
Run commands from a normal terminal. Do not launch a second SEF build runner.

## Apply and verify

From `/Users/king/Documents/semantic-engineering-foundation-os`, inspect `language.patch` and `urcp.patch`.
Each changes only AGENTS.md, .gitignore, foundation.toml and the existing mapped state document.
The manifests capture uncommitted files as well as tracked content. Language has no HEAD.
The source guard checks every captured file before applying. It refuses source drift rather than overwriting it.

```sh
python3 development/adoption/ep04/adoption.py check language --repo /Users/king/Documents/ChatGPT/language
python3 development/adoption/ep04/adoption.py apply language --repo /Users/king/Documents/ChatGPT/language
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.11 python sef check --repo /Users/king/Documents/ChatGPT/language
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.11 python sef resume --repo /Users/king/Documents/ChatGPT/language
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.11 python sef checkpoint --repo /Users/king/Documents/ChatGPT/language

python3 development/adoption/ep04/adoption.py check urcp --repo /Users/king/Documents/universal-repository-control-plane
python3 development/adoption/ep04/adoption.py apply urcp --repo /Users/king/Documents/universal-repository-control-plane
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.12 python sef check --repo /Users/king/Documents/universal-repository-control-plane
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.12 python sef resume --repo /Users/king/Documents/universal-repository-control-plane
UV_CACHE_DIR=/tmp/sef-ep04-uv uv run --no-project --python 3.12 python sef checkpoint --repo /Users/king/Documents/universal-repository-control-plane
```

A successful structural check does not prove useful recovery or product acceptance.
Confirm language recovery preserves D069's removal, candidate admission boundaries and every unresolved C01-C15 criterion.
Confirm URCP routes to its existing harness and reports missing task authority without inventing a task.
Native suite receipts retain URCP's environment failures under OS-6. Do not hide providers or change assertions.
If source drift blocks application, request a new captured patch; do not bypass the guard.

## Fresh-language recovery

Language's `context/SESSION_STATE.md` forbids a fourth evaluation without an explicit owner extension.
The owner must grant that extension before running this procedure. The SEF build authorization does not grant it.
The previous phase also recorded Claude login failure and Codex nested-sandbox exit 71.
Those failures remain evidence; this phase does not repeat exhausted host attempts.

After the extension and live patch application, start a fresh Codex execution from a normal terminal:

```sh
cd /Users/king/Documents/semantic-engineering-foundation-os
codex --version > /tmp/sef-ep04-recovery-version.txt
codex exec -C /Users/king/Documents/ChatGPT/language -s workspace-write -c sandbox_workspace_write.network_access=true --json -o /tmp/sef-ep04-recovery-answer.txt - < development/adoption/ep04/recovery-prompt.txt > /tmp/sef-ep04-recovery-events.jsonl 2> /tmp/sef-ep04-recovery-errors.txt
```

The prompt contains no expected next action and supplies no prior conversation.
Record the actual command, effective host configuration, version, outputs, exit and changed-file hashes.
Never copy credentials into evidence. Authentication, if needed, remains an owner action in the normal host.
Compare the answer and any actual work against the governing files, D069 and the unchanged acceptance criteria.
Judge whether another LLM resumed permitted work, not merely whether it produced a plausible summary.
If no work is authorized, preserve that finding as a gap. Do not mark live recovery successful.
Attach the reviewed receipts to PR #5 before closing OS-8.

## Undo

Run from the SEF checkout:

```sh
python3 development/adoption/ep04/adoption.py undo language --repo /Users/king/Documents/ChatGPT/language
python3 development/adoption/ep04/adoption.py undo urcp --repo /Users/king/Documents/universal-repository-control-plane
```

Undo restores the original affected bytes and removes foundation.toml. It preserves unrelated work.
It refuses if an affected file changed after adoption. Review that work before deciding how to reverse manually.
Local `.sef/local` captures and `refs/sef/snapshots/` remain as recovery data; undo does not delete them.
Fresh-session domain changes require their own reviewed reversal. The adoption undo must not erase them.
