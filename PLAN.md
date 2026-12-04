---
id: PLAN
title: Semantic Engineering Foundation OS — Plan
status: draft
plan_version: 0.1.0
updated: 2026-12-04
sources: [S1, S2, S3, S4]
---

# Semantic Engineering Foundation OS (SEF-OS) — Plan

> **Status: PLANNING.** Nothing in this plan is built yet. Only entries marked `accepted` in
> [development/DECISIONS.md](development/DECISIONS.md) are owner decisions. Everything else here is a
> proposal until the owner accepts it. More ideas are coming; they enter through
> [development/IDEAS.md](development/IDEAS.md) (see §12).

**How to read claims.** Each claim names its source (`[S1]`–`[S4]`, see [sources/INDEX.md](sources/INDEX.md)).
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

The universal layer governs **how systems are built and maintained**. It never dictates **what a
project does**. The knowledge architecture is reusable; the knowledge itself is project-specific. [S4]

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

**Non-goals**

- Not a product runtime. A project's own intelligence (for example the `language` directing core) stays in that project. [S1]
- No giant `AGENTS.md`. OpenAI reported a massive one became counterproductive. [S1]
- No multi-agent orchestration framework now ([S1] rates it 4/10) and no unbounded continuation loop ([S1] rates a Ralph-style loop 3/10).
- No fixed taxonomy for all projects. OKF gives the format; each project gives its vocabulary. [S4]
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

```
            ┌─────────────────────── SEF-OS repo (private, GitHub) ───────────────────────┐
            │  kernel/      hooks + `sef` CLI     (always on, deterministic, no LLM)        │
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

### 5.1 Kernel — the always-on continuity harness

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
| `sef preflight` | Fresh-session recovery summary (what the `SessionStart` hook prints). |
| `sef init` | Install the baseline into a new or existing repo. Detects existing state systems and maps roles instead of creating competing files. |
| `sef checkpoint` | Mechanical capture + snapshot on demand. |
| `sef check` | Closed-world checks: required sections present and non-empty; traceability rows point at real files; `VERIFIED` rows have existing evidence; README tree current. Checks structure and references only, never prose quality. |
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

Skills are stored once and exposed to both hosts: Codex reads repo skills from `.agents/skills/`
([S4]); Claude Code reads `.claude/skills/`, which links to the same folder. (`inferred`; confirm in P1.)

**Agents.** `builder`, `verifier`, `kr-librarian`, `oss-scout`, `cpcs-stage` move under `agents/`.

**Global instructions.** `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` move to `global/` under git;
`install.py` links them back. Git history replaces the `.bak` copies.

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
canon in `_canon/` and drafts in `_drafts/`.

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
`decisions`, `next_action`, `verification.required`, `stop_conditions`.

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
- **New projects.** `sef init` copies `baseline/` (works offline and on existing repos). A GitHub
  template repo ([S4] §3) is optional, for the "Use this template" button.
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

- **Upgrades.** The `baseline-upgrade` skill and `sef upgrade` compare the installed baseline with
  the new one, classify each change (safe / needs review / conflicts with an override) and propose a
  migration. They never overwrite project overrides.
- **Registry and audit.** `registry.toml` lists adopted repos. A weekly scheduled `sef audit --all`
  reports stale state, failing checks and old baseline versions (fixes "not updated").
- **Learning loop.** Project `FAILURES.md` → OS `knowledge/lessons/` → a kernel check when the same
  failure recurs. [S1] rates failure-to-improvement 9/10.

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

---

## 9. Roadmap — each phase ends with proof

| Phase | Work | Done when (evidence) |
|---|---|---|
| **P0** Plan | This repo: plan, verbatim sources, ideas log, decisions, state. | Owner has reviewed; ideas keep arriving through `IDEAS.md`. **In progress.** |
| **P1** Harness under git | Move skills, agents, hooks, scripts and global instructions into this repo; `install.py` links them back. | New Claude Code and Codex sessions start normally; `git log` tracks harness changes; uninstall restores the old layout. |
| **P2** Kernel v0 | `sef` (preflight, init, checkpoint, check, snapshot) + hooks for both hosts. | On a scratch repo: (a) 3+ edits → `Stop` blocks once; (b) forced compaction → `SessionStart` restores the next action; (c) a fresh session with no chat names the correct next action; (d) the same in Codex. |
| **P3** Baseline v1.0.0 | `baseline/`, `foundation.toml`, governance templates, universal skills v0. | A new repo initialized from Claude Code and from Codex with "Initialize this project using my foundation"; `sef check` passes; a fresh agent explains the repo correctly. |
| **P4** Adopt | `language` (role map, no renames) + one more repo. | Another LLM resumes active work in `language` without this conversation ([S1] §9 step 4). |
| **P5** Knowledge seed | 5–10 OKF concept cards (harness engineering, ExecPlan, traceability, compaction contract, reward hacking, two-harness rule, baseline upgrade). | `validate_okf.py` passes and `retrieval-eval` with real queries and negative cases shows the cards are found. A valid schema alone is not proof. |
| **P6** Audit + upgrade | Registry, weekly `sef audit --all`, `baseline-upgrade` skill. | Bump baseline to 1.1.0; the upgrade reaches an adopted repo; local overrides survive. |
| **P7** Learning loop | FAILURES → lessons → checks. | One real recurring failure becomes a check that later catches it. |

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

Evidence goes in `development/evidence/`. Mechanical checks passing does not prove a repo is
understood or well built; A1, A3 and A4 need real agent runs. [S1]

---

## 11. Open decisions (recommended pick first)

| ID | Question | Pick | Alternatives |
|---|---|---|---|
| OD-1 | Slug, short name, CLI | `semantic-engineering-foundation-os`, SEF-OS, `sef` | `sefos` |
| OD-2 | GitHub visibility | private; created only on owner's word | — |
| OD-3 | One repo or two | one repo (kernel + library + `baseline/`); separate template repo only if the GitHub button is wanted | OS repo + template repo |
| OD-4 | Project manifest format | `foundation.toml` (Python stdlib `tomllib`, no dependency) | YAML as in [S4] (needs PyYAML) |
| OD-5 | Project dev folder | `development/` ([S4]) | `docs/harness/` ([S3]) |
| OD-6 | Install method | symlinks | copies |
| OD-7 | Snapshot refs | on, keep last 20 | off by default |
| OD-8 | `Stop` threshold | 3 files changed since last state write | other number; time-based |
| OD-9 | OKF version | keep owner's OKF v0.3; record differences from the public OKF spec cited in [S4] before changing | adopt the public spec |
| OD-10 | Local path of this repo | `~/Documents/semantic-engineering-foundation-os` (`assumed`) | — |
| OD-11 | Skills for Codex | `.agents/skills/` holds files; `.claude/skills` links to it | two copies |

---

## 12. How new ideas enter this plan

The owner has more ideas ([S4] owner note, `explicit`).

1. Capture first: add the idea to [development/IDEAS.md](development/IDEAS.md) as `I-###` with date,
   source and the owner's words (verbatim when possible). Long inputs go to `sources/` as a new `S#`.
2. Triage: `captured` → `planned` (link the plan section), `parked`, or `rejected` (with reason).
3. Change the plan only with an idea or decision ID, and add a line to the change log.
4. Owner decisions go to `development/DECISIONS.md` as `accepted`.

---

## 13. Change log

| Version | Date | Change | Refs |
|---|---|---|---|
| 0.1.0 | 2026-12-04 | First plan from S1–S4. Name accepted. Coverage pass against S1 and S4 added rationale and assumptions to session state, and acceptance A8. | D-001, D-002, I-001…I-019 |
