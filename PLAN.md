---
id: PLAN
title: Semantic Engineering Foundation OS — Plan
status: draft
plan_version: 0.18.0
updated: 2026-12-20
sources: [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10]
---

# Semantic Engineering Foundation OS (SEF-OS) — Plan

> **Status: BUILT AND MERGED (2026-12-06).** Codex built P0–P9 through ExecPlans EP-00…EP-09; §9.2 gives the
> outcome. On the owner's word, the PR stack is merged to `main` in order (`development/OWNER_STEPS.md`, OS-1). Only entries marked
> `accepted` in [development/DECISIONS.md](development/DECISIONS.md) are owner decisions. Everything else here is a
> proposal until the owner accepts it. More ideas are coming; they enter through
> [development/IDEAS.md](development/IDEAS.md) (see §12).

**How to read claims.** Each claim names its source (`[S1]`–`[S9]`, see [sources/INDEX.md](sources/INDEX.md)).
Provenance: `explicit` = said by the owner or read directly from a file or command output;
`inferred` = concluded from evidence; `assumed` = taken as true without evidence. Status is separate:
`accepted` (owner decided), `proposed`, `open`.

---

## 0. Summary

SEF-OS is a reusable engineering operating environment for LLM coding agents (Claude Code, Codex,
others). It does four things:

1. Keeps development state on disk, so new sessions, compaction and model changes cannot erase it. [S1][S3]
2. Makes every repository self-describing: authority, state, plan, next action, evidence. [S1][S4]
3. Holds one versioned library of skills, agents, global instructions and OKF knowledge (concepts,
   architecture patterns, references, reference code), installable on any machine from GitHub. [S2]
4. Gives each new project a baseline it can upgrade later without losing local decisions. [S4]
5. Builds an **Architecture Intelligence Graph** that connects intent, architecture, meaning, code,
   execution, plans and evidence. Software traverses it; the LLM gets small task-specific views and
   plans changes against real relationships. [S5]

The universal layer governs **how systems are built and maintained**. It never dictates **what a
project does**. The knowledge architecture is reusable; the knowledge itself is project-specific. [S4]
In [S5]'s words, the target is a graph-assisted engineering operating system for LLMs, built on
persistent semantic understanding, architecture-aware planning, controlled evolution and
evidence-backed autonomy. Most of the machinery comes from existing open-source tools; SEF owns the
semantic layer that connects them (§5.7). [S6]

---

## 1. Why this exists

**Owner statement** (`explicit`, [S2]): coding workflows do not survive compaction and work gets
lost; repositories end up built badly, not updated and disorganized.

**Root causes found on this machine on 2026-12-04** (`explicit`, file reads in the session behind [S3]):

| # | Cause | Evidence |
|---|---|---|
| C1 | Hooks remind but never require. | `~/.claude/hooks/stop_gate.py` only nudges about `.claude/logs`. No `PreCompact` hook exists. Nothing checks that a state file was updated after real changes. |
| C2 | No shared state contract, so no hook can find the state. | `language/` uses `context/SESSION_STATE.md`; URCP uses `LIVE-IMPLEMENTATION.md` + Beads; CPCS uses its work log; polymath uses `CONTINUITY-REPORT`. `language/AUTO_COMPACT.md` says "The actual compaction integration remains unverified." |
| C3 | Repo knowledge lives in global skills, not in the repo. | `~/.claude/skills/polymath-bootstrap/SKILL.md` is 597 lines of one repo's playbook. |
| C4 | The harness itself is not versioned. | `~/.claude` and `~/.claude/skills` are not git repos. claude-kr-kit exists only as `~/Downloads/claude-kr-kit.zip`. `CLAUDE.md` has 11 `.bak` copies. |
| C5 | Four partial harnesses that do not know about each other. | URCP, claude-kr-kit, the `language/` contracts, CPCS repo control. |

**Core insight** (`inferred`, [S3]): compaction is not the failure. The failure is that state is not
on disk *before* compaction, and nothing reads it back *after*. Instructions an LLM might forget
must become hooks and checks that the host runs. [S1] says the same: governance documents must become
"enforceable operating contracts rather than instructions that an LLM might forget".

---

## 2. Goals and non-goals

| ID | Goal | Source |
|---|---|---|
| G1 | **Continuity.** A fresh session, a compacted session or a different model resumes the right next action from disk, with no chat history. | [S1][S3] |
| G2 | **Self-description.** Any agent entering any SEF-OS repo finds authority, state, plan and next action in a fixed place. | [S1][S4] |
| G3 | **Organization stays true.** Deterministic checks catch drift (stale state, broken traceability, outdated README tree). A periodic audit finds rotting repos. | [S2][S3] |
| G4 | **One versioned home.** Skills, hooks, agents, global instructions and knowledge live in one GitHub repo and install on any machine. | [S2] |
| G5 | **Bootstrap.** "Initialize this project using my foundation" works in Claude Code and in Codex. | [S4] |
| G6 | **Upgrades.** Baseline improvements reach older repos without overwriting project decisions. | [S4] |
| G7 | **Learning.** Repeated failures become lessons, and recurring lessons become checks. | [S1][S3] |
| G8 | **Architecture understanding.** An agent learns what the system should do, how it is built and how parts relate from compact graph views, not hundreds of file reads. | [S5] |
| G9 | **Intended vs actual.** As-designed, as-implemented and as-observed views stay separate, so existing modules are never mistaken for working behavior. | [S5] |
| G10 | **Controlled evolution.** The owner keeps having ideas while agents implement a pinned plan; each idea is classified and reconciled at checkpoints without losing progress. | [S5] |

**Non-goals**

- Not a product runtime. A project's own intelligence (for example the `language` directing core) stays in that project. [S1]
- No giant `AGENTS.md`. OpenAI reported a massive one became counterproductive. [S1]
- No multi-agent orchestration framework now ([S1] rates it 4/10) and no unbounded continuation loop ([S1] rates a Ralph-style loop 3/10).
- No fixed taxonomy for all projects. OKF gives the format; each project gives its vocabulary. [S4]
- No forced stack. Adopted projects keep their own application language, domain model and dependency
  stack; they adopt only the modules they need. [S7] §19
- No infrastructure layer without a named operational problem. [S1][S4]

---

## 3. Principles

From [S4] §6, plus owner rules and lessons from URCP:

| Principle | Requirement | Source |
|---|---|---|
| Self-description | A new LLM understands the repo without previous conversations. | [S4] |
| Explicit ownership | Every important property, operation and decision has an authoritative owner. | [S4] |
| Relationship awareness | Components, concepts and operations have discoverable relationships. | [S4] |
| Extensibility | Adding ordinary knowledge does not require redesigning the runtime. | [S4] |
| Source authority | Authored truth stays distinct from indexes, caches and generated files. | [S4] |
| Continuity | Sessions and compaction cannot silently erase requirements or blockers. | [S4][S1] |
| Verification | Completion depends on observable evidence; it is computed, never asserted. | [S4], URCP `AGENTS.md` |
| Compatibility | Changes cannot silently destroy existing capabilities. | [S4] |
| Autonomy | Agents continue authorized work without needless supervision, and stop at real authority boundaries, hard limits or unresolved incompatibilities. | [S4][S1] |
| Simplicity | Infrastructure exists only when it adds operational value. Create a directory only when it has a purpose. | [S4] |
| Code owns mechanics, the LLM owns meaning | Parsing, IDs, schemas, counts and checks are code. Relevance, composition and judgment are the model's. Never grade prose by keyword. | owner global `CLAUDE.md` §4 |
| Authority order | `SOURCE > DETERMINISTIC > DECLARED/HUMAN > DERIVED > LLM_INFERRED > UNKNOWN`. Lower authority may add detail but never overrides higher; UNKNOWN is never "clear". | URCP `AGENTS.md` |
| The repo is the system of record | Chat is never the only copy of a decision, plan or result. | [S1] |
| Reuse, connect, own little | Reuse specialized upstream tools; SEF owns only the connecting semantic layer (§5.7). | [S6] |
| Tool presence is not understanding | An installed tool or a valid schema proves nothing about architectural understanding or completeness. | [S6] |
| One schema authority | Never two competing authoritative schema systems. | [S6] |
| Consequence discovery | Every important decision is followed to its downstream responsibilities, classified necessary / optional / speculative / unnecessary, before it becomes an omission (§5.12). | [S7][S8] |
| Identity over dates | Freshness is decided by hashes and commits; dates order events and show age (§5.10). | [S8] |
| Intent is not rewritten to fit code | Agents never change requirements or the intended architecture so that documentation agrees with wrong code; a mismatch is a defect or an owner decision. | [S7] §11, §12 |

---

## 4. What each piece contributes

Adapted from [S4] §1. Priority numbers are [S4]'s proposals, not measurements.

| Piece | Responsibility | [S4] priority | Where it lives in SEF-OS |
|---|---|---|---|
| Repository baseline | Reusable starting foundation | 10/10 | `baseline/` (§5.3) |
| Architecture | Ownership, boundaries, component relationships | 10/10 | project `ARCHITECTURE.md` + `contracts/` |
| Development harness | Autonomous implementation, verification, recovery | 10/10 | kernel (§5.1) + project `development/` |
| `AGENTS.md` | How an agent enters and operates the repo | 10/10 | baseline template, kept short |
| Agent Skills | Repeatable procedures | 9/10 | library `skills/` + project `.agents/skills/` |
| OKF | Portable human- and machine-readable knowledge | 9/10 (knowledge-driven projects) | library `knowledge/` + project `knowledge/` |
| Schemas and contracts | Structural and semantic consistency | 9/10 | project `contracts/` |
| Ontology and taxonomy | Organize domain concepts | conditional | per project |
| Retrieval system | Make knowledge available efficiently | conditional | per project |
| Execution runtime | The application's own operations | project-specific | per project |

[S4] notes that OKF deliberately prescribes no fixed taxonomy, retrieval or runtime, and that skills
are procedures, not repository architecture. Neither alone is the OS.

---

## 5. Architecture (proposed)

> **Design detail moved to [architecture/](architecture/index.md) in v0.5.0 (P0b).** That package holds the
> component and contract specification, the graph and its vocabulary, registries, operations, scenarios and
> open items. This section keeps the overview. Where the two differ, the package is newer; both are `proposed`.

```
            ┌─────────────────────── SEF-OS repo (private, GitHub) ───────────────────────┐
            │  kernel/      hooks + `sef` CLI     (always on, deterministic, no LLM)        │
            │  graph/       index (SQLite) + context builder + `sef` graph commands         │
            │  library      skills/ agents/ global/ knowledge/   (loaded on demand)         │
            │  baseline/    template every project starts from (versioned)                  │
            │  registry     which repos use SEF-OS, their version, last audit               │
            └───────────────┬───────────────────────────────┬─────────────────────────────┘
                 install.py │ links into ~/.claude, ~/.codex │ `sef init` / template
                            ▼                               ▼
                 Claude Code + Codex sessions      project repos (foundation.toml)
```

Two harnesses stay separate [S1]: the **development harness** (build, verify, recover the repo) and a
project's **product intelligence harness** (for example the `language` directing LLM). Development
files are never loaded into the product's runtime context by default; loading both would recreate
the slow-generation problem [S1] describes.

### 5.1 Continuity kernel — the always-on harness

Called the *continuity kernel* to keep it apart from [S5]'s "semantic kernel" (ontology, taxonomy,
shared meanings; see §5.2 and §7). In [S5]'s subsystem list it is part of the *agent harness*.

