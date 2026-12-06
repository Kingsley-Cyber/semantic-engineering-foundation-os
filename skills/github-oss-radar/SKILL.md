---
name: github-oss-radar
description: Live GitHub and LLM-tooling survey that distinguishes managerial vs operational repos. Use before choosing a stack, adding a dependency, or when tunnel vision suggests building something that may already exist.
---

# GitHub / OSS radar

Search live sources before building. Do not trust training-data memory for APIs, stars, or "the standard tool."

## Procedure

1. State the capability needed (one sentence).
2. Search GitHub and official docs for maintained tools (libraries, CLIs, MCP servers, graph/RAG engines, eval harnesses, model features).
3. For each candidate, record: URL, license, last activity, open issues / security advisories, install size, and whether it actually solves the gap.
4. Classify every repo:
   - **Managerial** — process, CI, templates, playbooks, meta-tooling. Useful for workflow, not runtime capability.
   - **Operational** — libraries, CLIs, engines that accelerate *this* coding goal.
5. Prefer an operational, well-licensed, recently maintained repo over a custom build when it is a clean fit. Prefer not pulling a managerial repo just to look busy.
6. Cite primary URLs in the session log (`external_repos`) and, when the choice is lasting, in `docs/decisions/` and `docs/research/`.
7. Pin versions. Follow the repo's own contribution and release workflow. Never mutate remote GitHub state unless the user explicitly asked.

## Tunnel-vision check

If the current plan is a large custom system, explicitly ask whether a thinner operational tool (or even a stdlib script) removes most of the work. Surface that alternative in 1–3 sentences with the trade-off.

## graft and graphify

These are optional operational tools for code graphs:

- Graft: `npm install -g @nanonets/graft`, then `graft init --agents claude` and `graft build`.
- Graphify: `graphify extract --code-only --no-cluster`.

If they are not installed, use `python .claude/scripts/snapshot_graph.py` and do not block the session.
