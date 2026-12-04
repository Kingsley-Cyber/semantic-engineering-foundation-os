---
id: S1
kind: external-proposal
captured: 2026-12-04
origin: "Pasted by the owner. External AI-assistant proposal on harness engineering (links carry utm_source=chatgpt.com, so origin is inferred to be ChatGPT)."
transcript: claude-code session 6cae4309-9fbf-4a89-870e-004561cbb9b4
body_sha256: e4d4b369e8e265fb7d53d22787f96b819bd5fdc0545ddd05e65c942ecef4ae9e
status: verbatim (do not edit; correct by adding a new source)
owner_message_with_paste: "in my workflows i want a way for this to always or within reason happen and be cpatured."
---

<!-- BEGIN VERBATIM BODY -->
**Yes. The repository is ready to be created, but I would establish an agent-first engineering environment before allowing Codex to implement the entire architecture autonomously.**

The missing piece is not another cinematic intelligence concept. It is the **development harness** that ensures the implementation survives context compaction, new sessions, model changes, knowledge updates, architectural decisions and incorrect implementations.

This approach is increasingly referred to as **harness engineering**.

I reviewed our existing governance documents. They already cover goals, acceptance criteria, reward hacking, maintenance and compaction. What remains is connecting those documents to the actual development environment so they become enforceable operating contracts rather than instructions that an LLM might forget.

# **1. A real-world approach that works**

OpenAI published an engineering case study describing a product built using Codex, where the agents generated the application code, tests, documentation, infrastructure and development tooling.

Their important findings were:

- A massive `AGENTS.md` became counterproductive.
- Repository-local knowledge needed to become the system of record.
- Execution plans needed to persist independently of conversations.
- Architectural boundaries needed mechanical enforcement.
- Agents needed access to actual execution evidence.
- Repeated failures needed to produce improvements to the development environment itself.

The team reported building a substantial internal product using this approach, although its results cannot automatically be generalized to your project.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://openai.com\&sz=32)

OpenAI



Anthropic independently reported similar findings for long-running coding agents: persistent progress records, Git history, narrowly scoped work, durable requirements and end-to-end verification helped agents recover across context windows.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.anthropic.com\&sz=32)

anthropic.com



These are the approaches I would combine for your repository.

# **2. You actually need two harnesses**

This distinction is particularly important for your project.

## **Development harness**

Used by Codex, Claude Code and future implementation agents.

Architecture authority

Implementation plans

Dependency maps

Acceptance criteria

Compaction recovery

Verification evidence

Maintenance procedures

Compatibility protection

Builds, verifies and safely evolves the product

## **Cinematic intelligence harness**

Used by the directing LLM during normal operation.

Operating intelligence

Capability discovery

Relationship intelligence

Concept Kitchen

Semantic composition

Representation selection

Expression construction

Bounded execution

**Original, intelligent cinematic direction**

Fast generation without loading the development and maintenance environment.

The development agent needs to understand how the repository works technically.

The directing LLM needs to understand how the repository works creatively and operationally.

**They should not receive the same context by default.**

Otherwise, you risk recreating the eight-minute generation problem by making the writer understand the entire software project before producing a cinematic prompt.

# **3. What still needs to be established**

Most of our planning is already sufficient. These are the additional mechanisms I would prioritize.