Hooks plus one CLI. Standard-library Python, macOS / Linux / Windows. Same scripts serve Claude Code and Codex.

**Role model (TBox).** Every repo has the same roles; each repo maps roles to files (ABox) in its
`foundation.toml`. Existing repos keep their file names.

| Role | Default file | Example mapping (`language/`) |
|---|---|---|
| authority | `GOALS.md`, `governance/` | `GOALS.md`, `ACCEPTANCE_CRITERIA.md`, `SOURCE_AUTHORITY.md` |
| state | `development/SESSION_STATE.md` | `context/SESSION_STATE.md` |
| plan | `development/PLANS.md`, `development/active/` | — |
| decisions | `development/DECISIONS.md` | in `SESSION_STATE.md` |
| traceability | `development/TRACEABILITY.md` | — (gap) |
| evidence | `development/evidence/` | `evidence/`, `context/*.json` |
| checklist | `governance/CHECKLIST.md` | `CHECKLIST.md` |
| failures | `development/FAILURES.md` | — (gap) |

**Hooks** (`proposed`, [S3]):

| Event | What it does |
|---|---|
| `Stop` | If 3 or more files changed since the state file was last written (threshold configurable), stop the agent **once** and ask it to update state, or to say in one line why the change is trivial. Never loops (`stop_hook_active`); does not nag again for the same changes. This puts state on disk before any compaction. |
| `PreCompact` | Mechanical capture to `.sef/local/` (git-ignored): HEAD, dirty files, last few user prompts, transcript path, and a git snapshot ref. |
| `SessionStart` (startup / resume / compact / clear) | Inject the state file's "Next action", its age, files changed since, and pointers. After compaction, say so and require re-anchoring to the role files. |
| `UserPromptSubmit` | One-line nudge when state is behind. |
| `SessionEnd` | Same capture as `PreCompact`. |

Repos without SEF-OS get one line at `SessionStart` suggesting `sef init`; nothing is written into them.

**Codex parity** (`inferred`, untested): the Codex CLI 0.157.1 binary lists the same events
(`SessionStart`, `UserPromptSubmit`, `Stop`, `PreCompact`, `PostCompact`, `SessionEnd`) and
`stop_hook_active`, and `~/.codex/hooks.json` already runs graft hooks with Claude-style output.
Phase P2 must prove this end to end.

**Git recovery checkpoints.** `sef snapshot` writes the whole working tree (tracked + untracked,
respecting `.gitignore`, skipping large files) to a commit object under `refs/sef/snapshots/<stamp>`
through a temporary index. HEAD, the index, branches and history are untouched. Keep the last 20.
[S1] rates recovery checkpoints 9/10 and also suggests small local commits where the owner
authorizes them; snapshot refs need no branch commit.

**CLI `sef`** (name proposed, free on PATH as of 2026-12-04):

| Command | Purpose |
|---|---|
| `sef preflight` | Fresh-session recovery summary (what the `SessionStart` hook prints). Same command as [S5]'s `sef resume` (§5.5); final name open (OD-1). |
| `sef init` | Install the baseline into a new or existing repo. Detects existing state systems and maps roles instead of creating competing files. |
| `sef checkpoint` | Mechanical capture + snapshot on demand. |
| `sef check` | Closed-world checks: required sections present and non-empty; traceability rows point at real files; `VERIFIED` rows have existing evidence; README tree current. Checks structure and references only, never prose quality. When the semantic packages are present, it then runs OWL reasoning and SHACL drift checks (I-086). |
| `sef semantic` | Compile the live RDF graph, validate SHACL contracts, run SPARQL, and trace downstream impact (I-086). |
| `sef audit --all` | Run `check` and staleness over every repo in the registry; report rot. |
| `sef upgrade` | Baseline migration (§5.4). |

**Adapters for existing systems** (detect and point; never replace):
URCP repos (`.control/`) → point to `harness handoff` / `harness checkpoint`.
claude-kr-kit repos (`.claude/logs/`) → logs become the journal role.
CPCS → its work log and `control.py`. polymath → `CONTINUITY-REPORT`.

### 5.2 Library — skills, agents, instructions, knowledge

**Skills.** All personal skills move under git here (fixes C4). Repo-specific playbooks move into
their repos, and the global skill becomes a short pointer (fixes C3).

Universal skills from [S4] §4, mapped to what already exists:

| Universal skill [S4] | Responsibility | Start from |
|---|---|---|
| `repository-bootstrap` | Establish or reconcile a project's foundation | claude-kr-kit `bootstrap.py`, URCP `adopt` |
| `architecture-planning` | Requirements, ownership, dependencies, contracts | `kr-modeling`, Plan agent |
| `knowledge-integration` | Make new knowledge operationally useful | `okf-authoring`, `kr-modeling`, `folder-research-index` |
| `implementation` | Authorized work in coherent slices | `builder` agent, CPCS slice loop (ready → impact → started → verify → completed) |
| `verification` | Evidence without reward hacking | `verifier` agent, `retrieval-eval`, reward-hacking contract |
| `session-recovery` | Recover authority, progress, blockers, next action | `session-ops`, `language/AUTO_COMPACT.md` resume procedure |
| `architecture-review` | Drift, needless complexity, broken boundaries | `repo-bug-wiki`, graphify / graft, `verifier` |
| `compatibility-review` | Preserve existing behavior | new |
| `baseline-upgrade` | Migrate a repo to a newer baseline | new ([S4] §8) |

Skill files follow the Agent Skills specification (`agentskills/agentskills`, [S6]); the owner's
current `SKILL.md` files already use name/description frontmatter (`inferred`). Skills are stored once and exposed to both hosts: Codex reads repo skills from `.agents/skills/`
([S4]); Claude Code reads `.claude/skills/`, which links to the same folder. (`inferred`; confirm in P1.)

**Agents.** `builder`, `verifier`, `kr-librarian`, `oss-scout`, `cpcs-stage` move under `agents/`.

**Global instructions.** `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` move to `global/` under git;
`install.py` links them back. Git history replaces the `.bak` copies.

**Growth (I-081; D-049, proposed).** After the link, the harness grows in place. An edit through a linked home
path is an edit in the hub checkout, and `tools/harness_inventory.py save` commits it with the regenerated graph.
`add` copies a new live item in and records it; `install.py` then links it without an uninstall. A home path that
links into another repository stays with that repository, and the installer skips it.
The first skill grown this way is `ideation-session` (I-082, S10). It runs ideation as a real conversation, a
one-pass trace or a workshop kit. Its test cases are in `skills/ideation-session/evals/`, and
`scripts/board.py selftest` checks its board checker.

**Knowledge (OKF).** The OS keeps its own OKF bundle:

```
knowledge/
├── concepts/        harness engineering, ExecPlan, traceability, compaction contract, two-harness rule…
├── patterns/        architecture patterns reused across projects
├── lessons/         failure → cause → fix, promoted from project FAILURES files
├── references/      summarized external sources (OpenAI harness engineering, Codex ExecPlans,
│                    Anthropic long-running agent harness, Codex Goals, OpenAI Agents SDK repo)
└── reference-code/  small working examples linked from concept cards (hook scripts, checks)
```

Authoring contract for every knowledge record, from [S4] §5: meaning and purpose; how, when, why and
where it applies; capabilities and affordances; relationships, dependencies and conflicts; operational
applications; limitations and alternatives; provenance and evidence. Records follow the owner's OKF
v0.3 rules: frontmatter, `[^id]` footnotes, SKOS `broader` / `narrower` / `related`, provenance tags,
canon in `_canon/` and drafts in `_drafts/`. `sef knowledge verify` and `sef knowledge promote --auto`
(`kernel/knowledge.py`, I-084, D-050) mechanically verify citations, in-repo source SHA-256 digests and
`x-documents` graph anchors, promoting grounded cards into `_canon/` while holding cards with open empirical
waits (`x-awaiting`) or disputes (`x-contested`) in `_drafts/` unless overridden by `--decision D-###`.
`type: Schema` cards and inline `schema` field definitions validate closed-world typed `data` blocks and
`x-relations` edges (including SKOS `broader`/`narrower`/`related`), which Python and JSON consumers load
directly via `kernel.knowledge.load_concepts()` and `sef knowledge export` (I-085, D-051).

**Temporal semantic layer (I-086, proposed).** Declared plans stay in Git-native Markdown, YAML and TOML.
`kernel/semantic.py` projects OKF cards, `architecture.yaml`, OpenSpec proposals, live code and session receipts into RDF.
Meanings live in `ontology/sef.ttl`. Drift rules live in `ontology/shapes.ttl`.
The reasoner materializes inferred triples first. SHACL then checks the reasoned graph.

Knowledge-driven projects add their own types, for example [S4]'s `concepts/`, `capabilities/`,
`relationships/`, `procedures/`, `evidence/`, `cases/`. The `language` project would add Laban, VDL,
worldlines, camera geometry and semantic expression. [S4]

### 5.3 Baseline — what each project gets

Reconciled from [S4] §3 and [S3]. Create a directory only when it has a purpose. [S4]

```
<project>/
├── AGENTS.md            short entry: roles, commands, rules (target ≤ ~60 lines)
├── CLAUDE.md            "@AGENTS.md" so Claude Code reads the same file
├── README.md
├── GOALS.md
├── ARCHITECTURE.md
├── foundation.toml      baseline version, adopted modules, overrides, role → file map
├── governance/          ACCEPTANCE_CRITERIA · REWARD_HACKING_CONTRACT · CHECKLIST · AUTHORITY
├── development/         SESSION_STATE · PLANS (+ active/, completed/) · DECISIONS · TRACEABILITY
│                        · FAILURES · BLOCKERS · evidence/
├── knowledge/           knowledge-driven projects only (OKF)
├── .agents/skills/      repo-local skills; .claude/skills links here
├── contracts/ · tools/ · fixtures/ · docs/     when needed
└── .sef/local/          git-ignored captures and snapshots metadata
```

**Modules** a project adopts: `governance`, `development_harness`, `knowledge_engineering`,
`verification`. Domain projects (cinematic intelligence, AI applications, software, research) sit on
top and own their intelligence and runtime. [S4] §2

**Governance templates** come from the domain-independent parts of the `language` contracts
(`GOALS`, `ACCEPTANCE_CRITERIA`, `REWARD_HACKING_CONTRACT`, `CHECKLIST`, `AUTO_COMPACT`,
`SOURCE_AUTHORITY`). The `language` repo stays unchanged; only generalized copies enter `baseline/`.

**Traceability register** [S1] §5. Forward from intent to implementation, backward from
implementation to intent:

| REQ | Requirement | Implemented by (paths) | Contracts | Evidence | Status | Limits |
|---|---|---|---|---|---|---|

Status vocabulary (closed): `PLANNED`, `IN_PROGRESS`, `IMPLEMENTED`, `VERIFIED`, `BLOCKED`, `DROPPED`.
`sef check` fails a `VERIFIED` row whose evidence path does not exist.

**Execution plan (ExecPlan)** [S1] §6, self-contained so a fresh agent can follow it with only the
repo: `phase`, `objective`, `requirements`, `authority`, `state` (completed / active / blocked),
`decisions`, `next_action`, `verification.required`, `stop_conditions`. The rules for this repo's own ExecPlans are in
[development/PLANS.md](development/PLANS.md) (accepted, D-015).

