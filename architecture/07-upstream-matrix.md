---
type: Architecture
title: "Upstream tool integration matrix"
description: "Deliverable 10: each upstream tool's role, SEF's verdict, the version installed here, what was verified on 2026-12-04, and its boundary."
tags: [sef, architecture, upstream, tools]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S6
    title: "Upstream reuse proposal"
    url: ../sources/2026-12-04_S6_upstream-reuse-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
  - id: S9
    title: "Compose an agent control plane (external proposal)"
    url: ../sources/2026-12-04_S9_compose-agent-control-plane-proposal.md
x-deliverables: [D10]
x-documents: [RG-tools, RG-integrations, T-beads, T-dolt, T-symphony, T-gh-aw, T-qmd, T-carryctx, T-tusk, T-commandcenter, T-sqlite-utils, RK-small-upstreams, CQ-upstream-license-check, T-graft, T-codegraph, T-gitleaks, T-uv, T-copier, T-openspec, T-code-review-graph, T-codex, T-claude-code, CQ-tool-telemetry, CQ-tool-installer-review, RK-upstream-churn, RK-tool-overlap]
---

# Upstream tool integration matrix

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S7] §18 asks for the upstream ecosystem to be researched and reconciled, not assumed. [^S6]
proposed adopting four tools at once; [^S1] warned against adopting a large framework. The verdicts
below follow one rule: **reuse per responsibility, connect through SEF contracts, own little.**

## How the facts were checked

- **Upstream:** `gh api repos/<owner>/<repo>` on 2026-12-04 for stars, license and last push.
  Four repositories redirected to new owners (`RK-upstream-churn`); the matrix names three of them
  (graft, graphify, SCIP).
- **Installed here:** `<tool> --version` on this Mac.
- **Commands:** `<tool> --help` saved as a pinned inventory for each installed tool that SEF may
  integrate.
- **Freshness rule:** an upstream fact older than 30 days is re-checked before it is used
  (`OD-24`).

## Verdicts

| Verdict | Meaning |
|---|---|
| adopt | SEF depends on it directly |
| integrate | SEF calls specific pinned commands through adapters |
| existing | already part of the owner's setup; SEF works with it |
| defer | useful later; not needed for the current phase |
| reference | design input only |

## Matrix

| Tool | Role for SEF | Verdict | Installed | Verified upstream | Boundary and findings |
|---|---|---|---|---|---|
| uv | Python environments, PEP 723 script runs | adopt | 0.11.12 | astral-sh/uv, 93.0k, Apache-2.0 | Needed: system Python is 3.9.6, so `tomllib` (3.11+) is missing. |
| PyYAML | the prototype's only dependency | adopt | 6.0.3 | not checked | — |
| Agent Skills | portable `SKILL.md` format | adopt | spec | agentskills/agentskills, 27.9k, Apache-2.0 | Skills point at records; they hold no project truth. |
| git worktree | parallel agent workspaces | adopt | git 2.50.1 | builtin | `add` found in inventory. |
| Copier | baseline generation and template updates | adopt (P3) | 9.19.1 (pinned) | copier-org/copier, 3.8k, MIT | *As built:* pinned in `baseline/render.py` (EP-03); inventory recorded (I-080). |
| graft | as-implemented code graph, blast radius, freshness | integrate | 0.18.0 | trailhq/Trail-Code, 11.6k, MIT (nanonets/graft redirects) | 12 minor versions behind (0.30.1). Has a `telemetry` command. `init` writes hooks into agent configs. Its hook injected another repo's results into this session. |
| Gitleaks | secret scanning before push | integrate | 8.30.1 | gitleaks/gitleaks, 31.6k, MIT | Lists `git`, `dir`, `stdin`; no `detect`. |
| Ruff | lint and format SEF's Python | integrate | no | astral-sh/ruff, 51.8k, MIT | Not installed yet. |
| codegraph | code dependency graph, impact, export | existing | 3.17.0 | not checked | Overlaps graft; bake-off (`OD-17`). |
| Claude Code | agent host with hooks | existing | 2.1.310 | anthropics/claude-code, 158k, license not reported | SessionStart, PreCompact, Stop, UserPromptSubmit exercised. |
| Codex CLI | agent host | existing | 0.157.1 | openai/codex, 137k, Apache-2.0 | `goals` and `hooks` flags report stable; PreCompact and PostCompact appear only as strings in the binary (inferred, not exercised). |
| OKF validator | closed-world OKF checks | existing | owner's script | not on GitHub | Moves under git in P1. |
| Local GPU offload | bulk model work (register extraction, clustering) | existing | qwen4-35b-a3b | owner's own | Output is `inferred` until code or Claude checks it. |
| Code Review Graph | code graph with impact and edge confidence (S6 first pick) | adopt (D-031) | 2.4.0 (optional) | tirth8205/code-review-graph, 33.0k, MIT | *As built:* the EP-05 bake-off picked it for the optional project graph; A11 found no savings. |
| OpenSpec | change proposals and spec deltas | adopt (D-019) | 2.3.0 (pinned) | Fission-AI/OpenSpec, 76.4k, MIT | *As built:* D-019 settled `OD-16`; `sef change propose` runs it (EP-06). |
| graphify | knowledge graph over code, docs, media | defer | 0.9.104 | Graphify-Labs/graphify, 157k, Apache-2.0 (redirect) | Candidate for the knowledge view, not the code view. |
| Beads | operational task state: ready queue, atomic claims, dependencies | defer (accepted, D-009) | 1.3.0 | gastownhall/beads, 29.4k, MIT | Backed by Dolt, not SQLite. Every command S9 names exists in `bd` 1.3.0. Has Dolt auto-push (off with `--sandbox`) and `--readonly`. Trial in P4 (`OD-19`). |
| Dolt | the SQL store behind Beads | defer | 2.3.5 | dolthub/dolt, 25.1k, Apache-2.0 | Comes with Beads only. |
| OpenAI Symphony | orchestration spec (SPEC.md) | reference (accepted, D-014) | no | openai/symphony, 28.3k, Apache-2.0 | Workflow loader, orchestrator, workspace manager, agent runner, reconciliation; `WORKFLOW.md` = YAML frontmatter + Markdown. Preview implementation. `OD-29`. |
| GitHub Agentic Workflows | GitHub-native agent automation | defer (accepted, D-014) | no | github/gh-aw, 5.8k, MIT | 21 published security advisories. `gh aw init` (S9) not in README. Needs a GitHub remote. |
| QMD | Markdown search: FTS5, BM25, embeddings, MCP | defer (accepted, D-013) | no | tobi/qmd, 31.9k, MIT | Index stays derived and rebuildable (`CQ-search-index-derived`). `OD-30`. |
| CarryCtx, Tusk, Command Center | SQLite task state and agent loops | reference (accepted, D-014) | no | 28, 1 and 11 stars | Tusk has no license (read only, never copy). Command Center fails the 90-day rule. CarryCtx's README has no MCP mention. |
| sqlite-utils | SQLite utility | defer | no | simonw/sqlite-utils, 2.3k, Apache-2.0 | Only if `OD-12` moves to SQLite. |
| Repomix | pack a repo for an external model | defer | 1.19.0 | yamadashy/repomix, 29.6k, MIT | Flag-only CLI; overlaps context packages. |
| SQLite | graph storage when JSON is too large | defer | 3.51.0 | sqlite.org | `OD-12`. |
| pre-commit | pre-commit checks | defer | no | pre-commit/pre-commit, 15.7k, MIT | A plain git hook running `check` does the same with no dependency. |
| pytest, Pyright, Griffe, Import Linter, JSON Schema, LinkML, Lychee, OSV-Scanner, OpenTelemetry, SCIP, Structurizr | various | defer | no | checked; see registry | Each waits for a concrete need; LinkML only if it replaces the vocabulary. |
| Aider repo map, pip-audit, Tree-sitter | design input | reference | no | checked; Aider fails the 90-day activity rule | — |