| Mechanism                                  | Importance | What it prevents                                         |
| ------------------------------------------ | ---------- | -------------------------------------------------------- |
| Authoritative project specification        | 10/10      | Loss of your original vision                             |
| Requirement-to-implementation traceability | 10/10      | Important capabilities disappearing during development   |
| Durable execution plans                    | 10/10      | Compaction and new-session drift                         |
| Executable architecture boundaries         | 10/10      | Agents building incompatible components                  |
| Operational intelligence bootstrap         | 10/10      | LLMs knowing the repository exists but not how to use it |
| Evidence-backed acceptance ledger          | 10/10      | Reward hacking and premature completion                  |
| Reproducible knowledge publishing          | 10/10      | Inconsistent RAG indexes and knowledge updates           |
| Git recovery checkpoints                   | 9/10       | Losing working implementations                           |
| Fresh-session preflight                    | 9/10       | Agents continuing from incorrect assumptions             |
| Failure-to-improvement workflow            | 9/10       | Repeating the same architectural mistakes                |
| Independent review at major boundaries     | 9/10       | Self-verification bias                                   |
| Native compaction integration              | 8/10       | Loss of active working context                           |
| Automated continuation                     | 7/10       | Unnecessary interruptions                                |
| Multi-agent orchestration                  | 4/10       | Useful selectively, but adds coordination complexity     |

These ratings are my engineering priorities for your project, not measured comparative performance.

Notice that automated continuation is not the most important mechanism. An agent that continuously executes the wrong architecture is worse than one that occasionally stops.

# **4. The repository structure I would recommend**

This is a target organizational model, not an instruction to duplicate files already implemented.

```
language/
│
├── AGENTS.md
├── ARCHITECTURE.md
├── README.md
│
├── governance/
│   ├── GOALS.md
│   ├── ACCEPTANCE_CRITERIA.md
│   ├── REWARD_HACKING_CONTRACT.md
│   ├── CHECKLIST.md
│   └── AUTO_COMPACT.md
│
├── development/
│   ├── PLANS.md
│   ├── SESSION_STATE.md
│   ├── TRACEABILITY.md
│   ├── DECISIONS.md
│   ├── BLOCKERS.md
│   ├── active/
│   ├── completed/
│   └── evidence/
│
├── intelligence/
│   ├── OPERATING_GUIDE.md
│   ├── DIRECTING_CORE.md
│   ├── knowledge/
│   ├── capabilities/
│   ├── representations/
│   ├── relationships/
│   ├── procedures/
│   └── cases/
│
├── contracts/
│   ├── schemas/
│   ├── vocabulary/
│   ├── operations/
│   ├── semantics/
│   └── routes/
│
├── runtime/
├── maintenance/
├── evaluation/
├── tools/
└── generated/
```

The architectural intent is more important than the exact folder names.

Every directory should have an identifiable responsibility, authoritative sources, consumers, dependencies and maintenance procedure.

# **5. Requirement-to-implementation traceability**

This is one of the most important additions I would make to the current governance plan.

We have goals and acceptance criteria. But how does a future LLM determine which implementation fulfills a particular architectural requirement?

A traceability register should connect those pieces.

| Requirement                       | Implementation responsibility                                      | Verification evidence                               |
| --------------------------------- | ------------------------------------------------------------------ | --------------------------------------------------- |
| First-class semantic emission     | Writer instructions, expression capabilities and artifact handling | Actual graph-based and hybrid prompts               |
| Novel representation combinations | Capability discovery and creative synthesis                        | Unfamiliar briefs and resulting directing decisions |
| Operational knowledge updates     | Authoring, admission, publishing and discovery                     | Newly added technique influencing generation        |
| Adjustable intelligence           | Execution and context policies                                     | Observed adaptive behavior                          |
| One primary inference normally    | Execution controller and writer adapter                            | Actual dispatch records                             |
| Backward compatibility            | Source reconciliation and regression evaluation                    | Native baseline comparison                          |

Each requirement needs links to the actual implementing files, applicable contracts, observable evidence and remaining limitations.

This allows a fresh agent to understand:

- Why a particular component exists.
- Which requirements depend on it.
- What could break if it changes.
- What needs to be verified afterward.

**Architecture should be traceable forward from intent to implementation and backward from implementation to intent.**

# **6. Make the repository survive compaction**

The mistake would be treating conversation compaction as the primary way of remembering your project.

Compaction is useful for retaining conversational context. It should not be responsible for preserving architectural authority.

**Immutable or governed authority**

Goals · accepted decisions · architecture contracts · requirements