**Session state** follows the `language/AUTO_COMPACT.md` contract, generalized: owner task and
authorized actions; authority pointers; invariants; decisions with their rationale and source;
assumptions; actual work with evidence and limits; criterion statuses; blockers and unresolved
problems; current phase, last action, next smallest safe action, stop condition. [S1] §6: a new agent
needs "the decisions, rationale, assumptions, implementation state, evidence and unresolved problems",
not the previous agent's private reasoning. Soft size
~500–900 words. A compacted claim of completion without evidence is `UNVERIFIED`.

**Development loop** [S1] §7: read authority → inspect actual state → recover active work → check
evidence freshness → do one authorized slice → verify → checkpoint → continue. Stop only at real
blockers, authority boundaries, exhausted budgets or evidence-backed completion.

### 5.4 Distribution and evolution

- **Install.** The OS repo is cloned once per machine; `install.py` links kernel hooks, skills,
  agents and global instructions into `~/.claude` and `~/.codex`. Uninstall restores the previous files.
  The links point at a separate `main` worktree, `~/.sef-hub`, so branch work never changes the live
  harness (D-049, proposed).
- **New projects.** `sef init` copies `baseline/` (works offline and on existing repos). Proposed
  engine: Copier, which generates projects from a template and later updates them as the template
  evolves ([S6], OD-18). A GitHub template repo ([S4] §3) is optional, for the "Use this template" button.
- **Versioning** [S4] §8. `baseline/BASELINE_VERSION` is semver. Each project records:

  ```toml
  [foundation]
  version = "1.0.0"
  adopted_modules = ["governance", "development_harness", "knowledge_engineering"]
  project_overrides = ["domain_specific_architecture", "runtime_execution_policy"]

  [foundation.upgrade_policy]
  strategy = "reviewed_migration"
  preserve_local_customizations = true

  [roles]
  state = "development/SESSION_STATE.md"
  # …one line per role
  ```

- **Upgrades.** If Copier is adopted, `sef upgrade` wraps `copier update` and Copier's answers file
  records the template version, so `foundation.toml` keeps roles and modules but not a second version
  number (one source of truth). The `baseline-upgrade` skill and `sef upgrade` compare the installed baseline with
  the new one, classify each change (safe / needs review / conflicts with an override) and propose a
  migration. They never overwrite project overrides.
- **Registry and audit.** `registry.toml` lists adopted repos. A weekly scheduled `sef audit --all`
  reports stale state, failing checks and old baseline versions (fixes "not updated").
- **Learning loop.** Project `FAILURES.md` → OS `knowledge/lessons/` → a kernel check when the same
  failure recurs. [S1] rates failure-to-improvement 9/10.

### 5.5 Architecture Intelligence Graph (proposed, [S5])

**Idea.** Not only a knowledge graph and not only a code dependency graph: one connected
representation of intent, meaning, architecture, implementation, runtime behavior and evidence.
Software traverses and analyzes it; the LLM receives compact, task-specific views, interprets the
relationships and decides how to change the code. [S5] §1

**What the research says** (claims made in [S5], `not yet checked here`): RepoGraph (ICLR 2025)
improved several agent systems on SWE-bench; Aider's repo map ranks symbols by graph to fit a
context budget; SCIP gives language-independent definitions and references; "Talk Like a Graph"
(ICLR 2024) found graph reasoning depends heavily on how the graph is encoded. [S5]'s conclusion:
graphs help as structured context, conditionally; a huge graph dump does not make a model smarter.
P5 starts by reading these sources.

**Eight views, one index.** Typed nodes and adjacency records in one store; the views are logical. [S5] §2

| View | Holds | First source in a SEF-OS repo |
|---|---|---|
| Intent | objectives, requirements, constraints, decisions, non-goals | `GOALS.md`, `TRACEABILITY.md` REQ rows, `DECISIONS.md` |
| Architecture | components, boundaries, ownership, interfaces, responsibilities | `ARCHITECTURE.md`, `contracts/` |
| Semantic | ontology, taxonomy, schemas, types, invariants, meanings | `knowledge/`, `contracts/schemas/` |
| Code | files, symbols, imports, calls, definitions, consumers | extractor adapters (Python first) |
| Execution | runtime flows, state changes, data movement, failures | structured logs, optional traces |
| Planning | tasks, prerequisites, blockers, milestones | `development/PLANS.md`, ExecPlans |
| Evidence | requirements ↔ checks ↔ observed behavior ↔ acceptance | `TRACEABILITY.md`, `development/evidence/` |
| Change impact | how a revision propagates through the other views | computed from the views + `git diff` |

The value is in the links: the code view says which functions use a schema, the semantic view says
what it means, the intent view says why it matters, the evidence view says whether it works. [S5]

**Three views of truth.** [S5] §3 — the main defense against false completion.

| View | Established by |
|---|---|
| As designed | accepted requirements, decisions, interfaces, ownership, intended flows |
| As implemented | source inspection: modules, imports, functions, schemas, dependencies |
| As observed | real execution: runtime paths, events, outputs, errors, latency, evidence |

Example from [S5]: the architecture says the directing runtime makes one LLM call; the code has one
writer adapter; a trace shows extra classification, planning and repair calls. A requirement is
`VERIFIED` only when the as-observed view agrees (A12). Precedents named in [S5]: C4 and arc42
(static structure vs runtime), OpenTelemetry (traces and spans).

**Edge reliability.** Closed vocabulary on every important edge, with the supporting source path,
source version (commit or blob hash) and evidence status. [S5] §7

| Status | Meaning |
|---|---|
| declared | set by an architectural contract |
| extracted | found in code by static analysis |
| observed | confirmed during execution |
| inferred | proposed by an LLM |
| stale | its supporting source has changed |
| unresolved | existence or meaning not established |

An import does not prove a code path runs; an LLM's guess about ownership is not an accepted
decision. This matches the authority order in §3. The graph is a **reproducible derivative** of the
repo: rebuilt from sources, never hand-edited, never a second truth.

**Context builder.** Deterministic and budget-aware; never hands the LLM the whole graph. [S5] §6

1. Identify relevant requirements, symbols, concepts or components.
2. Collect candidates by lexical search, aliases and exact references.
3. Traverse typed relationships in both directions.
4. Resolve the dependencies that are truly required.
5. Rank optional relationships by task relevance.
6. Pull the governing contracts and actual source excerpts.
7. Assemble a bounded package: `TASK · AUTHORITY · SEMANTICS · ARCHITECTURE · CODE · IMPACT · OPEN`.

**Graph commands** (proposed interfaces, [S5] §5):

| Command | Purpose |
|---|---|
| `sef overview` | Architecture and current state |
| `sef explain <id>` | A component's meaning, responsibilities, contracts |
| `sef relationships <id>` | Typed relationships |
| `sef consumers <id>` | Downstream consumers |
| `sef impact <change>` | Components, contracts and evidence a change affects |
| `sef flow <operation>` | Intended or observed execution |
| `sef plan <requirement>` | Context package for architectural planning |
| `sef resume` | Recover active work (= `sef preflight`, §5.1) |
| `sef gaps` | Unsupported requirements, incomplete integrations |
| `sef drift` | Supported kinds of disagreement between design and implementation |

**Graph-informed planning.** For significant architectural work, agents do not jump from a
requirement to code edits. [S5] §4 loop: owner intent → resolve meaning → inspect affected
architecture → discover real code dependencies → identify ownership and contracts → build the plan →
implement one slice → compare intended and actual behavior → update evidence and state; a mismatch
loops back. ExecPlans (§5.3) gain: `requirements`, `contracts`, `affected_components`, `preserve`,
`expected_behavior`, `completion_evidence` (see `PLAN-014` in [S5]). Small changes may skip this.

**Technology** ([S5] §10, initial choices): Markdown (OKF where useful); contracts in YAML or JSON
with declared schemas; typed nodes + adjacency records; **SQLite** for storage and search;
language parsers, Tree-sitter where useful; SCIP or language tooling for precise references;
generated Mermaid / DOT / SVG views; versioned ADRs; structured logs and optional tracing.
**Deferred:** graph database, graph neural networks, mandatory GraphRAG. Python first; other
languages through adapters when needed.

**Reuse before building** (`explicit`, `command -v` on 2026-12-04; owner rules §3 and §7). Installed
here: `graft` 0.18.0 (code graph, callers, repo map; 0.30.1 available), `codegraph` (wired into
URCP L1.3), `graphify` (knowledge graph from code and docs), URCP `harness impact` and
`harness context` (context compiler with authority normalization), `sqlite3`. Not installed:
Tree-sitter CLI, SCIP, Aider, GitNexus. Graph v0 imports from existing tools where they fit and
builds only what is missing: intent, architecture and evidence nodes, edge status, the context
builder. Run `github-oss-radar` / `oss-scout` before building any engine. [S6] proposes Code Review
Graph as the initial as-implemented code view; candidates and the bake-off are in §5.7 (OD-17).

### 5.6 Change management — continuous ideation, controlled implementation (proposed, [S5] §8)

The owner keeps developing the vision; agents implement against a **pinned plan revision**
(`plan_version` + commit). Two workflows, connected by a change inbox.

1. **Inbox.** New ideas, corrections, research and requirements go to `development/IDEAS.md`
   (long inputs to `sources/`).
2. **Change analysis.** Per idea: semantic delta, affected requirements, affected components
   (graph impact), compatibility, urgency.
3. **Classify and act:**

   | Class | Action |
   |---|---|
   | independent addition | continue current work |
   | critical correction | pause affected work as soon as it is received |
   | compatible extension | integrate at the next checkpoint |
   | future possibility | keep in the discovery backlog |

4. **Owner corrections win.** A pinned plan is never a reason to ignore an explicit owner correction;
   it stops the affected work at once. [S7] §15
5. **Checkpoints.** Agents check for new authoritative revisions at defined checkpoints (end of each
   slice; the continuity kernel can surface new `critical` items at `SessionStart` and
   `UserPromptSubmit`). They do not drop the current task for every new idea.
6. **Reconciled plan revision.** Progress kept, dependencies updated, acceptance stated explicitly,
   change-log line added.

**Candidate implementation: OpenSpec** ([S6] §3, `proposed`). In project repos, OpenSpec already
keeps change proposals separate from accepted specs and supports revising them after implementation
starts:

```
openspec/
├── specs/                 accepted specifications, by area
└── changes/
    ├── <change-id>/       proposal.md · design.md · tasks.md · specs/ (spec deltas)
    └── archive/           finished changes
```

SEF adds one step OpenSpec does not have: **impact analysis before a proposal becomes active**
(affected requirements, contracts, code dependencies, compatibility, plan revision). An *ideation
agent* develops proposals while an *implementation agent* works on an approved change; only the
affected plan changes. `development/IDEAS.md` stays the inbox for this plan repo (OD-16).

### 5.7 Upstream reuse — what SEF connects and what it owns (proposed, [S6])

**Rule.** Reuse specialized upstream projects and connect them through SEF's shared contracts; do
not rebuild a spec framework, graph engine, skill format or template system. Several candidates are
alternatives, so none is a mandatory dependency by default. Pin the versions that pass validation on
this machine. A tool being installed proves nothing about architectural understanding or
completeness. [S6]

**Candidates.** Priority is [S6]'s rating. GitHub data checked with `gh api` on 2026-12-04
(`explicit`); "local" from `command -v` the same day.