The [tool registry](registries/tools.md) is generated from the Tool nodes in
`architecture/graph/operations.yaml` and carries every value above.

## Failure modes, security and platforms (adopted and integrated tools)

| Tool | If it fails or is missing | Security and licensing | Platforms |
|---|---|---|---|
| uv | Fall back to system Python if it meets the version; the prototype runs on 3.9. | Apache-2.0; downloads Python builds, so pin versions. | macOS, Linux, Windows |
| PyYAML | Compiler cannot run. It is the one hard dependency. | MIT; use `safe_load` only (the prototype does). | all |
| git worktree | Parallel experiments fall back to branches in one checkout. | builtin | all |
| Copier | Baseline cannot render or upgrade; projects keep working. | MIT; templates can run tasks, so review template tasks before upgrade. | all (Python) |
| graft | Code facts disappear from the graph; records and queries still work (`CQ-tool-fallback`). | MIT; has telemetry; `init` writes hooks into agent configs; its hook injected another repo's results here. Review before integrating. | npm package; Windows not checked |
| Gitleaks | No secret scan: block push instead of pushing unscanned. | MIT; reads repo history locally. | all (Go binary) |
| codegraph | Same as graft (bake-off alternative). | license not checked | not checked |
| Agent Skills | Hosts that do not read the format get the same text through `AGENTS.md`. | Apache-2.0 spec | host-dependent |

## What SEF owns and what it connects

| SEF owns | SEF connects |
|---|---|
| the vocabulary and its semantics | code structure (one code-graph tool, after `OD-17`) |
| traceability from source quote to code | templates and upgrades (Copier) |
| change reconciliation rules | secret scanning (Gitleaks) |
| the completion ladder and evidence rules | environments (uv) |
| context-package assembly | skills format (Agent Skills) |
| the operation registry and inventory checks | change-record backend (OpenSpec, if `OD-16` picks it) |

## Rules before integrating any tool

1. Pin a version and capture its inventory.
2. Review what its installer writes (`CQ-tool-installer-review`) and its network and telemetry
   behavior (`CQ-tool-telemetry`).
3. Keep SEF working when the tool is missing (`CQ-tool-fallback`): the compiler and queries need
   only Python and PyYAML.
4. Keep one tool per responsibility (`RK-tool-overlap`).
5. Check the license before reading code for reuse; a repo with no license is read for ideas only
   (`CQ-upstream-license-check`; observed: Tusk). [^S9]

[^S1]: S1 R-S1-22: avoid adopting an enormous third-party agent framework.
[^S6]: S6 R-S6-13 and R-S6-20: adopt four tools; start with one code-graph repository.
[^S7]: S7 §18, research and reconcile the upstream ecosystem.
[^S9]: S9, compose an agent control plane: Beads, Symphony, gh-aw, CarryCtx, Tusk, sqlite-utils, Command Center, QMD.
