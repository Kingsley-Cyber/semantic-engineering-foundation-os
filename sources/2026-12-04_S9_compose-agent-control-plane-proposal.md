---
id: S9
kind: external-proposal
captured: 2026-12-04
origin: "pasted by the owner without own text; external assistant proposal (links carry utm_source=chatgpt.com)"
transcript: claude-code session 6cae4309-9fbf-4a89-870e-004561cbb9b4
body_sha256: a6e6aaa8910d5d9336c0d280f9c7a7bd624fa63feb0c48f4a057e540db4d546a
status: verbatim (do not edit; correct by adding a new source)
owner_message_with_paste: "(none; paste only)"
---

<!-- BEGIN VERBATIM BODY -->
Yes. Several existing repositories already implement substantial portions of the architecture we discussed. I would **compose existing components rather than build another agent orchestration framework from scratch.**

The architecture you are describing is essentially a **repository-native agent control plane**: durable work state, dependency-aware execution, searchable knowledge, autonomous scheduling, verification, and human approval.

## **1. Best existing repositories to evaluate**

| Repository                                                                         | Primary capability                         | How I would use it                  |
| ---------------------------------------------------------------------------------- | ------------------------------------------ | ----------------------------------- |
| [Beads](https://github.com/gastownhall/beads?utm_source=chatgpt.com)               | Persistent agent task management           | Operational task tracking           |
| [OpenAI Symphony](https://github.com/openai/symphony?utm_source=chatgpt.com)       | Autonomous issue-driven execution          | Orchestration architecture          |
| [GitHub Agentic Workflows](https://github.com/github/gh-aw?utm_source=chatgpt.com) | Native GitHub agent automation             | GitHub integration                  |
| [CarryCtx](https://github.com/Xuepoo/carryctx?utm_source=chatgpt.com)              | SQLite-based project state and checkpoints | Lightweight control plane           |
| [Tusk](https://github.com/gioe/tusk?utm_source=chatgpt.com)                        | SQLite-backed autonomous coding workflow   | Integrated implementation reference |
| [sqlite-utils](https://github.com/simonw/sqlite-utils?utm_source=chatgpt.com)      | SQL queries, indexing, migrations          | Knowledge indexing                  |
| [Command Center](https://github.com/cgeene/commandcenter?utm_source=chatgpt.com)   | Persistent workers, scheduling and review  | Unattended execution reference      |

Beads, Symphony and GitHub Agentic Workflows have particularly useful upstream implementations or specifications. CarryCtx and Tusk more closely match the exact SQLite-centric design, although they have substantially smaller public adoption footprints.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+6



## **2. Beads — best starting point for persistent SQL-based work**

[github.com/gastownhall/beads](https://github.com/gastownhall/beads?utm_source=chatgpt.com) — MIT license

Beads is particularly relevant because it already implements much of the operational task schema we discussed.

#### **Beads architecture**

Claude Code / Codex / Other agents

**Beads CLI (**`bd`**)**

Queries · Claims · Dependencies · Memory

**Dolt SQL database**

Persistent, version-controlled relational state

**Remote synchronization**

Database history under refs/dolt/data

Importantly, current Beads uses **Dolt instead of SQLite**. Dolt provides SQL combined with database-level version history, branching and merging.

Beads supports atomic task claims, dependency graphs, raw SQL, structured JSON output, persistent project memory and GitHub issue synchronization.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+2



Some existing commands:

```
bd ready --json
bd list --json
bd blocked
bd stats
bd prime
bd sql --help
bd github sync --help
```

This eliminates the need to write your own task database, dependency resolver and basic agent-facing CLI.

**What it lacks:** a complete unattended coding execution runtime. It needs an external agent runner or orchestrator.

## **3. Symphony — best architectural specification**

[github.com/openai/symphony](https://github.com/openai/symphony?utm_source=chatgpt.com) — Apache 2.0 license

Symphony is particularly useful as a reference for separating operational responsibilities.

Its [SPEC.md](https://github.com/openai/symphony/blob/main/SPEC.md?utm_source=chatgpt.com) describes a language-independent architecture covering:

| Module            | Responsibility                          |
| ----------------- | --------------------------------------- |
| Workflow loader   | Read repository-owned workflow policies |
| Configuration     | Typed settings and validation           |
| Tracker adapter   | Discover available work                 |
| Orchestrator      | Scheduling, concurrency and retries     |
| Workspace manager | Isolated execution environments         |
| Agent runner      | Launch and monitor coding agents        |
| Observability     | Logs and execution visibility           |
| Reconciliation    | Recover and reconcile interrupted work  |

Symphony uses a `WORKFLOW.md` file with YAML frontmatter for configuration and Markdown for agent instructions.

This is precisely the kind of operationalization of file formats you were describing.

However, its reference implementation is an engineering preview demonstrated with Linear, and its specification does not require a persistent execution database. A Beads or SQLite integration would require adaptation rather than simply enabling a setting.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



## **4. CarryCtx — closest to the SQLite control plane**

[github.com/Xuepoo/carryctx](https://github.com/Xuepoo/carryctx?utm_source=chatgpt.com) — MIT license

If SQLite is a strict requirement, this is one of the closest matches.

| Capability                 | Documented support |
| -------------------------- | ------------------ |
| Persistent SQLite state    |                    |
| Task dependencies          |                    |
| Agent ownership            |                    |
| Checkpoints                |                    |
| Session recovery           |                    |
| Full-text search           |                    |
| Append-only event history  |                    |
| Git worktrees              |                    |
| MCP integration            |                    |
| Autonomous scheduler       | External           |
| Automated completion gates | External           |

CarryCtx intentionally separates persistence and control from execution. That makes it architecturally attractive if you want replaceable agent runtimes.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub



Its smaller adoption footprint means I would evaluate its concurrency, recovery behavior and migration tests before depending on it.

## **5. Tusk — closest integrated implementation**

[github.com/gioe/tusk](https://github.com/gioe/tusk?utm_source=chatgpt.com)

Tusk implements an unusually close match to our previous architecture:

```
Agent skills / prompts
        ↓
    Unified CLI
        ↓
SQLite + Git worktrees + Configuration
        ↓
Verification + Review + Merge
```

It includes SQLite migrations, validation triggers, task dependencies, checkpoints, verification evidence, autonomous backlog processing and support for Claude Code and Codex.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



Its documented implementation uses Bash and Python, which makes it particularly interesting for studying lightweight architecture.

**Limitation:** I could not verify an explicit reuse license in the repository. Study its design, but do not copy or redistribute its implementation without confirming licensing permission.

## **6. QMD — operationalize and index Markdown**

[github.com/tobi/qmd](https://github.com/tobi/qmd?utm_source=chatgpt.com)

This is another component worth considering rather than building your own document retrieval system.

QMD supports SQLite FTS5, BM25 ranking, semantic retrieval, local document indexing and MCP integration.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



For lean architecture, start with keyword retrieval.

```
qmd collection add ./docs --name project-docs
qmd search "authentication architecture" -n 5
qmd status
```

This provides searchable project knowledge without making every agent load every Markdown file into context.

I would keep the index rebuildable and treat the original Markdown files as authoritative.

## **7. GitHub Agentic Workflows — operationalize YAML and Markdown**

[github.com/github/gh-aw](https://github.com/github/gh-aw?utm_source=chatgpt.com)

This is GitHub's own approach to agent-powered repository automation.

It combines:

- YAML for triggers, permissions and configuration.
- Markdown for agent instructions.
- Compiled GitHub Actions for execution.
- Restricted write operations through safe outputs.

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

github/gh-aw: GitHub Agentic Workflows · GitHub+1

It can handle issue triage, documentation maintenance, PR review, CI failure investigation and recurring repository analysis.

```
gh extension install github/gh-aw
gh aw init
gh aw compile
```

Review the upstream security advisories and generated workflows before enabling unattended execution.

## **8. Which components cover your requirements?**

Based on documented capabilities, not independent runtime testing.

| Capability                  | Beads    | CarryCtx | Tusk       | Symphony        |
| --------------------------- | -------- | -------- | ---------- | --------------- |
| SQL persistence             | Yes      | Yes      | Yes        | External        |
| SQLite specifically         | No       | Yes      | Yes        | External        |
| Task dependencies           | Yes      | Yes      | Yes        | Tracker         |
| Persistent context          | Yes      | Yes      | Yes        | Partial         |
| Checkpoint recovery         | Partial  | Yes      | Yes        | Partial         |
| Autonomous execution        | External | External | Yes        | Yes             |
| Verification gates          | Partial  | External | Yes        | Configurable    |
| Git isolation               | External | Yes      | Yes        | Workspace-based |
| Queryable state             | Yes      | Yes      | Yes        | Partial         |
| Permissive license verified | MIT      | MIT      | Unverified | Apache 2.0      |

## **9. Architecture I would actually assemble**

I would use Beads or CarryCtx—not both—as the authoritative operational state manager.

## **Modular repository control plane**

**Human / GitHub Issues**

Requirements, approvals and work requests

**Beads or CarryCtx**

SQL · Task graph · Ownership · Progress

**Lightweight orchestrator**

Symphony-inspired scheduling and reconciliation

**QMD**

Knowledge retrieval

**Codex / Claude**

Agent execution

**GitHub Actions + PRs**

Verification · Evidence · Human approval

### **Proposed repository layout**

```
repository/
├── AGENTS.md
├── WORKFLOW.md
├── README.md
│
├── .beads/                 # Operational state integration
│
├── .github/
│   └── workflows/
│       ├── verify.yml
│       ├── maintain.md
│       └── maintain.lock.yml
│
├── docs/
│   ├── architecture.md
│   ├── requirements.md
│   └── decisions/
│
├── ops/
│   ├── orchestrator.py
│   ├── reconcile.py
│   ├── verify.py
│   └── queries.sql
│
├── src/
└── tests/
```

Most of the complex functionality comes from upstream components. Your custom code should concentrate on integration, policy enforcement and project-specific verification.

## **10. Adoption strategy**

| Phase | Adopt                | Acceptance checkpoint                                       |
| ----- | -------------------- | ----------------------------------------------------------- |
| 1     | Beads                | Dependencies resolve and agents can claim work              |
| 2     | Markdown + QMD       | Relevant documents are retrievable by query                 |
| 3     | Agent runner         | Approved tasks execute in isolated workspaces               |
| 4     | GitHub Actions       | Failed verification prevents completion                     |
| 5     | Reconciliation       | Killing and restarting the runner does not duplicate work   |
| 6     | Unattended operation | Budget limits, retries and approval boundaries are enforced |

I would not install all seven repositories. Start with the smallest useful combination and expand only after identifying a missing capability.

## **11. Final selection**

**Persistent operational state**

Beads for version-controlled SQL, or CarryCtx if SQLite is mandatory.

**Persistent knowledge index**

QMD, initially using keyword retrieval.

**Autonomous execution**

Symphony's architectural specification, adapted to the chosen task tracker.

**GitHub automation**

Native Actions and gh-aw where agent reasoning is necessary.

**My recommendation is to investigate Beads first.** Its use of version-controlled SQL potentially solves a significant problem that plain SQLite does not solve by itself: synchronizing persistent operational state across machines and agents.

You could turn this combination into a reusable repository template or installable operational package that can be attached to any existing project, regardless of its application language.

I have verified the upstream documentation and repository descriptions, but have not cloned, executed, benchmarked or security-audited these implementations. Their interoperability and production reliability cannot be verified with 100% certainty without integration testing.

<!-- END VERBATIM BODY -->