| Repository | Role in SEF | [S6] | Stars · last push · license | Local | Proposed use |
|---|---|---|---|---|---|
| Fission-AI/OpenSpec | change proposals, spec deltas, tasks, archive | 10 | 76.4k · 2026-12-04 · MIT | no | adopt first (§5.6) |
| tirth8205/code-review-graph | as-implemented code graph: SQLite, impact analysis, incremental updates, edge confidence, token-budget queries | 10 | 33.0k · 2026-11-16 · MIT | no | adopt first, after a bake-off against graft (OD-17) |
| agentskills/agentskills | portable skill specification | 10 | 27.9k · 2026-11-04 · Apache-2.0 | n/a (spec) | skill format for the library (§5.2) |
| copier-org/copier | project generation and versioned template updates | 10 | 3.8k · 2026-11-28 · MIT | no | adopt first for `sef init` / `sef upgrade` (§5.4, OD-18) |
| python-jsonschema/jsonschema | structural validation, schema references | 9 | 5.0k · 2026-11-30 · MIT | no CLI | contract validation (OD-14) |
| linkml/linkml | semantic modeling, typed relationships, generated schemas and docs | 9 | 0.7k · 2026-12-04 · Apache-2.0 | no | deferred (OD-20) |
| Codex ExecPlans (openai-cookbook article) | durable plan conventions | 9 | — | n/a | already the ExecPlan format (§5.3) |
| import-linter/import-linter | Python architecture boundaries | 9 (Python) | 1.3k · 2026-12-01 · BSD-2 | no | optional module (OD-21). [S6] links `seddonym/import-linter`, which now redirects here. |
| structurizr/structurizr | architecture as code | 8 | 0.6k · 2026-11-07 · Apache-2.0 | no | optional module (OD-21) |
| gastownhall/beads | persistent task dependencies | 8 | 29.4k · 2026-12-04 · MIT | `bd` 1.3.0 | optional adapter; URCP already uses it (OD-19) |
| pre-commit/pre-commit | run mechanical checks automatically | 8 | 15.7k · 2026-11-09 · MIT | no | optional module (OD-21) |
| yamadashy/repomix | portable repo context packages | 7 | 29.6k · 2026-12-02 · MIT | yes | optional (OD-21) |

**Code graph: choose one first** ([S6] §4). [S6] picks Code Review Graph and also lists:

| Repository | Contribution | Check (2026-12-04) |
|---|---|---|
| DeusData/codebase-memory-mcp | persistent graphs across code, docs, infrastructure | 49.6k · 2026-12-04 · MIT |
| GitNexus | code intelligence, execution-flow maps, visualization | [S6] links `nxpatterns/gitnexus` (192 stars); the widely used repo is `abhigyanpatwari/GitNexus` (49.1k · 2026-12-04). Both report license `NOASSERTION`; check before any use. |
| CodeGraphContext/CodeGraphContext | queryable code relationships, optional SCIP | 4.5k · 2026-12-04 · MIT |
| Aider-AI/aider | budget-aware, graph-ranked repo maps | 50.4k · last push 2026-05-22: fails the owner's 90-day activity rule; borrow the design only |
| graft (not in [S6]) | already installed (0.18.0) and wired into Claude Code and Codex hooks | `nanonets/graft` now redirects to `trailhq/Trail-Code` (11.6k · 2026-12-03 · MIT) |

[S6] notes that Code Review Graph's own documentation admits limits in call-flow detection and
impact-analysis accuracy. So its edges enter the graph as `extracted`, never `observed`, and the P5
contrast test (impact on a change with known consumers vs one with none) measures that accuracy.

The chosen tool supplies the **as-implemented** code view only. SEF keeps the intended architecture
and semantic relationships. Running two code graphs with their own hooks would duplicate work and
context injection, so P5 compares graft and Code Review Graph on one repo and keeps one (OD-17).

**What SEF owns** ([S6] §5) — the small layer that makes the tools cooperate:

| Component | Why it belongs to SEF |
|---|---|
| Universal meta-ontology | Defines requirements, capabilities, operations, contracts, implementations, evidence |
| Typed reference registry | Connects architecture concepts to real artifacts and code symbols |
| Relationship semantics | Defines what `depends_on`, `complements`, `implements`, `derives`, `supersedes` mean |
| Unified architecture index | Connects intended architecture with extracted code relationships (§5.5) |
| Context assembler | Gives agents relevant meanings, locations and dependencies (§5.5) |
| Change reconciliation | Protects active work from uncontrolled plan revisions (§5.6) |
| Completion contract | No success claim without the right evidence (§10) |

**Schemas: one authority.** Start with light YAML metadata and JSON Schema. Adopt LinkML only when
keeping several hand-written representations in sync becomes a real problem; then LinkML becomes the
single source and the rest are generated. Never two competing authoritative schema systems. [S6] §6

**Three main operations** ([S6] §8, proposed interfaces):

| Command | Does | Built on |
|---|---|---|
| `sef init <project>` | install the pinned baseline, skills, governance, contracts and chosen tools | Copier |
| `sef change propose` | capture an idea, find its architectural impact, prepare a controlled spec change | OpenSpec + SEF impact step |
| `sef resume` | recover plan, affected architecture, relevant code graph, contracts, blockers, evidence | continuity kernel + graph (§5.1, §5.5) |

**Install commands in [S6]** (recorded, **not run**): `brew install openspec`,
`uv tool install code-review-graph`, `openspec init`, `code-review-graph build`,
`code-review-graph detect-changes --brief`, `code-review-graph install --platform codex`. The last
one writes Codex configuration: review its output first, because `~/.codex/hooks.json` already runs
graft hooks. Never let an installer overwrite governance instructions. [S6] §7

**Limit.** No combination of tools guarantees correct agent behavior every time. What makes it
reliable is explicit semantic contracts, pinned plan revisions, real verification and a durable
recovery path. [S6] closing note

**Composing an agent control plane ([S9], checked 2026-12-04).** [S9] proposes assembling a
"repository-native agent control plane" from existing repos instead of building an orchestration
framework. That agrees with this section's rule. What was checked (`gh api`, READMEs, Symphony's
SPEC.md, the installed `bd` 1.3.0) and what follows:

| Repo | [S9] role | Checked | SEF verdict |
|---|---|---|---|
| Beads | task state (first pick) | 29.4k, MIT. Backed by **Dolt**, not SQLite. `bd` 1.3.0 has every command [S9] names. Has Dolt auto-push (off with `--sandbox`) and `--readonly`. | defer: optional adapter, trial in P4 (OD-19) |
| OpenAI Symphony | orchestration spec | 28.3k, Apache-2.0. SPEC.md defines workflow loader, orchestrator, workspace manager, agent runner, reconciliation; `WORKFLOW.md` = YAML frontmatter + Markdown. README: preview, demonstrated with Linear. | reference for OD-29 |
| GitHub Agentic Workflows | GitHub automation | 5.8k, MIT, **21 published security advisories**. README shows install and `compile`; `gh aw init` not in README. | defer: needs a GitHub remote (OD-2) |
| QMD | Markdown search | 31.9k, MIT. FTS5, BM25, embeddings, MCP, and the three commands [S9] shows: all in README. | defer to P7 (OD-30) |
| CarryCtx | SQLite state | 28 stars, MIT. README has no MCP mention ([S9] lists MCP). | reference |
| Tusk | integrated loop | **1 star, no license** (all rights reserved). | reference only; never copy code |
| Command Center | workers, scheduling | 11 stars, MIT, last push 2026-07-30 (fails the 90-day rule). | reference |
| sqlite-utils | SQLite utility | 2.3k, Apache-2.0. | defer (only if OD-12 moves to SQLite) |

Where [S9] and this plan differ: [S9] wants autonomous scheduling and unattended execution
(phases 3–6); NG-3 rules out an orchestration framework now, so that is OD-29. [S9]'s repository
layout (`WORKFLOW.md`, `.beads/`, `ops/`, `docs/`) is not adopted; §5.3's layout stays. Its
phase-5 acceptance test, "killing and restarting the runner does not duplicate work", is kept as
`CQ-runner-restart-safe` for any future runner. [S9] says it ran none of these tools; neither has
this plan, beyond `bd --help`.

**Owner decision (v0.7.0).** The verdicts in this table are accepted (D-014; Beads D-009, QMD D-013),
and OD-29 is decided as recommended (D-012). sqlite-utils and Dolt keep their verdicts as proposals.

### 5.8 Prompt index (proposed, [S8])

**Why.** The owner steers agents with long pasted prompts: [S1]'s "Agent-First Engineering
Directive", [S6]'s "Give your coding agent this instruction now", [S7]'s MASTER MISSION. There are
also operational prompts: the compaction instruction in `language/AUTO_COMPACT.md`, skill bodies,
review briefs. Today they live only in chat. Nobody can tell which version an agent received,
whether it ran, what it produced, or which prompt replaced which (`inferred` from S1–S7).

**What.** An OKF bundle `prompts/` with `index.md`, `log.md` and one document per prompt
([prompts/index.md](prompts/index.md)). Text is stored once. A pasted prompt stays verbatim in
`sources/`, and its prompt document points to it by source ID and hash. A prompt written inside the
repo keeps its text in a `# Prompt` section.

| Field | Meaning |
|---|---|
| `type: Prompt`, `title`, `description`, `tags`, `status`, `superseded_by` | OKF core fields (§5.11) |
| `x-id` | stable `PROMPT-###` |
| `x-kind` | `mission` · `directive` · `bootstrap` · `compaction` · `review` · `research` · `skill` · `runtime` |
| `x-text` | `{source: S#, sha256: …}` or `inline` |
| `x-target` | host and role: Claude Code, Codex, any; ideation, implementation, review |
| `x-scope` | project and plan sections it addresses |
| `x-authority` | always `none by itself`: a prompt is data until the owner adopts it; authority lives in `DECISIONS.md` |
| `x-context` | the context it assumes (§5.9) |
| `x-deliverables` | expected outputs |
| `x-created`, `x-updated` | dates (§5.10) |
| `x-runs` | one entry per run: date, host, model, effort, plan commit, result pointer, evidence, outcome |
| `x-related` | idea and decision IDs |

**Lifecycle.** captured → indexed → adopted (owner decision) → run, one or more times →
superseded or retired. Every run adds an `x-runs` entry; results go to evidence.

**Consequences** (§5.12). Necessary: stable IDs, text pointer + hash, status, run log, the authority
rule. Optional: a generated catalog view, a diff between prompt versions. Speculative: automatic
prompt tuning. Unnecessary: a separate prompt database.

### 5.9 Context planning — think and plan around contexts (proposed, [S8]; [S1], [S5], [S7] §17, §20)

Every agent run gets a **planned** context, not whatever happens to be loaded. Context is a designed
artifact with an owner, a budget, a source list and a freshness check.

**Who gets what**

| Actor | Must have | On demand | Not by default |
|---|---|---|---|
| Ideation agent | intent view, ideas inbox, plan, decisions, sources index | sources, graph overview | code detail; other tasks' working state |
| Implementation agent | `AGENTS.md`, session state + next action, pinned plan revision, task context package (§5.5) | full documents, source files | the ideas inbox; proposals not yet approved |
| Reviewer | requirement, acceptance criteria, diff, evidence, contracts | graph impact | the builder's reasoning or verdict hints (owner rule: the builder never briefs its own reviewer) |
| Product runtime LLM | the product's intelligence harness | knowledge retrieval | the development harness ([S1] two harnesses) |
| Local GPU worker | one item + one instruction | — | secrets; repo-wide context |
| Fresh or compacted session | layers L0–L2 | L3 | old chat |

