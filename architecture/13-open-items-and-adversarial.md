---
type: Architecture
title: "Unresolved decisions, risks, assumptions, evidence gaps, and the adversarial pass"
description: "Deliverable 24 and S7 §25: what is still open, SEF's limitations and proposed compatibility guarantees, and the seventeen adversarial questions with the refinements they caused."
tags: [sef, architecture, risks, adversarial]
status: draft
generated: false
verified: false
created: "2026-12-04"
updated: "2026-12-06"
sources:
  - id: S1
    title: "Harness engineering proposal"
    url: ../sources/2026-12-04_S1_harness-engineering-proposal.md
  - id: S7
    title: "Master mission"
    url: ../sources/2026-12-04_S7_master-mission-architecture-intelligence.md
  - id: S9
    title: "Compose an agent control plane (external proposal)"
    url: ../sources/2026-12-04_S9_compose-agent-control-plane-proposal.md
x-deliverables: [D24]
x-documents: [RK-agents-ignore, RK-complexity, RK-record-rot, RK-model-extraction, RK-hook-noise, RK-upstream-churn, RK-host-dependence, RK-tool-overlap, RK-evidence-forgery, RK-fork-divergence, RK-e1-missing-source, RK-plan-size, RK-python-env, CQ-evidence-tamper, CQ-vocab-migration, CQ-evidence-subjects, RK-orchestration-creep, CQ-taskdb-no-autopush, CQ-taskdb-boundary, CQ-runner-restart-safe, OD-31, OD-32, OD-33, OD-34, RK-full-access-unattended, RK-agent-self-acceptance, RK-autonomous-drift, CQ-execplan-per-phase, CQ-ci-check-and-tests, CQ-secret-scan-before-push, CQ-codex-sandbox-per-run, CQ-owner-gates-in-runs, RK-git-write-escalation]
---

# Open items and adversarial pass

