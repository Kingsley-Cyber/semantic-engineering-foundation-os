---
id: S5
kind: external-proposal
captured: 2026-12-04
origin: "Pasted by the owner mid-turn. External AI-assistant proposal extending the foundation with an Architecture Intelligence Graph, graph-assisted planning and an ideation-to-implementation protocol (origin inferred: ChatGPT)."
transcript: claude-code session 6cae4309-9fbf-4a89-870e-004561cbb9b4
body_sha256: ff28dae64b1f5cedc7aa8399096b4d7c64c921d95389b4887f1fc83925b6ec92
status: verbatim (do not edit; correct by adding a new source)
owner_message_with_paste: "(none; paste only, sent mid-turn without own text)"
---

<!-- BEGIN VERBATIM BODY -->
I agree that the previous foundation is incomplete. It establishes governance, knowledge engineering, semantic contracts and continuity, but it does not yet provide a sufficiently powerful mechanism for **architectural understanding, code comprehension and implementation planning**.

I would extend the concept into something more ambitious:

# **Semantic Engineering Foundation — SEF**

A reusable, graph-assisted engineering environment that helps an LLM understand what a system is supposed to do, how it is constructed, how its components relate, how it should evolve, and whether the implementation actually fulfills its intended purpose.

The important addition is an **Architecture Intelligence Graph**.

Not merely a knowledge graph. Not merely a code dependency graph. A connected representation of the project's intent, semantics, architecture, implementation, operational behavior and evidence.

## **1. Do graphs actually improve LLM performance?**

There is supporting research, although the benefit is conditional.

| Existing system or research      | Relevant finding                                                                                           |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **RepoGraph, ICLR 2025**         | Repository-level code graphs improved several evaluated software-engineering agent systems on SWE-bench.   |
| **Aider repository maps**        | Uses graph ranking to provide relevant code symbols and signatures within a limited context budget.        |
| **SCIP**                         | Provides language-independent indexing for definitions, references and implementations.                    |
| **Talk Like a Graph, ICLR 2024** | Graph reasoning performance depends substantially on how graphs are encoded, their structure and the task. |

