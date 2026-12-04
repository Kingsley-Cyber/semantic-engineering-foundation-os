---
id: S3
kind: assistant-analysis
captured: 2026-12-04
origin: "Claude Code (Opus 5.5) reply: diagnosis from files read on this machine plus a proposed design. Proposal, not decision."
transcript: claude-code session 6cae4309-9fbf-4a89-870e-004561cbb9b4
body_sha256: 090dda8b7bc10ed620bf1798c575b12b4521b88701277b00fdf27ec9ce40aaf3
status: verbatim (do not edit; correct by adding a new source)
---

<!-- BEGIN VERBATIM BODY -->
No problem. I had started building but stopped before writing anything, so nothing on disk changed. Your diagnosis is right, and the files show it.

## Why your work gets lost at compaction

Compaction itself isn't the problem. The problem is that the state often isn't saved to disk *before* compaction, and nothing reads it back *after*. Here is what I found on your machine:

1. **Your hooks remind but never require anything.** `stop_gate.py` only nudges about `.claude/logs`. Nothing checks that the repo's state file was updated after real changes. No hook runs at `PreCompact`. So when compaction hits, the only record is whatever the agent chose to write.
2. **Every repo names its state file differently, so no hook can find it.**
   - `language/` uses `context/SESSION_STATE.md`.
   - URCP uses `LIVE-IMPLEMENTATION.md` and Beads.
   - CPCS uses its own work log.
   - polymath uses `CONTINUITY-REPORT`.
   
   `language/AUTO_COMPACT.md` admits this itself: "The actual compaction integration remains unverified." It is a contract that nothing triggers.
3. **Repo knowledge lives in global skills instead of the repo.** For example, `polymath-bootstrap` is 597 lines of one repo's playbook. When an agent starts in that repo, it only gets this if the skill happens to trigger.
4. **Your harness itself isn't under version control.**
   - `~/.claude/skills` and `~/.claude` are not git repos.
   - claude-kr-kit exists only as `~/Downloads/claude-kr-kit.zip`.
   - `CLAUDE.md` has 11 `.bak` copies.
   
   So the harness drifts, and you can't rebuild it on another machine.
5. **You have four partial harnesses that don't know about each other:** URCP (`harness`, idle since Oct 8), claude-kr-kit, the `language/` contracts, and CPCS repo_control.

## Your skill OS idea: yes, with one split

Build one **private** GitHub repo as the single source for everything. Inside it, keep two layers apart. This is the same "two harnesses" point from your paste:

| Layer | What it holds | Size | Format |
|---|---|---|---|
| **Kernel** (always on) | Hooks plus one small CLI: `preflight`, `init`, `checkpoint`, `check` | Small, fast, no LLM | Plain Markdown + JSON |
| **Library** (loaded on demand) | Skills, concept cards, architecture patterns, reference code, lessons | Grows over time | **OKF v0.3**, with your existing `validate_okf.py` |

So to your "OKF or something?" question: OKF belongs in the library, not the kernel. The kernel should stay simple code (code owns mechanics). The meaning lives in the library.

```
skill-os/                     (private)
├── kernel/
│   ├── hooks/                session_start · pre_compact · stop · user_prompt
│   ├── bin/devharness        preflight | init | checkpoint | check | snapshot
│   └── install.py            symlinks into ~/.claude and ~/.codex (mac/linux/win)
├── global/                   CLAUDE.md + AGENTS.md (versioned; no more .bak files)
├── skills/                   all skills, moved here
├── agents/                   builder, verifier, kr-librarian…
├── knowledge/                OKF bundle
│   ├── concepts/             harness engineering, ExecPlan, traceability…
│   ├── patterns/             architecture you reuse
│   ├── lessons/              failure → fix, promoted from repos
│   └── references/           OpenAI harness post, Anthropic long-running agents…
├── templates/repo/           what `devharness init` puts in a project
└── registry.yaml             which repos use it and their last check
```

**Every repo gets the same five roles**, mapped to files by `.harness/config.json`:

| Role | File |
|---|---|
| authority | goals |
| state | `STATE.md`, which holds the next action |
| plan | ExecPlan |
| decisions | decision log |
| traceability + evidence | requirement → files → proof → status |

`language/` keeps `context/SESSION_STATE.md`. The config just points to it, so nothing gets renamed.

## How it would survive compaction

| Hook | What it does |
|---|---|
| **Stop** | If 3+ files changed since `STATE.md` was last written, it stops the agent once and says "update state, or say why it's trivial." This is the key piece: state is on disk before any compaction. |
| **PreCompact** | Saves a mechanical record: HEAD, dirty files, your last few prompts, and a git snapshot ref (`refs/harness/…`). The snapshot is not a branch commit. |
| **SessionStart** (startup/resume/compact) | Injects the next action, how stale the state is, and pointers, so the agent re-anchors without you. |
| **UserPromptSubmit** | Adds a one-line nudge when the state file is behind. |

Codex 0.157 lists the same hook events (including `PreCompact` and `stop_hook_active`), so one set of scripts could serve both. I only saw this in the binary's strings; I haven't tested it.

## Fixing "built badly, not updated, disorganized"

- **`devharness check`:** a strict check that required sections exist, traceability rows point at real files, and VERIFIED rows have evidence.
- **Weekly `audit --all`** over `registry.yaml:` lists repos whose state is stale. That catches "not updated" without you remembering.
- **Lessons flow upward:** a repo's `FAILURES.md` feeds `knowledge/lessons/`. A failure that keeps coming back becomes a kernel check. That's how the OS gets better over time.

## What I would not do

- **Revive URCP as the kernel.** It runs, but it's heavy (Beads, control maps), and its own release gates 8–9 ("does it actually help a model?") are still open. Take its ideas and keep it as an optional adapter.
- **Keep repo playbooks in global skills.** Move the repo-specific part into that repo's `AGENTS.md`, and keep the skill as a short pointer.
- **Write one giant AGENTS.md.**

## Build order (smallest proof first)

1. **Put the harness under git.** Move skills, agents, hooks, scripts and both global instruction files into `skill-os`, then symlink them back. Behavior doesn't change. Proof: sessions start normally, and `git log` tracks your harness.
2. **Kernel v0.** Proof on a scratch repo:
   - 4 edits make the Stop hook fire.
   - `/compact` brings back the next action.
   - A fresh session with no chat resumes correctly.
3. **Adopt it in `language/`** (mapped, no renames) plus one other repo.
4. **Knowledge layer.** Start with 5–10 OKF concept cards, and link skills to them.
5. **Weekly audit.**

Steps 1–2 fit in about one session.

**Defaults I'd use unless you say otherwise:**
- Repo name: `skill-os`
- Visibility: private
- Install method: symlinks
- Per-repo folder: `docs/harness/`
- Snapshot refs: on

**Confidence:**
- Diagnosis: **high**. Each cause above comes from files I read this turn.
- That the Stop hook plus SessionStart fixes compaction loss: **medium**. It's untested, and step 2 is where we'd prove or disprove it.

<!-- END VERBATIM BODY -->