**Layers.** L0 bootstrap: `AGENTS.md`, about 60 lines, always loaded by the host. L1 state: session
state, next action, blockers, about 500–900 words. L2 task package: the context builder's output for
this task, with a budget per task type. L3 depth: full documents, sources and code, read by path when
L2 is not enough. Budgets are `assumed` until measured (A7, A11).

**Plans declare their context.** ExecPlans get a `context:` block: which layers and which graph
queries the task needs, so a fresh agent rebuilds the same context.

**Runs record their context.** Each run stores a context manifest (files and their hashes) with its
evidence or prompt run. That makes runs reproducible and lets a check say "this decision was made on
old context" (§5.10).

**Compaction.** Only L1, the pinned plan revision and the latest manifest pointer must survive;
everything else can be rebuilt.

**Consequences.** Necessary: per-actor context templates, context manifests, measured budgets.
Optional: a context diff between two runs. Speculative: learned context selection.

### 5.10 Time — how update dates are used (proposed, [S8])

**Two clocks.**

1. **Content identity** (commit hash, file blob hash, source SHA-256) decides freshness. Machines
   compare identities, not dates.
2. **Calendar time** (ISO 8601 with UTC offset; date-only allowed in human logs) orders events,
   shows age, and triggers time-based checks for facts that change outside the repo.

| Record | Date fields | How the dates are used |
|---|---|---|
| Source | `captured` | order of inputs; the hash is its identity; never edited |
| Idea | `captured`, `triaged` | order only. A newer idea never overrides an older one by date; only an explicit `supersedes` link or an owner decision does |
| Decision | `decided`, `valid_from`, `superseded_by` | in force from its date until explicitly superseded; history kept |
| Plan | `plan_version`, `updated`, commit | agents pin by commit; `updated` is for people |
| Session state | `updated` (date-time) | behind when HEAD or changed files are newer than it (continuity kernel rule, §5.1) |
| Evidence | `observed_at`, `subject_version` (commit or blob hash), tool versions | **stale when the subject's hash changed**, whatever its age; age is only displayed |
| Graph edge | `source_version`, `extracted_at` | becomes `stale` when `source_version` ≠ current (§5.5) |
| Generated view | `generated_at`, `source_commit` | regenerate when its inputs changed since `source_commit` |
| External fact (stars, last push, upstream version, tool claims) | `checked` | expires after a TTL (OD-24); re-check before a decision relies on it (e.g. §5.7 data, checked 2026-12-04) |
| Upstream pin | `pinned_version`, `validated_on` | re-validate when the version changes on pull (§5.12) |
| Prompt | `x-created`, `x-updated`, run dates | which version an agent received |
| Knowledge doc | OKF `stale_after` | for knowledge with a known shelf life |

**Bitemporal claims** (owner `CLAUDE.md` §2): `valid_from` is when something became true in the
project; `recorded` is when it was written. They differ when a later session records an earlier
decision.

**Failure modes.** Clocks differ between machines, so order across machines by commits. Copying
files resets modification times, so prefer git over mtime. Hand-written "last updated" lines drift,
so generate them from git where possible. Store times with an offset; compare in UTC; a date-only
value means the start of that local day.

### 5.11 Record format — OKF records, generated tables (proposed, [S8]; [S7] §10)

Every authored record (idea, decision, prompt, requirement, knowledge unit, registry entry) becomes
one OKF v0.3 Markdown document with frontmatter. Tables such as `IDEAS.md`, `DECISIONS.md` and
registries become **generated views** of those records: one authoritative source per fact, many
views. [S7] §10 asks for exactly this: a few authoritative sources, several generated registry views.

- OKF core fields: `type`, `title`, `description`, `tags`, `status`, `superseded_by`,
  `stale_after`, `generated`, `verified`, `sources`. SEF-specific fields use `x-*` keys, which OKF
  preserves.
- Provenance per claim with `[^id]` footnotes matching `sources[].id`. Links are standard Markdown;
  never wikilinks.
- Typed graph edges come from frontmatter keys (for example `x-related`, `x-implements`); the
  architecture graph is compiled from the records as a derived snapshot (OD-23).
- Closed-world validation with the owner's `validate_okf.py`.
- The prompt index (§5.8) is the first bundle in this format. Moving ideas and decisions to records
  is a P0b step (OD-22).

### 5.12 Architectural consequence discovery (proposed, [S7]; [S8])

**Method.** For each important claim or decision, ask [S7] §8's questions: what must exist, what
needs a stable ID, what must be documented, what can be generated, what the LLM and the software must
each understand, what depends on it, what happens when it changes, what can go wrong, how it is
verified, how it is maintained, how a fresh agent finds and uses it, and what it costs in speed,
portability and compatibility. Classify each consequence as **necessary**, **optional**,
**speculative** or **unnecessary**. Record consequences as `implies` edges in the graph, not
automatically as new components: one decision often adds a responsibility to a part that already
exists. Stop refining when the important operational gaps are closed.

**Example 1 — "SEF has a CLI"** ([S7] §9).

| Class | Consequences |
|---|---|
| Necessary | an operation registry entry per supported command (ID, arguments, input/output contracts, side effects, exit codes, idempotency, platforms, permissions class read-only vs state-changing); help text generated from the registry; mapping to the upstream tool and its pinned version; a test per command |
| Optional | shell completion; extracting upstream command inventories from `--help` output or manifests |
| Speculative | a GUI |
| Unnecessary | wrapping every upstream command |

Keep five sets apart: the upstream tool's full inventory, commands SEF integrates, commands SEF
exposes, internal operations, experimental or unsupported operations.

**Example 2 — "pulling"** ([S8]). Three different pulls:

| Pull | Necessary | Optional | Unnecessary |
|---|---|---|---|
| **`git pull` / merge** of someone else's commits into a project | detect that HEAD moved since the last checkpoint (`SessionStart` compares the stored HEAD); re-index only changed files; mark evidence whose subject hash changed as stale (§5.10); run change analysis on incoming commits that touch the active plan's components and classify them like ideas (§5.6); note in session state "pulled N commits; affected: …" | a git `post-merge` hook that starts re-indexing; a summary of incoming changes per graph view | re-running all verification after every pull |
| **Upstream tool update** (new OpenSpec or Code Review Graph version) | pins move only on purpose; re-extract the tool's command inventory; diff it against SEF's supported operations; re-run that tool's integration test; update `validated_on`; flag the adapters, skills and docs that use changed commands ([S7] Scenario H) | a weekly "new upstream versions" line in `sef audit` | automatic upgrades |
| **Foundation update** (`sef upgrade` / `copier update`) | reviewed migration; local overrides kept; conflicts listed; snapshot ref before applying; `sef check` after (§5.4, A5) | a changelog digest per project | forced upgrades |

Pulling the SEF repo itself on another machine must keep install links and registry paths valid, so
no absolute paths are stored in records.

**Example 3 — "a prompt index exists"** (§5.8): IDs, text pointer + hash, status, run log and the
authority rule are necessary; a prompt database is not.

---

## 6. Project lifecycle on SEF-OS

From [S4] §7:

1. **Instantiate** the baseline.
2. **Define** goals, requirements, intended intelligence and user experience.
3. **Establish architecture**: ownership, semantics, interfaces, execution boundaries.
4. **Configure knowledge**: applicable knowledge types, relationships, operations.
5. **Implement** through durable plans and the development harness.
6. **Verify** actual behavior against project acceptance criteria.
7. **Evolve** knowledge, architecture and capabilities across sessions; upgrade the baseline.

---

## 7. [S1] mechanisms → where they live

Priorities are [S1]'s proposals for the `language` project, not measurements.

| Mechanism | [S1] | SEF-OS component |
|---|---|---|
| Authoritative project specification | 10 | `GOALS.md`, `governance/` |
| Requirement-to-implementation traceability | 10 | `development/TRACEABILITY.md` + `sef check` |
| Durable execution plans | 10 | `development/PLANS.md`, `active/` |
| Executable architecture boundaries | 10 | `contracts/` + project checks run by `sef check` |
| Operational intelligence bootstrap | 10 | project-specific product harness (slot in baseline for knowledge projects) |
| Evidence-backed acceptance ledger | 10 | `governance/CHECKLIST.md` + `development/evidence/` |
| Reproducible knowledge publishing | 10 | knowledge module: generated outputs rebuilt from authored sources only |
| Git recovery checkpoints | 9 | `sef snapshot` refs; local commits where authorized |
| Fresh-session preflight | 9 | `SessionStart` hook + `sef preflight` |
| Failure-to-improvement workflow | 9 | `FAILURES.md` → lessons → checks |
| Independent review at major boundaries | 9 | `verification` skill + `verifier` agent; the builder never briefs or narrows its own reviewer |
| Native compaction integration | 8 | `PreCompact` + `SessionStart(compact)` hooks |
| Automated continuation | 7 | later, bounded; Codex Goals are thread-scoped and do not replace repo state [S1] |
| Multi-agent orchestration | 4 | not now |

Workflow choices [S1] §8: prefer native Codex / Claude Code + repo-local harness + durable plans,
with independent review at boundaries. Avoid several agents editing one checkout (3/10), unbounded
loops (3/10) and one massive implementation prompt (2/10).

### [S5] subsystems → where they live

| [S5] subsystem | Contribution | SEF-OS component |
|---|---|---|
| Semantic kernel | ontology, taxonomy, typed references, shared meanings | `knowledge/` (OKF), `contracts/schemas/`, SKOS vocabularies (§5.2, §5.3) |
| Architecture intelligence | intended structure, ownership, interfaces, rationale | `ARCHITECTURE.md`, `contracts/`, decisions; as-designed view (§5.5) |
| Code intelligence | extracted implementation relationships | extractor adapters, reusing graft / codegraph (§5.5) |
| Graph engine | traversal, impact analysis, context views | SQLite index + context builder + graph commands (§5.5) |
| Planning engine | requirement-aware plans and task dependencies | ExecPlans + graph-informed planning (§5.3, §5.5) |
| Change management | reconcile evolving ideas with ongoing work | §5.6 |
| Operational knowledge engineering | new knowledge becomes discoverable and usable | `knowledge-integration` skill, OKF authoring contract (§5.2) |
| Agent harness | skills, autonomy, compaction recovery, execution rules | continuity kernel + skills + agents (§5.1, §5.2) |
| Evidence and acceptance | catch incomplete or superficial implementation | traceability, evidence view, as-observed view, `verification` skill (§5.3, §5.5) |
| Foundation distribution | template, portable skills, versioning, upgrades | §5.4 |

---

## 8. Existing assets and what happens to them