[image](https://www.google.com/s2/favicons?domain=https://proceedings.iclr.cc\&sz=32)

proceedings.iclr.cc+3

This supports using graphs as a source of structured context. It does not establish that feeding an LLM an enormous graph makes it universally smarter.

**My recommendation is to let software traverse and analyze the graphs, then give the LLM compact, meaningful, task-specific graph views.** The LLM interprets the relationships, reasons about architectural consequences and decides how to implement changes.

That is more powerful than requiring the LLM to repeatedly reconstruct the repository through hundreds of file reads.

## **2. The architecture should have multiple connected graphs**

One giant knowledge graph would be insufficient because different relationships have fundamentally different meanings.

I would establish eight connected graph views.

Eight logical graph families, including change-impact relationships. They can share one underlying index rather than requiring eight databases.

| Graph                   | What it understands                                                  | Value |
| ----------------------- | -------------------------------------------------------------------- | ----- |
| **Intent graph**        | Owner objectives, requirements, constraints, decisions and non-goals | 10/10 |
| **Architecture graph**  | Components, boundaries, ownership, interfaces and responsibilities   | 10/10 |
| **Semantic graph**      | Ontology, taxonomy, schemas, types, invariants and meanings          | 10/10 |
| **Code graph**          | Files, symbols, imports, calls, definitions and consumers            | 10/10 |
| **Execution graph**     | Actual runtime flows, state transitions, data movement and failures  | 10/10 |
| **Planning graph**      | Implementation tasks, prerequisites, blockers and milestones         | 10/10 |
| **Evidence graph**      | Requirements, checks, observed behavior and acceptance status        | 10/10 |
| **Change-impact graph** | How revisions propagate through architecture, code and verification  | 10/10 |

These ratings reflect their proposed importance to your foundation.

The power comes from connecting them. A code graph can tell you which functions reference a schema. A semantic graph explains what the schema means. An intent graph explains why that meaning matters. An evidence graph indicates whether the behavior has actually been demonstrated.

## **3. Intended architecture versus actual architecture**

This distinction is essential for combating false completion.

The system should maintain three separate views of architectural truth.

**As designed**

What the accepted architecture says should exist.

Requirements, decisions, interfaces, ownership and intended execution flows.

**As implemented**

What source inspection establishes.

Actual modules, imports, functions, schemas, dependencies and integrations.

**As observed**

What happens during real execution.

Runtime paths, events, outputs, errors, latency and verification evidence.

For example, your architecture might say that the directing runtime normally performs one LLM inference.

The implementation might contain one writer adapter, but the execution trace could reveal additional classification, planning and repair requests.

Without all three views, the agent might declare the architecture correctly implemented because the expected modules exist.

Established architectural documentation approaches such as C4 and arc42 distinguish static system structure from runtime behavior. OpenTelemetry provides a practical precedent for observing actual request execution through traces and spans.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://c4model.com\&sz=32)

C4 model+2



I would incorporate these distinctions into SEF.

## **4. Architectural code planning**

I would not let agents jump directly from a high-level requirement into code modification for significant architectural work.

Instead, the foundation should support **graph-informed implementation planning**.

\#chatgpt-mermaid-\_r_scn\_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_scn\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_scn\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_scn\_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-\_r_scn\_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_scn\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_scn\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_scn\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_scn\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_scn\_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-\_r_scn\_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-\_r_scn\_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-\_r_scn\_ p{margin:0;}#chatgpt-mermaid-\_r_scn\_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_scn\_ .label text,#chatgpt-mermaid-\_r_scn\_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .node rect,#chatgpt-mermaid-\_r_scn\_ .node circle,#chatgpt-mermaid-\_r_scn\_ .node ellipse,#chatgpt-mermaid-\_r_scn\_ .node polygon,#chatgpt-mermaid-\_r_scn\_ .node path{fill:rgb(82, 66, 33);stroke:rgb(217, 163, 55);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .rough-node .label text,#chatgpt-mermaid-\_r_scn\_ .node .label text,#chatgpt-mermaid-\_r_scn\_ .image-shape .label,#chatgpt-mermaid-\_r_scn\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_scn\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .rough-node .label,#chatgpt-mermaid-\_r_scn\_ .node .label,#chatgpt-mermaid-\_r_scn\_ .image-shape .label,#chatgpt-mermaid-\_r_scn\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_scn\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_scn\_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-\_r_scn\_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-\_r_scn\_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-\_r_scn\_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-\_r_scn\_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-\_r_scn\_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-\_r_scn\_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-\_r_scn\_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_scn\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-\_r_scn\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_scn\_ .icon-shape,#chatgpt-mermaid-\_r_scn\_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-\_r_scn\_ .icon-shape p,#chatgpt-mermaid-\_r_scn\_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-\_r_scn\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_scn\_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-\_r_scn\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_scn\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_scn\_ .node .neo-node{stroke:rgb(217, 163, 55);}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_scn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_scn\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node .neo-line path{stroke:rgb(217, 163, 55);filter:none;}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_scn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_scn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_scn\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_scn\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_scn\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(255, 228, 140);}#chatgpt-mermaid-\_r_scn\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(255, 228, 140);}#chatgpt-mermaid-\_r_scn\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_scn\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_scn\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(39, 29, 0);stroke:rgb(95, 79, 26);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .node rect,#chatgpt-mermaid-\_r_scn\_ .node circle,#chatgpt-mermaid-\_r_scn\_ .node ellipse,#chatgpt-mermaid-\_r_scn\_ .node polygon,#chatgpt-mermaid-\_r_scn\_ .node path{fill:rgb(77, 59, 0);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_scn\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_scn\_ .mermaid-decision .label-container{fill:rgb(39, 29, 0);stroke:rgb(95, 79, 26);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_scn\_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_scn\_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-\_r_scn\_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}Owner intent or newrequirementResolve semantic meaningInspect affected architectureDiscover actual codedependenciesIdentify ownership andcontractsConstruct implementationplanImplement coherent sliceCompare intended and actualbehaviorUpdate evidence and projectstateMismatch

The plan itself becomes connected to the project's architecture.

For example:

```
id: PLAN-014
objective: Introduce bounded capability expansion

requirements:
  - REQ-008
  - REQ-012

contracts:
  - SEM-REQUIRED-DEPENDENCY
  - SEM-OPTIONAL-COMPLEMENT
  - EXEC-REQUEST-BUDGET

affected_components:
  - context_assembler
  - capability_discovery
  - execution_controller

preserve:
  - existing_capability_identifiers
  - writer_ownership_of_relevance
  - direct_semantic_output

expected_behavior:
  Required dependencies are resolved.
  Optional complements remain candidates.
  Expansion respects execution budgets.

completion_evidence:
  - actual_integrated_behavior
  - dependency_integrity
  - compatibility_assessment
```

This is much stronger than telling Codex to implement capability retrieval.

The agent understands what it is building, why it exists, what governs it and which parts of the project must remain unchanged.

## **5. Fast graph-assisted understanding**

The graph should become an actual navigational capability available to coding agents.

Imagine giving the agent operations like these:

| Proposed command         | Purpose                                                                    |
| ------------------------ | -------------------------------------------------------------------------- |
| `sef overview`           | Understand the project's architecture and current state                    |
| `sef explain <id>`       | Retrieve a component's meaning, responsibilities and contracts             |
| `sef relationships <id>` | Discover relevant typed relationships                                      |
| `sef consumers <id>`     | Identify downstream consumers                                              |
| `sef impact <change>`    | Estimate which components, contracts and evidence a change affects         |
| `sef flow <operation>`   | Inspect intended or observed execution                                     |
| `sef plan <requirement>` | Assemble relevant context for architectural planning                       |
| `sef resume`             | Recover active work after interruption or compaction                       |
| `sef gaps`               | Identify unsupported requirements and incomplete integrations              |
| `sef drift`              | Detect supported classes of disagreement between design and implementation |

These are proposed interfaces, not existing executable commands.

### **Example: changing a schema**

Suppose you decide that a capability record needs a new distinction between qualitative and deterministic operations.

A graph-informed system could reveal:

Illustrative change-impact analysis. Actual consumers must be established through repository inspection.

The agent can now plan the change against actual relationships instead of assuming that updating the schema file is sufficient.

## **6. How to keep graph delivery fast**

Do not supply all graph nodes and edges to the LLM.

The underlying graph should remain machine-readable. A small deterministic context builder should produce an appropriate view for the current task.

The proposed algorithm is:

1. Identify relevant requirements, symbols, concepts or components.
2. Collect candidates using lexical search, aliases and exact references.
3. Traverse relevant typed relationships in both directions.
4. Resolve genuinely required dependencies.
5. Rank optional relationships by task relevance.
6. Retrieve the governing semantic contracts and actual source excerpts.
7. Assemble a bounded context package.

The resulting context might be as concise as:

```
TASK: Extend capability discovery

AUTHORITY:
  REQ-008 → Preserve open-ended composition

SEMANTICS:
  requires    = mandatory prerequisite
  complements = optional relationship

ARCHITECTURE:
  discovery → supplies candidates → writer
  writer → owns creative selection

CODE:
  runtime/discovery.py
  contracts/relationships.yaml

IMPACT:
  context assembly
  dependency resolution
  compatibility

OPEN:
  Production writer integration unverified
```

This gives the LLM meaningful relationships, authoritative semantics and actionable locations.

Aider's repository map is a useful real-world precedent for this kind of budget-aware graph delivery.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://aider.chat\&sz=32)

aider



I would start with local indexing and lightweight adjacency records, not a graph neural network or a mandatory GraphRAG framework.

## **7. The graph should understand its own reliability**

This is another requirement I would introduce.

Not every graph relationship has equal authority.

| Edge status | Meaning                                           |
| ----------- | ------------------------------------------------- |
| Declared    | Established by an architectural contract          |
| Extracted   | Obtained from code through static analysis        |
| Observed    | Confirmed during execution                        |
| Inferred    | Proposed through LLM interpretation               |
| Stale       | Its supporting source has changed                 |
| Unresolved  | Its existence or meaning has not been established |

For example, static analysis might discover that one Python module imports another. That does not necessarily prove which code paths are executed during an actual user request.

A language-model inference that a component owns a particular responsibility is also not equivalent to an accepted architectural decision.

Every important graph relationship should be connected to its supporting source, source version and evidence status.

The generated graph must remain a reproducible derivative of the authoritative repository, not a second independently maintained truth.

## **8. How this helps with your constantly evolving ideas**

I would give the foundation a dedicated **ideation-to-implementation protocol**.

You continue developing the vision while the coding agent works against a pinned plan revision. New ideas enter a change inbox, where their meaning and consequences are analyzed using the architecture graph.

**Your ongoing ideation**

New ideas, corrections, research, requirements and architectural possibilities

**Change analysis**

Semantic delta · affected requirements · affected components · compatibility · urgency

**Independent addition**

Continue current work

**Critical correction**

Pause affected work

**Compatible extension**

Integrate at checkpoint

**Future possibility**

Retain in discovery backlog

**Reconciled plan revision**

Preserved progress, updated dependencies and explicit acceptance requirements

The agent should check for authoritative revisions at defined implementation checkpoints. This does not require abandoning its current task whenever you have another idea.

However, an explicit critical correction should prevent further affected work as soon as the agent receives it.

This gives you two distinct workflows: **continuous ideation and controlled implementation**.

## **9. The complete universal foundation**

I would now expand the original proposal into these ten architectural subsystems.

| Subsystem                             | Contribution                                                 |
| ------------------------------------- | ------------------------------------------------------------ |
| **Semantic kernel**                   | Ontology, taxonomy, typed references and shared meanings     |
| **Architecture intelligence**         | Intended structure, ownership, interfaces and rationale      |
| **Code intelligence**                 | Automatically extracted implementation relationships         |
| **Graph engine**                      | Fast traversal, impact analysis and contextual views         |
| **Planning engine**                   | Requirement-aware implementation plans and task dependencies |
| **Change management**                 | Reconcile evolving ideas with ongoing implementation         |
| **Operational knowledge engineering** | Make new knowledge discoverable and applicable               |
| **Agent harness**                     | Skills, autonomy, compaction recovery and execution rules    |
| **Evidence and acceptance**           | Detect incomplete or superficial implementation              |
| **Foundation distribution**           | GitHub template, portable skills, versioning and upgrades    |

The foundation itself would teach the LLM how to operate all these subsystems.

## **10. How I would build it without excessive infrastructure**

| Technology                     | Initial decision                                    |
| ------------------------------ | --------------------------------------------------- |
| Repository distribution        | GitHub template and versioned releases              |
| Agent procedures               | Agent Skills                                        |
| Human and LLM knowledge        | Markdown, optionally OKF                            |
| Structured contracts           | YAML or JSON with declared schemas                  |
| Semantic graph                 | Typed nodes and adjacency records                   |
| Local graph storage and search | SQLite                                              |
| Code extraction                | Language-specific parsers; Tree-sitter where useful |
| Precise symbol references      | SCIP or language tooling where supported            |
| Architecture views             | Generated Mermaid, DOT or SVG                       |
| Decisions                      | Versioned architecture decision records             |
| Execution evidence             | Structured logs and optional tracing                |
| Graph database                 | Defer until justified                               |
| Graph neural networks          | Defer; no established initial requirement           |

I would initially support Python projects well, then introduce language-specific extraction adapters as needed. Universal architecture does not require pretending that one static analyzer understands every programming language.

## **11. What I would build first**

The first version of SEF should demonstrate one complete cycle:

**New requirement → semantic contract → architecture → code implementation → graph update → verification → fresh-session recovery.**

Then introduce a new requirement while the implementation is in progress and demonstrate that the foundation identifies affected work, preserves unrelated progress and revises the appropriate plan.

That would prove more than creating fifty schemas and twenty skills.

The most compelling version of this idea is not simply a universal GitHub template or a collection of coding skills.

It is a **graph-assisted engineering operating system for LLMs**, built around persistent semantic understanding, architecture-aware planning, controlled evolution and evidence-backed autonomy.

This is an architectural proposal informed by existing engineering systems and graph research. The graph-delivery performance, autonomous recovery and quality improvements would still need to be established through implementation.

I would make this a separate universal project. Your cinematic intelligence repository can then become its first substantial application.

<!-- END VERBATIM BODY -->
