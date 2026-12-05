---
name: local-gpu-offload
description: Send routine, bulk or long-input model work to the user's free local GPU (aibox, RTX PRO 6000 96 GB; Qwen4 35B-A3B at about 230 tok/s, 262k context, vision) with the `offload` command, instead of spending paid tokens or a subagent on it. Use whenever you are about to summarize, classify, label or extract fields from several files or a long log/doc/transcript, draft boilerplate (fixtures, test data, docstrings, commit messages, changelogs), convert formats, describe screenshots or frames, write a small self-contained function or regex, or want a cheap second opinion. Same commands in Claude Code, Codex, Gemini CLI, OpenCode and Cursor.
---

# Local GPU offload

You are the orchestrator. The user owns a GPU server ("aibox") with strong open models that cost nothing per token.
Your job: hand it the model-shaped grunt work, keep the judgment, and check what comes back. Every token it
handles is a token of the user's paid plan saved.

## 1. Start

```bash
offload status        # once per session: up?, loaded models, where each kind of job goes
```

- Exit code 3 (not reachable): do not offload this session. Do the work yourself; tell the user once that
  `gpu tunnel on` (or `gpu wake`) brings it back.
- `offload models` lists every model with live state, speed, VRAM, context and role.

## 2. What to offload, what to keep

| Offload (local GPU) | Keep (you) |
|---|---|
| The same instruction over many files or items: summarize, classify, tag, triage, extract fields to JSON | Tool use, multi-step edits, anything that changes files or systems |
| Reading one big input you only need the gist or a few facts from: logs, specs, transcripts, dumps (up to about 240k tokens) | Architecture and design choices, trade-offs, the final answer to the user |
| Drafts you will check: test fixtures, sample data, docstrings, commit messages, changelog lines, README sections | Final review, security-sensitive code, anything costly to get subtly wrong and hard to check |
| Small self-contained code with a checkable result: a function, regex, jq/SQL query, a unit-test draft | Work that needs the repo-wide context you already hold |
| Describing screenshots, UI, diagrams, video frames; OCR | Deciding whether a local answer is right |
| Format conversion, exact copy, renaming lists, translation | Short one-off questions: answering yourself is cheaper than writing the call |
| A second opinion or a list of leads (suspect lines in a diff, possible causes) that you then verify | |

Rule: more than 5 files or items, or more than about 30k tokens of input, for the same reading or judgment →
`offload` first; do not read them all yourself. "Be accurate" is not a reason to skip it: offload, then check.
Rule of thumb below that size: offload when the input or output is bigger than the instruction (more than about 2k tokens, or
3+ similar items). The biggest saving is input: pass files by path (`-f`, `map`) and their content goes straight
to the GPU and never enters your context. Ask for short, structured output (`--json`) so reading it back is cheap.

## 3. Commands

```bash
offload ask "Summarize the failure and its first cause in 5 bullets." -f build.log            # file goes to the GPU, not to you
offload ask -k code "Python function slugify(s) with tests as asserts. Code only."
offload ask -k extract --json 'Return {"endpoints":[{"method","path","auth"}]}' -f src/api/routes.py
offload ask -k vision "What error does this dialog show? Quote it." --image shot.png
offload ask -k long "List every TODO with its file and line." -f a.py -f b.py -f c.py          # many files, one call
git diff | offload ask -k code "List up to 5 lines in this diff most likely to be bugs, with the reason."  # stdin

offload map -k extract --json 'Return {"purpose": one sentence, "risky": bool}' 'scripts/*.sh' -o /tmp/scan.jsonl
jq -c '{id, risky: .json.risky}' /tmp/scan.jsonl                                              # read back cheaply

offload batch items.jsonl -o out.jsonl   # one call per line: {"id":..,"prompt":..,"files":[..],"system":..}
offload stats                            # calls and tokens that ran locally (show the user the saving)
```