**Durable development state**

Active phase · completed changes · evidence · failures · blockers · approvals

**Actual repository state**

Source code · Git history · working changes · generated artifacts

**Compaction / new session / different LLM**

**Reconciliation**

Read authority → inspect actual state → recover active work → verify evidence freshness → continue the next authorized action.

A new agent should not need the previous agent's private reasoning or conversation history.

It needs the decisions, rationale, assumptions, implementation state, evidence and unresolved problems.

OpenAI's published ExecPlan guidance specifically recommends living execution plans that a new agent can follow using the current repository and plan, without previous session knowledge.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub



## **What an active execution plan should preserve**

```
phase: intelligence_delivery

objective:
  Establish fresh-session operational intelligence.

requirements:
  - C02
  - C04
  - C06

authority:
  goals: governance/GOALS.md
  acceptance: governance/ACCEPTANCE_CRITERIA.md

state:
  completed:
    - capability record contract established
  active:
    - operational context assembly
  blocked:
    - original quality baseline not yet confirmed

decisions:
  - relevance remains under LLM ownership
  - no mandatory explicit intermediate representation

next_action:
  Integrate one coherent capability into the writer context.

verification:
  required:
    - actual fresh-session generation
    - observable semantic contribution
    - recorded context and dispatch count

stop_conditions:
  - unresolved authorization boundary
  - incompatible architectural contract
  - exhausted execution budget
```

This is illustrative. You already have a Markdown session-state contract; the exact storage format does not need to change merely to achieve this behavior.

# **7. Autonomous implementation needs an execution loop**

I would use the following development workflow.

Proposed development loop, separate from ordinary cinematic generation.

The agent should continue without constantly asking for permission to perform already-authorized work.

However, it should stop at genuine authority boundaries, hard resource limits or unresolved architectural incompatibilities.

I would authorize Git checkpoints in the new repository explicitly if you are comfortable doing so. Small, descriptive local commits can provide recovery points across sessions. That does not require permission to push to GitHub, and our existing restriction on modifying the original repository should remain intact.

# **8. Existing projects and workflows worth borrowing**

I would not fork an enormous third-party agent framework for this project. These are more relevant starting points.