| Asset | Where (2026-12-04) | Proposed disposition |
|---|---|---|
| URCP | `~/Documents/universal-repository-control-plane`, `harness` CLI v0.1.0-alpha, last commit `b645ea5` | Take its ideas (authority order, revision-bound proof, context capsule, computed completion). Keep as an optional adapter. Not the kernel: heavy (Beads, control maps) and its own release gates 8–9 ("does it help a model?") are open. |
| claude-kr-kit | `~/.claude/hooks`, `~/.claude/scripts`; source only in `~/Downloads/claude-kr-kit.zip` | Absorb into kernel and library. Session logs become the journal role. |
| `language` contracts | `~/Documents/ChatGPT/language` | Generalize domain-independent parts into `baseline/governance/`. `language` becomes the first adopter through a role map, with no renames. |
| CPCS repo control | `cpcs-repo-control` skill | Generalize its slice loop into the `implementation` skill. |
| `polymath-bootstrap` (597 lines) | `~/.claude/skills` | Move repo-specific content into the polymath repo; skill becomes a pointer. |
| Global `CLAUDE.md` (+ 11 backups), `~/.codex/AGENTS.md` | home folders | Move to `global/` under git; links back. |
| Hooks `session_start.py`, `stop_gate.py`, `pre_tool_guard.py`, graft hooks | `~/.claude/hooks`, `~/.codex/hooks` | Keep running; add kernel hooks alongside; merge later. |
| Agents | `~/.claude/agents` | Move to `agents/`. |
| graft 0.18.0, codegraph, graphify | `/opt/homebrew/bin`, `~/.local/bin` | Candidate code-view and knowledge-view sources for the graph (§5.5). Evaluate before building an extractor. graft is in the P5 bake-off against Code Review Graph (OD-17). |
| Beads `bd` 1.3.0, Repomix | `/opt/homebrew/bin` | Already installed. Optional modules (OD-19, OD-21). |

---

## 9. Roadmap — each phase ends with proof