> **As built (2026-12-06).** This chapter is the P0b design record of 2026-12-04. Where the build
> (EP-00…EP-09) changed a present-tense statement, an *As built* note follows it. The
> [as-built map](index.md#as-built-2026-12-06) shows where each part now lives.

[^S7] §25: "Do not conceal unresolved questions behind architectural sophistication." Everything
below is also queryable: `python3 tools/sef_graph.py gaps` lists open decisions, risks, uncovered
consequences, unverified integrations and source tensions.

## Unresolved decisions

`PLAN.md` §11 holds 34 decisions with a recommended pick each. The owner decided 19 (D-009…D-020); 15 are
open and none of them blocks a phase:

| ID | Question | Blocks |
|---|---|---|
| — | Every phase-blocking decision is settled: `OD-1`, `OD-3`, `OD-4`, `OD-7`, `OD-8`, `OD-16`, `OD-18`, `OD-26` (D-019); `OD-17` by bake-off (D-020); `OD-2`, `OD-31`…`OD-34` (D-015…D-018) | nothing |

Decided by the owner after the S9 report: `OD-27` (both tension settlements accepted, D-010), `OD-29`
(no unattended execution in SEF now; an optional module after P6 at most, D-012) [^S9], `OD-19` (Beads only
as an optional P4 trial with auto-push off, D-009), `OD-28` (D-011) and `OD-30` (D-013). `OD-26` was held back once (the
report's one-line summary of it was wrong) and then accepted with its real pick (D-019).

P0b changed the recommended picks of `OD-12`, `OD-14`, `OD-20`, `OD-22` and `OD-23` to match what
was built (one JSON graph file; the vocabulary as the only schema; Markdown tables stay the
authority and are extracted, not moved). The plan's change log records each change and its reason.

## Risks

| ID | Severity | Risk | Mitigation |
|---|---|---|---|
| `RK-agents-ignore` | high | Most important assumption: agents read and follow the records and context packages. | Measure (A8, A11) before SEF becomes the default; hooks inject the minimum. |
| `RK-complexity` | high | Graph and registry creep beyond what one owner can keep true. | Few authored sources; everything else generated; `gaps`; this pass each phase. |
| `RK-record-rot` | high | Agents stop updating records; the graph describes an old system. | Stop hook and `check` fail on stale state; evidence stale by hash. |
| `RK-model-extraction` | medium | Local-model extraction misgroups or editorializes (observed). | Quotes checked by code; owner items curated; output `inferred`. |
| `RK-hook-noise` | medium | Hooks inject irrelevant context (observed: another repo's results). | Scope by project root; budget per hook. |
| `RK-upstream-churn` | medium | Tools rename, move or drop commands (observed: redirects, missing `detect`). | Pins, inventories, check on compile, 30-day TTL. |
| `RK-host-dependence` | medium | Design depends on a hook one host lacks. | Host-independent contract; PreCompact optional. |
| `RK-tool-overlap` | medium | Three code-graph tools installed, a fourth proposed. | `OD-17` bake-off; keep one. |
| `RK-evidence-forgery` | medium | Evidence edited by hand or invented. | Only `evidence run` writes it; `OD-26`. |
| `RK-fork-divergence` | medium | Forked sessions hold approvals the main session does not see (observed). | Record approvals with session; reconcile on return. |
| `RK-e1-missing-source` | medium | S7 cites conversation turns not in `sources/`. | Owner exports them; until then marked source-missing. |
| `RK-plan-size` | low | `PLAN.md` is about 11,000 words. | This package carries the design; context packages load slices. |
| `RK-orchestration-creep` | medium | Adding unattended execution turns SEF into the framework NG-3 rules out. D-012 (`OD-29`): an optional module after P6 at most, with a restart test. |
| `RK-small-upstreams` | low | Several S9 candidates have tiny adoption (1, 11, 28 stars). | Reference only; never a dependency without a bake-off and license check. |
| `RK-python-env` | low | System Python differs across machines. | `uv run` with a pinned Python. |
| `RK-full-access-unattended` | high | The global Codex config (approval `never`, `danger-full-access`) lets an unattended run write anywhere. | `OD-34`: per-run `workspace-write`. |
| `RK-agent-self-acceptance` | high | An agent writes an `accepted` decision row itself; the compiler cannot tell who wrote it. | `OD-32`: the owner merges each PR; new `accepted` rows show in the diff. |
| `RK-git-write-escalation` | high | With `.git` writable (D-022) an agent could plant a hook or git config that runs outside the sandbox. | The launcher hashes hooks, security-relevant config and itself around every run and stops on change. |
| `RK-autonomous-drift` | medium | Long unattended runs drift from intent while every check passes. | `OD-31`: bounded runs, one PR per ExecPlan, adversarial pass per phase. |

## Assumptions (provenance: assumed)

1. Agents read and follow records and context packages (the most important one; see question 17).
2. Records are kept current by the owner or by agents under the Stop gate.
3. One JSON graph file serves a typical project (about 1,000 nodes compile in about a second).
4. Hooks fit in about one second at startup (acceptance A7; owner to confirm the budget).
5. Codex hooks behave like Claude Code's for the four events SEF uses (inferred from `hooks.json`;
   not exercised by SEF).
6. Upstream facts checked on 2026-12-04 hold for 30 days.

## Evidence gaps

| Gap | Effect |
|---|---|
| E-1: conversation turns cited by S7 are missing from `sources/` | some claims cannot be traced to a quote |
| No run on Linux or Windows | portability is design only. *As built:* CI runs the suites on Linux; the live host proofs ran on macOS; Windows is untested. |
| SEF hooks not built; Codex hooks not exercised | continuity claims are design only. *As built:* EP-02 built the hooks; Codex live proofs pass; Claude live proofs are open (OS-3). |
| A11 (graph earns its place) not measured | the graph stays optional until it is. *As built:* EP-05 measured it: no graph-assisted savings, so the graph stays optional. |
| graft vs Code Review Graph not compared | `OD-17` open. *As built:* the EP-05 bake-off picked Code Review Graph 2.4.0 (D-031 under D-020). |
| Copier and OpenSpec not installed | their integrated commands are unverified gaps. *As built:* both are pinned, and their integrated commands verify against inventories (I-080). |
| Evidence covers the prototype only | see the [evidence view](views/evidence.md). *As built:* evidence covers every ExecPlan. |

## Limitations of SEF (S7 §12)

- **One repository per graph.** No cross-repository edges; a fleet audit reads graphs one by one.
- **Python-only code extraction** in the prototype (`ast`). Other languages need the code-graph tool.
- **Evidence can be forged** by editing `evidence.yaml` by hand (`CQ-evidence-tamper`, `OD-26`).
- **Evidence covers only the subjects listed when it ran.** A test that depends on an unlisted file
  does not go stale when that file changes (`CQ-evidence-subjects`, new).
- **Nothing is enforced yet.** The rules are checks you run; hooks that run them come in P2. *As built:* the
  P2 hooks (EP-02) run the continuity checks in projects that adopt the kernel; this repo runs its checks in CI.
- **Wrong intent is not detected by code.** Code finds disagreement between intent, design,
  implementation and evidence, and contradictions between sources. Whether the intent itself is
  right stays with the owner.
- **Model-made statements are summaries.** Only quotes are exact.

## Proposed compatibility guarantees (S7 §12)

| Surface | Guarantee |
|---|---|
| Vocabulary | Semantic versions. Minor: add a kind, relation or optional field. Major: change a meaning or remove something, with a migration (`CQ-vocab-migration`, not built). |
| `graph.json` | Carries the vocabulary version; a consumer refuses an unknown major version. |
| Authored record formats | Change only with a migration; never silently. |
| Public `sef` commands | Flags, output fields and exit codes stable from 1.0. |
| Internal commands (`tools/sef_graph.py`) | No guarantee before 1.0. |
| Generated views | No format guarantee; always regenerate. |
| Baseline | Semantic versions; an upgrade never overwrites project decisions or local overrides. |

# Adversarial pass (S7 §25)

Each question gets an answer, the weakness it exposed, and what changed. "Open" means the weakness
stays and is tracked.

| # | Question | Answer | Weakness found | Change made |
|---|---|---|---|---|
| 1 | Unnecessarily complex? | Partly. 26 kinds, 22 relations, 13 components and 25 registries is a lot for one owner. But components are responsibilities, not packages: one 1,260-line script implements compiler, queries and evidence today, and only 6 registries are authored. | The count alone can scare adopters away. | Minimum adoption defined (question 5); `RK-complexity` kept high; the graph stays optional until A11 is measured. |
| 2 | Duplicates upstream functionality? | Code structure, templates, secret scanning and change records are delegated (one tool each after `OD-16`, `OD-17`). SEF owns the vocabulary, traceability, ladder and reconciliation. No tool checked does these together. | graphify partly overlaps the knowledge view; three code-graph tools overlap each other. | graphify deferred as a knowledge-view candidate; `OD-17` bake-off. |
| 3 | Excessive registries needing manual sync? | No: 6 authored, the rest generated, extracted or observed; `check` fails on a stale generated file. | Authored YAML under `architecture/graph/` is still hand-maintained. | Per-registry invalidation rules written ([registries doc](06-registries-and-operations.md)). |
| 4 | Forces agents to read too much? | A context package for `C-intake` is 16 items, about 640 tokens. | `PLAN.md` itself grew to about 11,000 words. | Design moved into this package; PLAN keeps roadmap and decisions (`RK-plan-size`). |
| 5 | Can a simple project adopt only what it needs? | Yes by design. Minimum: `AGENTS.md`, `development/SESSION_STATE.md`, kernel hooks. Graph, intake and knowledge are modules. | Module boundaries are not yet in the manifest (`OD-21`). | Open. |
| 6 | Can the foundation adopt an existing project? | `W-adopt`: role map, no renames, extraction, baseline evidence, drift. This repo runs the extraction and gap steps on itself. | Steps 1, 3, 4 and 6 not automated. | Open (P4). |
| 7 | Can a new agent understand its responsibilities? | `AGENTS.md` reading order, session state with the owner contract, context packages. This session resumed after a compaction from a summary plus the repo. | Not measured with an unfamiliar agent and brief (A1). | Open (P4). |
| 8 | Can the owner add ideas without disrupting work? | Yes: capture always, plan changes only by approved revision. Done by hand for every input here, including a withdrawn prompt and near-duplicate re-sends. | Notification of running agents needs the kernel. | `withdrawn` kind and near-duplicate rule added (`CQ-intake-*`). |
| 9 | Can code changes invalidate accepted evidence? | Yes: subject hashes; tested. | Only listed subjects are hashed. | `CQ-evidence-subjects` added (derive subjects from imports); open. |
| 10 | Can it tell intent from incorrect implementation? | Yes: four separate views; intent is never rewritten to fit code; the ladder and `gaps` show disagreement. | Wrong intent itself is not detectable by code. | Stated as a limitation; source contradictions surface as gaps. |
| 11 | Can docs be regenerated without overwriting authority? | Yes: generated files are marked and rebuilt; authored files are never rewritten; `check` catches hand edits to generated files. | — | — |
| 12 | Can a new operation become discoverable? | An operation record must exist before the command; `compile` puts it in registries and in the owner's `show` and context output. | No "new since last checkpoint" listing. | Open (minor). |
| 13 | Can knowledge evolve without runtime changes? | Yes: concepts and skills are records; the compiler reads the vocabulary as data. | A new relation type needs a vocabulary version (data, not code). | Compatibility rules written above. |
| 14 | Can projects upgrade independently? | Yes by design: each pins its baseline version. | No vocabulary migration path yet. | `CQ-vocab-migration` kept as an uncovered necessary consequence. |
| 15 | Does it work if an optional integration fails? | Yes: compile and queries need only Python and PyYAML. Copier and OpenSpec are absent today; the repo still compiles and their operations show as gaps, not errors. | — | Failure-mode table added ([upstream matrix](07-upstream-matrix.md)). |
| 16 | Portable across operating systems and hosts? | Designed for it (`pathlib`, argument-list subprocess, Python hooks). | Only macOS has run it; Codex hooks not exercised. | Portability table added ([continuity doc](10-continuity-distribution-governance.md)); open. |
| 17 | What if its most important assumption is wrong? | The assumption: agents read and follow the records. If wrong, the records still serve the owner and reviewers (plan, decisions, evidence, gaps); the Stop hook enforces mechanically what agents skip; A8 compares SEF against today's setup before it becomes the default. The fallback is a well-organized repository with checks, which is still better than today. | The value of the graph depends on this assumption more than any other part. | `RK-agents-ignore` high; A8 and A11 gate adoption. |

## What this pass and the coverage check changed

A local model compared S7 with this package (80 leads: 22 covered, 46 partial, 12 missing; output
`inferred`). Leads were checked against S7's own text before acting. Confirmed and fixed: relation
transitivity and scope, the meta-ontology mapping, operation cancellation, registry invalidation
and versioning, planning levels, the retrieval-method comparison, tool failure modes and security,
file locking, cancellation, rollback and offline operation, SEF's limitations and compatibility
guarantees, and question 17. False leads (files that were not in the model's input) were dropped.

Fixes made in the compiler during this work:

- `why` no longer borrows a dependent's reasons (`reverse_leaf`), with a regression test.
- `impact` flags implied consequences only from the changed decision (`origin_only`), with a test.
- A "reward hacking contradicts ladder" edge was wrong (an attack is not a contradiction); removed.
- Contradictions now carry `resolved_by`; `gaps` separates "awaiting owner decision" from
  "unresolved", with a test.
- Upstream inventory commands no longer count as undocumented SEF operations.
- The Python extractor read only top-level functions, so `sef-implements:` tags on class methods
  were silently ignored. It now reads methods as `Class.method`; calls resolved only by a unique
  method name are marked `inferred`. Regression test added.

One test expectation was changed: `test_context_respects_budget_and_priority` first expected
`K-a` as the top item, but three priority-3 neighbours tie and break by ID. The test now checks
the property itself: the three priority-3 items fill a budget of 3 and the priority-1 complement is
cut first. [^S1] requires evidence over assertion; this change is reported so it can be reviewed.

[^S1]: S1: agents inspect real evidence rather than assertions.
[^S7]: S7 §24 deliverable 24 and §25 final adversarial refinement.
[^S9]: S9, compose an agent control plane; autonomous scheduling and unattended execution.