| Resource                                                                                                                                                              | What I would borrow                                                              |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/?utm_source=chatgpt.com)                                                                    | Agent-legible architecture, repository-local authority and mechanical boundaries |
| [Codex ExecPlans](https://github.com/openai/openai-cookbook/blob/main/articles/codex_exec_plans.md?utm_source=chatgpt.com)                                            | Durable, self-contained, living implementation plans                             |
| [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex?utm_source=chatgpt.com) | Phased execution, build logs and review gates                                    |
| [Anthropic's long-running agent harness](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents?utm_source=chatgpt.com)                       | Fresh-session recovery, persistent requirements and incremental verification     |
| [OpenAI Agents SDK repository](https://github.com/openai/openai-agents-python?utm_source=chatgpt.com)                                                                 | A practical example of agent instructions and implementation conventions         |
| [Codex Goals](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex?utm_source=chatgpt.com)                                                      | Persistent objectives and bounded autonomous continuation                        |

Codex Goals are particularly relevant, but they are **thread-scoped**. They are not a substitute for repository-local project authority that survives a completely new session.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developers.openai.com\&sz=32)

developers.openai.com



## **Which approach I would select**

| Workflow                                                              | Suitability |
| --------------------------------------------------------------------- | ----------- |
| Native Codex + repository-local engineering harness + durable plans   | 10/10       |
| Claude Code using the same repository contracts                       | 9/10        |
| Native persistent Goals with evidence-backed checkpoints              | 9/10        |
| Independent agent review at important implementation boundaries       | 9/10        |
| Custom bounded supervisor, if native continuation proves insufficient | 7/10        |
| Multiple autonomous agents editing the same checkout                  | 3/10        |
| Unbounded Ralph-style continuation loop                               | 3/10        |
| One massive implementation prompt                                     | 2/10        |

These are proposed suitability ratings for your project's needs.

# **9. What you should do that isn't being done**

I would make these the immediate implementation priorities:

1. **Freeze architectural authority.** Preserve the accepted requirements, decisions, source material and open questions in the new repository.
2. **Create a traceability register.** Connect requirements to actual implementations, contracts and verification evidence.
3. **Establish the two separate operating contexts.** One for building and maintaining the repository, another for cinematic intelligence.
4. **Prove fresh-session recovery.** Start another LLM without this conversation and determine whether it can correctly resume the active implementation.
5. **Prove fresh-session creative operation.** Give the directing LLM an unfamiliar cinematic brief and determine whether it independently understands its creative and technical options.
6. **Prove operational knowledge extension.** Add a new technique through the documented maintenance workflow, publish it, and demonstrate that it emerges in an appropriate new cinematic request.
7. **Establish actual quality and latency.** Compare against the original working workflow before promoting the new runtime.

The sixth step is especially important. It proves that the repository is not just intelligently organized on the day it is created, but can continue becoming more capable.

# **10. Give Codex this final architectural instruction**

# Agent-First Engineering Directive

Establish this repository as an agent-legible, independently maintainable cinematic intelligence system using harness-engineering principles.

Maintain two distinct operating environments:

1. The development and maintenance harness, which governs implementation, architecture, knowledge engineering, verification, compatibility and recovery.
2. The cinematic intelligence harness, which provides the directing LLM with operational knowledge, creative possibilities, semantic representations, relationships and adaptive expression capabilities.

Do not load the complete development harness during ordinary prompt generation.

Preserve the existing GOALS.md, ACCEPTANCE_CRITERIA.md, REWARD_HACKING_CONTRACT.md, CHECKLIST.md and AUTO_COMPACT.md as governing contracts. Reconcile them with the actual checkout rather than creating competing versions.

Establish requirement-to-implementation traceability connecting each accepted architectural requirement to its implementing components, operational contracts, dependencies, verification evidence and current status.

Maintain durable, self-contained execution plans and session checkpoints. A fresh capable LLM must be able to resume authorized work without relying on this conversation or another model's private reasoning.

At every meaningful implementation boundary, record decisions, actual changes, observed results, unresolved failures, evidence freshness, approval boundaries and the next permitted action.

Use deterministic enforcement where appropriate for architecture boundaries, reference integrity, source authority, compatibility, generated artifacts and implemented semantic contracts. Preserve LLM ownership of creative interpretation, relevance, relationship discovery, composition and expression.

Do not create another infrastructure layer unless it resolves an identified operational problem.

Prioritize demonstrating these three end-to-end capabilities:

- A fresh LLM can understand and continue developing the repository.
- A fresh directing LLM can understand and creatively operate the repository's intelligence.
- A newly admitted knowledge capability can become operational, discoverable and composable without unnecessary changes to the central runtime.

Preserve semantic-output freedom, novel representation combinations, the approved architectural concepts, existing directing quality, and speed requirements.

Continue authorized work autonomously through implementation, observation, repair and checkpointing. Stop only at genuine blockers, authorization boundaries, exhausted budgets or evidence-backed completion.

Do not redefine success, weaken criteria, fabricate evidence or mistake a mechanically valid system for a creatively intelligent one.

**My recommendation is to proceed now, using native Codex and a repository-local development harness.** We have enough architectural planning. The next discoveries should come from implementing and observing the system, rather than continuously expanding the conceptual plan.

I inspected the supplied governance documents and researched the relevant engineering workflows, but I have not inspected your current Mac checkout. The actual integration, compaction recovery and creative intelligence remain to be demonstrated.

The most valuable thing you can establish now is a repository that **remembers its own purpose, understands its own implementation, preserves its intelligence, and knows how to continue evolving when the original conversation is gone.**

<!-- END VERBATIM BODY -->
