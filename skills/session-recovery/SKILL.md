---
name: session-recovery
description: "Recover authorized work from mapped project records after a fresh session or compaction."
---

# Session recovery

Start with the project's `sef resume` command from AGENTS.md, then read foundation.toml's role mappings.
Read mapped authority, state, active plan, decisions and relevant acceptance records.
Name the governing roles and their mapped paths in the recovery report.
Explain which records authorize work and which only record observations.
Read the plan's reconciliation checkpoint and preserved prior revisions in the mapped change records.
Confirm the repository revision, current worktree, source versions and evidence for the next action.
SEF stores recovery commits under `refs/sef/snapshots/` without moving HEAD or the index.
An unborn HEAD does not mean recovery commits are absent. Inspect the snapshot ref reported by resume.
If resume is unavailable, run `git for-each-ref --sort=-refname refs/sef/snapshots/` before reporting missing recovery anchors.
Compare snapshot sources with current files before treating that snapshot as evidence for current work.
Preserve owner changes, rationale, assumptions, failed results and unresolved obligations.
A compacted completion claim without evidence remains UNVERIFIED. Missing approvals remain missing.
Resume the last authorized incomplete action. Do not repeat irreversible actions without checking their actual outcome.
At material boundaries update the mapped state and run sef checkpoint. Recovery must not depend on PreCompact running.