| Phase | Work | Done when (evidence) |
|---|---|---|
| **P0** Plan | This repo: plan, verbatim sources, ideas log, decisions, state. | Owner has reviewed; ideas keep arriving through `IDEAS.md`. **Done: the owner accepted the build contract (D-015…D-018); ideas still arrive.** |
| **P0b** Architecture package | Work through [S7]'s 24 deliverables in the order in §13; graph of SEF itself compiled from OKF records; ideas and decisions moved to records (OD-22). Planning only, no installs. | A14 passes; every deliverable is either written or listed as a gap with a reason. **Written 2026-12-04 (v0.5.0); the build followed it; component acceptance stays with the owner.** |
| **P1** Harness under git | Move skills, agents, hooks, scripts and global instructions into this repo; `install.py` links them back. | New Claude Code and Codex sessions start normally; `git log` tracks harness changes; uninstall restores the old layout. |
| **P2** Kernel v0 | `sef` (preflight, init, checkpoint, check, snapshot) + hooks for both hosts. | On a scratch repo: (a) 3+ edits → `Stop` blocks once; (b) forced compaction → `SessionStart` restores the next action; (c) a fresh session with no chat names the correct next action; (d) the same in Codex. |
| **P3** Baseline v1.0.0 | `baseline/` as a Copier template (OD-18), `foundation.toml`, governance templates, universal skills v0 in Agent Skills format; OpenSpec in the baseline if OD-16 is accepted. Pin every validated tool version. | A new repo initialized from Claude Code and from Codex with "Initialize this project using my foundation"; `sef check` passes; a fresh agent explains the repo correctly. |
| **P4** Adopt continuity | `language` (role map, no renames) + one more repo. Comes before the graph because compaction loss hurts now. | Another LLM resumes active work in `language` without this conversation ([S1] §9 step 4). |
| **P5** Graph v0 | Read the [S5] research; bake-off of graft vs Code Review Graph on one repo, keep one (OD-17); survey the rest (codegraph, graphify, URCP context, SCIP, Tree-sitter, Aider's repo-map design). One SQLite index with intent, architecture, code (Python), planning and evidence views; edge status on every edge; context builder; `overview`, `explain`, `relationships`, `consumers`, `impact`, `resume`, `gaps`. | On a real Python repo: `sef impact` on a schema change lists the consumers that `grep` / graft confirm, and lists none for an unrelated change (contrast); the context package stays within its budget; A11 comparison run. |
| **P6** Complete cycle | [S5] §11: new requirement → semantic contract → architecture → code → graph update → verification → fresh-session recovery. Then a new requirement arrives mid-implementation, entered with `sef change propose` (OpenSpec + SEF impact step). | A9 and A10 pass with evidence files. |
| **P7** Knowledge seed | 5–10 OKF concept cards (harness engineering, ExecPlan, traceability, compaction contract, reward hacking, two-harness rule, baseline upgrade, three views of truth, edge reliability). | `validate_okf.py` passes and `retrieval-eval` with real queries and negative cases shows the cards are found. A valid schema alone is not proof. |
| **P8** Audit + upgrade | Registry, weekly `sef audit --all`, `baseline-upgrade` skill. | Bump baseline to 1.1.0; the upgrade reaches an adopted repo; local overrides survive. |
| **P9** Observed view + learning | Execution view from structured logs or traces; `sef flow`, `sef drift`; FAILURES → lessons → checks. | A12 passes; one real recurring failure becomes a check that later catches it. |


### 9.1 Execution by Codex (I-073; accepted: D-015…D-018)

The owner's aim: "we are building the plan locally so codex can build it e2e autonomous and commit on
github for me". This plan is the spec and Codex is the builder. The contract is in
[development/CODEX_BUILD.md](development/CODEX_BUILD.md), and the ExecPlan rules are in
[development/PLANS.md](development/PLANS.md). In short:
- Codex runs one ExecPlan per `codex exec` run, inside this repo, under `workspace-write`.
- It commits each verified step on a `codex/` branch, scans for secrets, pushes, and opens a PR per ExecPlan.
- It stops at any failed gate. A step only the owner can do goes into `development/OWNER_STEPS.md` and never
  stops the build (D-026).

Nine blockers stood between the plan and an unattended run; `development/CODEX_BUILD.md` keeps the table as
history. The largest: every phase stopped for the owner by rule; 9 of the open decisions blocked phases; no
ExecPlans existed; P1, P4 and P8 write outside this repo; and the global Codex config gives full access with no
approvals, so each run used `-s workspace-write` (D-018). This builds SEF and ships nothing into it: D-012 and NG-3
still hold for SEF itself. Decisions: OD-31…OD-34, accepted as D-015…D-018. D-019 and D-020 settled the
phase-blocking decisions. The owner wanted the build finished in one day (I-074). P1's link step, P4, P8 and P9
still need the owner or real time: those steps are queued in `development/OWNER_STEPS.md` and never stopped the
build (D-026, I-077).

### 9.2 Build outcome (2026-12-06)

Codex finished all ten ExecPlans, EP-00…EP-09 (PRs #1–#10), in 23 bounded launcher runs. The launcher recorded no
security stop, and its restart test passed in all 7 launcher starts. Per-phase results are in
[README.md](README.md#what-each-phase-delivered). The end-to-end audit is
[development/REPO_AUDIT.md](development/REPO_AUDIT.md) (I-080).

| Proof | Result | Owner step |
|---|---|---|
| P2 kernel proofs (a)–(d) | Codex host passes; Claude host open | OS-3 |
| P3 initialization on both hosts | scratch initialization passes; real initialization open | OS-5 |
| P4 resume in `language` | patches prepared and checked on captured copies; not applied | OS-7, OS-8 |
| A9 complete cycle | partial: 5 of 6 frozen criteria; accepted by D-042 | OS-16 |
| A10 change during implementation | mechanical reconciliation and preservation proof | — |
| A11 graph earns its place | EP-05 voluntary CLI prompt: 0 graph calls; Per-Protocol forced-consumption `sef context` (`tools/eval_forced_graph.py`, I-084): 100% gold recall in 7 and 8 files (`-80.6%` and `-69.2%` vs 36 and 26 plain reads) and `-91.2%` tokens; graph stays optional | — |
| P7 retrieval | five verified topic cards mechanically promoted to `knowledge/_canon/` (`observed-launch-failures.md` held in `_drafts/` awaiting OS-20); `sef knowledge retrieve` fixes Q4 specificity ordering and Q6 canon-policy attachment (I-084, D-050) | OS-17 |
| A5 upgrade without overwrite | in-repo upgrade, preservation and undo verified; live upgrade not observed | OS-18 |
| A12 three views of truth | passes for the frozen mechanical contract; a later natural recurrence is still needed | OS-20 |

---

## 10. Acceptance criteria for SEF-OS itself

| ID | Criterion | Proof |
|---|---|---|
| A1 | Fresh-session development recovery | A new session (other model allowed) resumes the right next action from disk only. |
| A2 | Compaction survival | After forced compaction, the next action matches the state file without user help. |
| A3 | Bootstrap on both hosts | New project initialized in Claude Code and in Codex. |
| A4 | Knowledge extension | A new concept added through the documented workflow is found and used in a later, unrelated task ([S1] §9 step 6, generalized). |
| A5 | Upgrade without overwrite | Baseline upgrade applied; overrides intact. |
| A6 | Drift detection with contrast | Audit flags a deliberately stale repo and does not flag a fresh one. |
| A7 | No noticeable startup cost | Hooks add under ~1 s in a typical repo (`assumed` budget; owner to confirm). |
| A8 | Better than today before it becomes the default | Before SEF-OS replaces the current setup, run the same tasks both ways and compare recovery after compaction, correctness, time and tokens. Promote only if nothing gets worse. Adapted from [S1] §9 step 7 ("Compare against the original working workflow before promoting") and URCP release gate 9. |
| A9 | Complete cycle ([S5] §11) | New requirement → contract → architecture → code → graph update → verification, then a fresh session recovers the state correctly. |
| A10 | Change during implementation | A new requirement mid-slice is classified (§5.6), affected work is identified, unrelated progress is kept, and a reconciled plan revision is recorded. |
| A11 | The graph earns its place | On the same tasks, graph-assisted planning is at least as correct as plain file exploration with fewer files read or tokens; if not, the graph stays optional. |
| A12 | Three views of truth hold | A requirement whose modules exist but whose observed behavior disagrees is not marked `VERIFIED`. |
| A13 | Upstream tools pinned and proven | Each adopted upstream tool has a pinned version and a recorded integration run on this machine; no capability is claimed from installation alone. |
| A14 | The graph answers real questions | SEF's own architecture graph answers [S7] §24's questions (why does this component exist, which requirement does it fulfill, what changes if this contract changes, which documentation goes stale, which evidence supports completion, what remains unresolved) by query, each answer citing its sources. |

Evidence goes in `development/evidence/`. Mechanical checks passing does not prove a repo is
understood or well built; A1, A3 and A4 need real agent runs. [S1]
Progress is measured by working cycles, not by how many schemas, skills or graph views exist: one
proven complete cycle "would prove more than creating fifty schemas and twenty skills". [S5] §11

---

## 11. Open decisions (recommended pick first)

A row whose pick starts with **Decided (D-###)** was settled by the owner in
[development/DECISIONS.md](development/DECISIONS.md); it stays here for history, and the compiler marks it
`superseded`.

| ID | Question | Pick | Alternatives |
|---|---|---|---|
| OD-1 | Slug, short name, CLI | **Decided (D-019).** slug `semantic-engineering-foundation-os`; short name **SEF** (as [S5] uses it); CLI `sef`; full name stays per D-001; one recovery command named `sef resume` | short name SEF-OS; keep `sef preflight` |
| OD-2 | GitHub visibility | **Decided (D-016).** private; created only on owner's word | — |
| OD-3 | One repo or two | **Decided (D-019).** one repo (kernel + library + `baseline/`); separate template repo only if the GitHub button is wanted | OS repo + template repo |
| OD-4 | Project manifest format | **Decided (D-019).** `foundation.toml` (Python stdlib `tomllib`, no dependency) | YAML as in [S4] (needs PyYAML) |
| OD-5 | Project dev folder | `development/` ([S4]) | `docs/harness/` ([S3]) |
| OD-6 | Install method | symlinks | copies |
| OD-7 | Snapshot refs | **Decided (D-019).** on, keep last 20 | off by default |
| OD-8 | `Stop` threshold | **Decided (D-019).** 3 files changed since last state write | other number; time-based |
| OD-9 | OKF version | keep owner's OKF v0.3; record differences from the public OKF spec cited in [S4] before changing | adopt the public spec |
| OD-10 | Local path of this repo | `~/Documents/semantic-engineering-foundation-os` (`assumed`) | — |
| OD-11 | Skills for Codex | `.agents/skills/` holds files; `.claude/skills` links to it | two copies |
| OD-12 | Graph storage | one generated `graph.json` now (about 1,000 nodes compile in about a second); SQLite with typed nodes and adjacency records ([S5]) when one file is too large (pick changed in P0b) | graph database (deferred) |
| OD-13 | Code extraction | reuse graft / codegraph output first; add Tree-sitter or SCIP adapters only for gaps | build an own extractor |
| OD-14 | Contract format | YAML records validated against `architecture/graph/vocabulary.yaml`, the single schema authority; a JSON Schema is generated from it only if another tool needs one; the continuity kernel itself reads only the manifest (pick changed in P0b) | YAML or JSON with a hand-maintained JSON Schema ([S5]) |
| OD-15 | Order of graph work | after continuity is adopted (P4 before P5) | graph first, as [S5] §11 suggests |
| OD-16 | Change system in project repos | **Decided (D-019).** OpenSpec `changes/` + SEF impact step; `IDEAS.md` stays the inbox of this plan repo | SEF's own `IDEAS.md` format everywhere |
| OD-17 | Code graph tool | **Decided (D-020).** bake-off on one repo: graft (installed, already in hooks) vs Code Review Graph ([S6] pick); keep one | install both |
| OD-18 | Template and upgrade engine | **Decided (D-019).** Copier | own copy + diff logic in `sef` |
| OD-19 | Task tracking | **Decided (D-009).** ExecPlans / OpenSpec `tasks.md` for one agent at a time; Beads as an optional adapter once several agents work in parallel, trialled in P4 with Dolt auto-push off (`CQ-taskdb-no-autopush`) and a written boundary between task state and repo records (`CQ-taskdb-boundary`). [S9] recommends Beads first; CarryCtx only if SQLite becomes mandatory | Beads in the baseline from the start ([S9]) |
| OD-20 | Semantic modeling | the YAML vocabulary first; LinkML later only if it replaces the vocabulary as the single source (pick changed in P0b) | LinkML from the start |
| OD-21 | Optional modules | Import Linter, pre-commit, Structurizr, Repomix chosen per project | in every baseline |
| OD-22 | Record format | keep `IDEAS.md`, `DECISIONS.md` and the plan's tables hand-written as the authority; the compiler extracts them into the graph, so there is no second copy; prompts stay OKF records (pick changed in P0b) | move them into OKF records and generate the tables |
| OD-23 | Graph source and format | authored YAML under `architecture/graph/` (intent, architecture, operations, planning) plus existing Markdown tables and `x-documents` frontmatter; `architecture/graph/graph.json` and Mermaid views compiled from them by `tools/sef_graph.py` (pick changed in P0b) | nodes and edges as OKF record frontmatter; LinkML model |
| OD-24 | TTL for external facts | 30 days (stars, versions, upstream docs claims) | 7 days; none |
| OD-25 | Timestamp format | ISO 8601 with UTC offset; date-only allowed in human logs | UTC only |
| OD-26 | Evidence integrity | **Decided (D-019).** `check` re-runs a sample of evidence records and fails on a different exit code; git history shows hand edits | sign each record; trust the convention |
| OD-27 | Settle two source tensions | **Decided (D-010).** accept the proposed settlements: adopt upstream tools per responsibility as optional modules (S1 vs S6); keep the kernel to mechanics with the graph as one generated file (S3 vs S5). The third tension stays with OD-16 | settle each differently |
| OD-28 | Minimum Python for SEF tools | **Decided (D-011).** Python 3.11+ through `uv run` (needed for stdlib `tomllib`, see OD-4); the prototype stays 3.9-compatible until P3 | support 3.9 and use YAML for the manifest |
| OD-29 | Unattended execution (agent runner, scheduler) | **Decided (D-012).** not in SEF now (NG-3). If wanted after P6, an optional module that follows Symphony's SPEC.md (workspace manager, agent runner, reconciliation) over the chosen task tracker, accepted only when killing and restarting it neither duplicates nor loses work (`CQ-runner-restart-safe`) | adopt a runner now, as [S9]'s phases 3–6 suggest |
| OD-30 | Markdown search index | **Decided (D-013).** none until P7's retrieval evaluation shows a need; then QMD with keyword (BM25) search first, as a derived, rebuildable index | QMD from the start; embeddings first |
| OD-31 | Autonomous build by Codex: scope | **Decided (D-015).** bounded runs: one ExecPlan per `codex exec` run, stopping on any failed gate (no unbounded loop, NG-3); Codex writes only inside this repo and its scratch folders; P1's real link step, P4 and P8 stop for the owner; nothing of this ships in SEF (D-012 stands) | one unattended run through every phase, other repos included |
| OD-32 | GitHub delivery | **Decided (D-016).** private repo under the owner's account (OD-2), created once on the owner's word; Codex commits each verified step on `codex/<EP-id>`, runs `gitleaks`, pushes, and opens one PR per ExecPlan; CI runs `check` and the tests; the owner merges | Codex pushes to `main` after local checks; auto-merge when CI passes |
| OD-33 | Open decisions during runs | **Decided (D-017).** before a phase's run, the owner decides the decisions that block it (P2: OD-7, OD-8; P3: OD-3, OD-4, OD-18; P5: OD-17; intake: OD-16; all: OD-1); for any other, Codex uses the recommended pick as an `assistant` row and in the ExecPlan's Decision Log, and never writes `accepted` | stop at every open decision; let Codex pick everything |
| OD-34 | Sandbox for unattended runs | **Decided (D-018).** per run: `codex exec -C <repo> -s workspace-write -c sandbox_workspace_write.network_access=true`; the global config (`approval_policy = "never"`, `danger-full-access`) stays as the owner set it | run under the global full-access config |

---

## 12. How new ideas enter this plan

The owner has more ideas ([S4] owner note, `explicit`). This follows the change protocol in §5.6.

1. **Capture** the idea in [development/IDEAS.md](development/IDEAS.md) as `I-###` with date, source
   and the owner's words (verbatim when possible). Long inputs go to `sources/` as a new `S#`,
   copied byte-exact. A pasted prompt also gets a `PROMPT-###` entry in [prompts/](prompts/index.md) (§5.8).
2. **Classify** it: independent addition · critical correction · compatible extension · future
   possibility. Note the affected plan sections and phases.
3. **Triage** status: `captured` → `planned` (link the plan section), `parked`, or `rejected` (with reason).
4. **Revise** the plan only with an idea or decision ID; bump `plan_version` and add a change-log line.
5. Owner decisions go to `development/DECISIONS.md` as `accepted`.

---

## 13. Architecture package — the [S7] MASTER MISSION as a work program

[S7] is a prompt addressed to Claude (indexed as `PROMPT-003`). It asks for a 24-part architecture
package. It is planning work with no installs, so it runs as phase **P0b**, over several sessions.
Output goes to `architecture/`: Markdown per deliverable, the compiled graph (OD-23) and generated
views. §10 still applies: the package must stay compact, and working cycles count more than
artifact volume. A complete graph is not one diagram with every node; views stay small.
Consolidation reads every source, S1 onward: the newest description does not contain everything
valuable from earlier ones. [S7] §4, §24

**New concepts in [S7] beyond [S5] and [S6]** (ideas I-048…I-062):

- Eleven graph views: [S5]'s eight plus knowledge, documentation, and tool & operation views.
- A relationship vocabulary (requires, implements, fulfills, consumes, produces, constrains,
  complements, enables, extends, refines, validates, contradicts, supersedes, derives from,
  references, owns, documents, observes, affects), each with direction, valid endpoints,
  transitivity and traversal rules. `complements` never becomes `requires`; declared ≠ extracted.
  Relationships between knowledge concepts, between software components and between operations are
  kept as separate domains, even when they share a name.
- Four views of truth for adoption: as intended, as designed, as implemented, as observed.
- A command and operation registry with five sets (§5.12 example 1), kept in sync with upstream.
- Registry architecture: about 25 candidate registries, built from few authoritative sources as
  generated views (§5.11).
- Reverse engineering for existing repos without a rewrite.
- Documentation architecture (foundation, project, generated) and documentation capture driven by
  change impact, not by every edit.
- Planning depth proportional to risk, from product architecture to defect repair.
- Eight kinds of incoming change (new idea, clarification, new requirement, correction,
  architectural extension, breaking change, experimental proposal, future opportunity) and six
  responses (continue, integrate at a checkpoint, pause, revise the plan, preserve, ask the owner);
  approved revisions reach agents without pasted master prompts; worktrees.
- Fifteen dimensions per knowledge unit; one approved unit produces search, graph, capability and
  context views; research inventions never become authoritative automatically.
- More tools to evaluate: uv, Ruff, Pyright, pytest, Griffe, Lychee, Gitleaks, dependency auditing,
  OpenTelemetry, git worktrees, Codex Goals and hooks.
- A completion ladder: authored → implemented → integrated → verified → compatible → accepted,
  non-compensatory.
- Scenarios A–I and a final adversarial pass.

**Deliverables: status after P0b (v0.5.0)**

All 24 are written as drafts in [architecture/](architecture/index.md), an OKF bundle that passes
`validate_okf.py`. "Written" is the first rung only: nothing here is accepted until the owner says so.

| # | Deliverable | Where | Still open |
|---|---|---|---|
| 1 | Premise and narrative | `architecture/01-premise.md` | — |
| 2 | Knowledge and decision register | `architecture/02-register.md`, `register/register.yaml` (304 claims, quotes checked) | evidence gap E-1 |
| 3 | Architecture Intelligence Graph | `architecture/graph/graph.json` (generated, about 1,000 nodes) | code-graph adapter (`OD-17`) |
| 4 | Schema and vocabulary | `architecture/graph/vocabulary.yaml`, `03-graph.md` | vocabulary migration path |
| 5 | Views | `architecture/views/` (10 generated views incl. the [S7] §24 queries) | — |
| 6 | Gap analysis | `architecture/04-gap-analysis.md` | — |
| 7 | Architecture specification | `architecture/05-architecture.md` | — |
| 8 | Registry architecture | `architecture/06-registries-and-operations.md` | — |
| 9 | Command and operation architecture | `architecture/06-registries-and-operations.md` | Copier and OpenSpec syntax unverified |
| 10 | Upstream matrix | `architecture/07-upstream-matrix.md` | `OD-17` bake-off |
| 11 | Reverse engineering | `architecture/08-adoption-documentation-change.md` | steps 1, 3, 4, 6 not automated |
| 12 | Documentation architecture | same | — |
| 13 | Change capture and doc sync | same | diff mode, capture record |
| 14 | Code-planning workflow | `architecture/09-planning-ideation-knowledge-context.md` | — |
| 15 | Ideation and reconciliation | same | `OD-16`; notification needs P2 |
| 16 | Knowledge lifecycle | same | dimension fields unused until P7 |
| 17 | Context delivery | same | role-specific packages |
| 18 | Continuity and autonomy contracts | `architecture/10-continuity-distribution-governance.md` | hooks are P2 |
| 19 | Cross-platform distribution | same | Linux and Windows untested |
| 20 | Review and completion governance | same | `OD-26` evidence integrity |
| 21 | Implementation sequence | `architecture/11-roadmap.md` | — |
| 22 | Repository organization | `architecture/05-architecture.md` | `OD-3` |
| 23 | Scenarios A–I | `architecture/12-scenarios.md` | A, E, I are design only |
| 24 | Open decisions, risks, gaps | `architecture/13-open-items-and-adversarial.md` | — |

**Findings from P0b** (each is a node in the graph; `python3 tools/sef_graph.py gaps` lists them):

1. *Relation semantics change answers.* Without per-relation rules, `why` borrowed a dependent's
   reasons and one vocabulary change flagged dozens of unrelated consequences. Fixed with
   `reverse_leaf` and `origin_only`; both have regression tests.
2. *Upstream commands must be read, not remembered.* Gitleaks 8.30.1 has no `detect` command. A
   generic `--help` parser found 0–3 commands for tools that list 18–47; parsing is per format.
3. *Tools carry side effects.* graft has a `telemetry` command, its `init` writes hooks into agent
   configs, it is 12 minor versions behind, and its hook injected another repository's results into
   this session.
4. *Three code-graph tools are already installed* (graft, codegraph, graphify) and S6 proposed a
   fourth. `OD-17` must pick one.
5. *Python 3.9.6 on this Mac* has no `tomllib`; a TOML manifest needs 3.11+ (`OD-4`, new `OD-28`).
6. *Local-model extraction over-splits and editorializes owner text* (S2's 104 words became 22
   claims; one editorial claim). Quotes are checked by code and owner items curated by hand.
7. *Session events the design had missed*: an approval given in a forked session, a prompt sent
   to the wrong project and withdrawn, a re-send differing by one blank line. Each became a
   consequence (`CQ-intake-*`).
8. *Evidence can be hand-edited* (`OD-26`), and covers only the subjects listed when it ran.
9. *The extractor silently ignored tags on class methods*; fixed, with a test.
10. *Three source tensions* have proposed settlements awaiting the owner (`OD-16`, `OD-27`).
    Update v0.7.0: the owner settled two of them (D-010) and the S9 vs NG-3 tension (D-012);
    `OD-16` holds the last.
11. *The most important assumption* is that agents read and follow the records. It is unmeasured;
    A8 and A11 gate adoption.

**Evidence gap E-1.** [S7] cites commands (`sef adopt`, `sef doctor`, `sef understand`,
`sef idea`, `sef review`, `sef status`, `sef capture`, `sef docs sync`) and tools (uv, Ruff,
Pyright, Griffe, Lychee, Gitleaks, OpenTelemetry) from conversation turns that are not in
`sources/`. Until that conversation is exported into `sources/`, deliverable 2 marks these
"referenced in S7, source missing".

---

## 14. Change log

| Version | Date | Change | Refs |
|---|---|---|---|
| 0.1.0 | 2026-12-04 | First plan from S1–S4. Name accepted. Coverage pass against S1 and S4 added rationale and assumptions to session state, and acceptance A8. | D-001, D-002, I-001…I-019 |
| 0.2.0 | 2026-12-04 | Added [S5]: Architecture Intelligence Graph (§5.5), change management (§5.6), goals G8–G10, [S5] subsystem map, roadmap P4–P9 reordered, acceptance A9–A12, OD-12–OD-15, OD-1 short name SEF. §5.1 renamed continuity kernel. Coverage pass against S5 added the "working cycles, not artifact count" note to §10. | I-020…I-031 |
| 0.3.0 | 2026-12-04 | Added [S6]: §5.7 upstream reuse (candidates checked with `gh api`, SEF-owned layer, one schema authority, `sef init` / `change propose` / `resume`), OpenSpec under §5.6, Copier under §5.4, Agent Skills format, three principles, A13, OD-16…OD-21, P3/P5/P6 updated. Install commands recorded, not run. Coverage pass against S6 added Code Review Graph's accuracy limits and the no-guarantee note. | I-032…I-042 |
| 0.4.0 | 2026-12-04 | Added [S7] and [S8]: §5.8 prompt index, §5.9 context planning, §5.10 how dates are used, §5.11 OKF records with generated tables, §5.12 consequence discovery with worked examples (CLI, pulling, prompt index), §13 architecture package work program and evidence gap E-1, phase P0b, A14, OD-22…OD-25, two principles. `prompts/` bundle started. Coverage pass against S7 added six rules (owner corrections win, intent not rewritten to fit code, separate relationship domains, compact views, read all sources, no forced stack). | I-043…I-062 |
| 0.5.0 | 2026-12-04 | P0b written: `architecture/` OKF bundle with the 24 [S7] deliverables (documents 01–13, index, log); register of 304 claims with code-checked quotes; vocabulary 0.1.0; authored intent, architecture, operations and planning records; `tools/sef_graph.py` (compile, check, show, why, impact, context, gaps, ladder, evidence run) with 23 tests; generated views incl. the [S7] §24 queries; inventories for 8 tools; evidence recorded by `evidence run`. §13 status table and findings replaced the gap table. OD-26…OD-28 added. Recommended picks of OD-12, OD-14, OD-20, OD-22, OD-23 changed to match what was built (JSON graph file; vocabulary as the only schema; Markdown tables stay authoritative and are extracted, not moved). §5 points to the package. | I-063, I-064 |
| 0.6.0 | 2026-12-04 | Added [S9] (compose an agent control plane from existing repos): source captured; 42 register claims (quotes checked by code; 1 malformed item dropped, 1 rejected, 2 relabelled); 8 repos checked with `gh api`, READMEs, Symphony's SPEC.md and `bd` 1.3.0; §5.7 table of verdicts; OD-19 pick refined (Beads trial in P4, auto-push off); OD-29 unattended execution and OD-30 Markdown search added; tension S9 vs NG-3 recorded. | I-065…I-072 |
| 0.7.0 | 2026-12-04 | Owner approved the recommendations after the S9 report: OD-19, OD-27, OD-28, OD-29, OD-30 decided as picked (D-009…D-013); S9 tool verdicts accepted (D-014). OD-26 held back: the report's one-line summary of it did not match its §11 pick. Compiler: an accepted decision row that says "Settles OD-n" marks OD-n `superseded` and inherits its `affects` and `implies` edges; citations like [S9] are kept as text in titles. v0.5.0 + v0.6.0 committed (D-008). | D-008…D-014 |
| 0.8.0 | 2026-12-04 | Owner input I-073: Codex is to build the plan end to end, unattended, and commit to GitHub. Added §9.1, `development/CODEX_BUILD.md` (9 blockers, proposed run contract, phase autonomy, EP-00 smoke test) and `development/PLANS.md` (ExecPlan rules, cookbook format); OD-31…OD-34. Checked: Codex CLI 0.157.1 flags and features, `workspace-write` and network behaviour in Codex's source, `gh` scopes, `gitleaks` over history (no leaks). | I-073 |
| 0.9.0 | 2026-12-04 | Owner accepted the Codex build contract (D-015…D-018) and the picks for every phase-blocking decision plus OD-26 (D-019, D-020); all four source tensions are settled. Commit, private repo and first push authorized (D-021). AGENTS.md and SESSION_STATE rewritten to the contract; EP-00 (prove the loop) written; I-074: finish the build today. | D-015…D-021, I-074 |
| 0.10.0 | 2026-12-05 | EP-00's first Codex run was blocked: `workspace-write` keeps `.git` read-only (Codex protects hooks on purpose). Owner chose "auto by codex" (D-022, I-075): `--add-dir <repo>/.git` (write access verified), and the launcher `development/codex_build.py` runs ExecPlans one after another with integrity, check, progress and push safeguards, plus the restart test (7 tests against a fake Codex). Branches stack, so the build never waits for a merge. | D-022, I-075 |
| 0.11.0 | 2026-12-05 | EP-00 done (PR #1, CI passing; restart test passed in EP-01). EP-01 stopped on its own test bug; owner approved the fix and the rule (D-024). Owner writing format made a hard rule (D-025, I-076). | D-024, D-025, I-076 |
| 0.12.0 | 2026-12-05 | EP-01 delivered its in-repo work (PR #2), then the build stopped at P1's owner-only link step because P2 required all of P1. Owner: owner steps must not stop the build (D-026): they go into `development/OWNER_STEPS.md`, and each phase needs only the previous phase's in-repo deliverables. | D-026, I-077 |
| 0.13.0 | 2026-12-06 | The build finished: EP-00…EP-09 are done (PRs #1–#10). Owner: analyze the repo end to end, fix it and finish its documentation (I-080). Updated the status block, the P0 and P0b status, §9.1 tense, and added §9.2 build outcome. No goal, acceptance criterion or decision changed. | I-080, D-048 |
| 0.13.1 | 2026-12-06 | The PR stack is merged to `main` in order, on the owner's word: "merge them all in order" (OS-1). The status block says so. No goal, criterion or decision changed. | OS-1 |
| 0.14.0 | 2026-12-06 | Owner: make this repo the skill hub, then "Yes, build and link" (I-081). Added the growth paragraph to §5.2 and the hub worktree to §5.4. The hub commands are `status`, `add`, `sync` and `save`; `install.py` links new bindings and skips home paths owned by other repositories (D-049). No goal or acceptance criterion changed. | I-081, D-049 |
| 0.15.0 | 2026-12-06 | Owner: "i need a elite ideation skill created for this repo" (I-082, S10). Added the `ideation-session` skill to the hub, one shared copy for `~/.claude/skills` and `~/.agents/skills`, and a sentence on it to §5.2. No goal, criterion or decision changed. | I-082 |
| 0.16.0 | 2026-12-09 | Owner: "i dont want things to be centered only on my approving but fix what you recoomned" (I-084, D-050). Added `kernel/knowledge.py` (`sef knowledge census`, `verify`, `promote`, `retrieve`), bridged OKF tiers and source-hash staleness into `kernel/graph.py` (`sef index` and `sef gaps`), updated `baseline-upgrades.md` to EP-08 as-built, mechanically promoted the five verified topic cards to `knowledge/_canon/` while holding `observed-launch-failures.md` (`x-awaiting: OS-20`) in `_drafts/`, added `architecture/14-mechanical-promotion-and-counters.md`, and measured Per-Protocol forced-consumption A11 packets (`tools/eval_forced_graph.py`, `development/evidence/forced-a11/receipt.json`). | I-084, D-050 |
| 0.17.0 | 2026-12-10 | Owner: "do we have typed fields for it to free text concepts to be used in code ??" and "ok a it is." (I-085, D-051). Added closed-world `type: Schema` slot validation (`int`, `float`, `bool`, `str`, `enum`, `list`, `dict`, `node_ref`, `card_ref`), typed `x-relations` edges (including SKOS `broader`/`narrower`/`related`), `sef knowledge export`, and Python `load_concepts()` / `get_concept()`; promoted `SCHEMA-engineering-policy` and `POL-continuity-thresholds` into `knowledge/_canon/`. | I-085, D-051 |
| 0.18.0 | 2026-12-20 | Owner asked for a dynamic RDF/OWL/SHACL temporal semantic layer that bridges declared plans against live code and session checkpoints (I-086). Added `ontology/sef.ttl`, `ontology/shapes.ttl` and `kernel/semantic.py`. `sef check` and `sef resume` read the reasoned graph. `sef semantic` compiles, validates, queries and traces impact. | I-086 |
