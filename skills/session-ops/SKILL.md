---
name: session-ops
description: Open, checkpoint, and close dated session logs; run start/end graph snapshots and README/tree updates. Use at session start, milestones, compaction risk, and session end.
---

# Session operations

## Open

```bash
python3 .claude/scripts/new_session.py --slug <short-name> --task "<user request>"
```

```powershell
python .claude\scripts\new_session.py --slug <short-name> --task "<user request>"
```

Creates `.claude/logs/YYYY-MM-DD/HHMM_<slug>.md` and prepends `.claude/sessions_index.md`.

Required fields: `session_id`, `started`, `ended`, `task`, `intent`, `gap_analysis`, `stack_decisions`, `external_repos`, `subagents`, `knowledge_updates`, `changes`, `verification`, `assumptions`, `open_items`.

`external_repos` entries must include `category: managerial | operational`.

## Start-of-session graph

```bash
# Optional, when installed:
graft build
graphify extract --code-only --no-cluster

# Always:
python3 .claude/scripts/snapshot_graph.py --phase start
```

If graft is missing, offer `npm install -g @nanonets/graft` then `graft init --agents claude` / `graft build`. If graphify is missing, skip it. The built-in snapshot always runs.

## Compaction survival

Whenever a milestone finishes, or before a long continuation that may compact context, flush into the open log:

- Active intent (current goal, not just the original prompt)
- Canonical paths touched (`knowledge/_canon/…`, schemas, SSOT rows)
- Open hypotheses (`assumed` / unresolved)

Do not leave this only in the conversation.

## End

```bash
python3 .claude/scripts/snapshot_graph.py --phase end --diff-against .claude/graph/start_<stamp>
python3 .claude/scripts/update_tree.py --root .
python3 .claude/scripts/validate_okf.py
python3 .claude/scripts/new_session.py --close .claude/logs/YYYY-MM-DD/HHMM_<slug>.md --verification "<commands and results>"
```

Also refresh `docs/INDEX.md`, `docs/SOURCE_OF_TRUTH.md`, and `knowledge/index.md` / `knowledge/log.md` when concepts or files changed. Never overwrite an old log; append a dated `Correction:` block if needed.

Keep the README skeleton live: Overview · Quickstart (Mac / Linux / Windows) · Architecture & Knowledge Graph · Repo Tree · Stack & ADRs · Workflows & OKF · Testing · Sources of Truth · Changelog.