Options: `-k KIND` or `-m MODEL`, `--effort off|low|high|xhigh`, `--json` (validated, retried up to 2 times),
`--system TEXT|@file`, `--max-tokens N` (cut-off answers are retried with a bigger budget, never patched),
`-w N` workers. `map`/`batch` write one JSON line per item (`id`, `ok`, `content`, `json`, `error`), run on the
model's 4 parallel slots, and cache results on disk, so a rerun after a fix only redoes failed or changed items.
Answers go to stdout; one `[offload] model, seconds, tokens, tok/s` line goes to stderr.

## 4. Kinds (routing)

`offload` walks the kind's list best-first and takes the first model that is loaded or loads next to what is
loaded (no load wait when it is loaded; about 12-30 s when it must load). It never evicts another model unless you pass `--allow-evict` (do that only when the user says so: another session may be
using the loaded model).

| Kind | For | Default model | Thinking |
|---|---|---|---|
| `fast` | short answers, reformatting, drafts | qwen4-35b-a3b | off |
| `extract` | classify, label, fields to JSON, triage | qwen4-35b-a3b | low |
| `code` | small code, fixtures, review leads | qwen4-35b-a3b | low |
| `reason` | harder logic or math with a checkable answer | qwen4-35b-a3b | high |
| `long` | one input past 110k tokens (max about 240k) | qwen4-35b-a3b | off |
| `vision` | images, screenshots, frames | qwen4-35b-a3b | low |
| `second` | second opinion from another model family | qwen3.8-27b | low |
| `write` | longer prose drafts | qwen3.8-27b | off |

The full card (speeds, VRAM, which `reasoning_effort` values each model accepts) is in `models.json` next to
this file. `offload models` shows live state, and replaces card speeds with the median of real calls.

## 5. Check what comes back

- Local output is a draft with provenance `inferred`. It counts only after a check by code (run the test, parse
  it, count it, diff it, grep the inputs for the patterns that decide the answer) or by you (read 3 items and
  every item that looks unusual).
- Do not verify by re-reading every input yourself: that costs what offloading saved. Check the decisive facts
  with targeted commands, e.g. `grep -lE 'rm -rf|reboot|ufw|systemctl (enable|disable)' scripts/*.sh` against
  the items the model marked risky.
- Never tell the user a local model "verified" something. Say what ran locally and what you checked.
- If an item fails or looks wrong twice, do that item yourself instead of re-prompting a third time.
- Local models here are fast mid-size models: strong at reading, extracting, summarizing and small code; weaker
  than you at subtle multi-file reasoning and at knowing what matters. Several of them are uncensored (abliterated):
  fine for fiction and blunt critique; still apply your own judgment to what you pass on.

## 6. Etiquette and limits

- One long `map`/`batch` at a time; other sessions share the GPU. `-w` defaults to the model's slots (4), and
  `offload` lowers it so the requests in flight fit the shared context.
- Do not load the 90+ GB models (`qwen3.8-flash-next-basalt`, `nemotron-3.5-super-vl`) unless the user asks:
  they evict everything, ComfyUI included.
- Never print the API key. `offload` reads it from `~/.config/local-ai/key` (or `$LOCALAI_API_KEY`).
- For read-only lookups across a folder (find, list, count, quote), `gpu-agent -d <folder> "<task>"` runs a small
  agent on the local model with Read/Grep/Glob only. Check its answer like any worker's.

## 7. Harness notes

- **Codex**: the default sandbox blocks network, including localhost, so `offload` exits 3 inside it. Do not
  assume that; run `offload status` with a request to run outside the sandbox (escalated permissions), and ask the user
  to approve commands that start with `offload` for the session, so later calls run without a prompt. In
  `codex exec` (no approvals) offload works only if the user enabled network for the sandbox; else do the work.
- **Gemini CLI / Antigravity / OpenCode / Cursor**: run `offload` through the shell or terminal tool. Under a Gemini `--sandbox` (Docker)
  run, 127.0.0.1 is the container, so offload is unavailable there.
- **Windows**: run `python %USERPROFILE%\.local\bin\offload ...` if the `offload` shim is not on PATH.

Source of truth: `local-ai-stack/skills/local-gpu-offload/` (decision D50). Install or repair every harness with
`python3 skills/local-gpu-offload/install.py` from that repo.
