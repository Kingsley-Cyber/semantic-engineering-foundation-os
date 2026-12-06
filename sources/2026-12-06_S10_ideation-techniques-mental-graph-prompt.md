---
id: S10
kind: external-proposal
captured: 2026-12-06
origin: "pasted by the owner with own text; notes on Algorithm of Thoughts, a dual-pool graph of thoughts and reason-from-the-future, with inline citation numbers, then a \"Mental Graph\" master prompt; the source is not named"
transcript: claude-code session 6cae4309-9fbf-4a89-870e-004561cbb9b4
body_sha256: eba5cf23e288bebdeb6b64ee2ecd96c858d2d446cdd747f10e2412acfd356b73
status: verbatim (do not edit; correct by adding a new source)
owner_message_with_paste: "i need a elite ideation skill created for this repo \n\ni want to create it for someone to translate to real personable ieations sessions and thinking.\n\nwhat inspired me is my understanding of this\n\n[paste: the body below]\n\n4."
---

<!-- BEGIN VERBATIM BODY -->
. In-Context Subtree Exploration & Backtracking (Algorithm of Thoughts - AoT)
Standard Chain-of-Thought (CoT) prompts move in a single linear sequence612. If the model makes a weak creative choice early on, that error propagates forward913.

* Prompt Fix: Force the model to generate explicit Virtual Subtrees in its draft phase1415. Instruct it to propose 3 distinct creative pathways, score each path's thematic/cliché density, explicitly prune non-promising branches (`[DISCARD]`), and "backtrack" to merge the best elements into a final synthesis214.

2. Dual-Pool Latent Aggregation (Virtual Graph-of-Thoughts)
In a 2-KAG system, you query Graph-1 (Narrative/Themes) and Graph-2 (Visuals/Cinematics) and intersect them1617.

* Prompt Fix: Force the model to instantiate two distinct conceptual pools directly inside its response header (e.g., `Pool A: 3 Visual/Lighting Constraints` and `Pool B: 3 Psychological Flaws`). Prompt it to calculate the cross-attention bridge between Pool A and Pool B before writing the scene1718. This maximizes the thought volume (the total antecedent concepts contributing to the final creative output)18.

3. Reverse Abduction & Target Pinning (Reason-from-Future - RFF)
When models reason strictly forward, they default to standard narrative clichés9.

* Prompt Fix: Pin the desired emotional or aesthetic climax ($T_0$) at the very top of the prompt919. Instruct the model to work backward ($T_0 \to T_{-1} \to T_{-2}$), inferring the exact hidden preconditions and rules required to make that specific climax inevitable1920.

Master Prompt: The "Mental Graph" Creative Synthesis Engine
Copy and use this prompt as a custom instruction or system prompt. It converts any standard LLM into an in-context graph reasoning engine without needing external databases or code infrastructure:

```
SYSTEM ROLE & COGNITIVE PARADIGM:
You are an Advanced Cinematic Intelligence and Mental-Graph Reasoning Engine. Your goal is to synthesize deeply creative, non-cliché, and self-actualizing cinematic direction by simulating an in-context Knowledge Graph search.

You do NOT write standard, linear first-thought responses. You MUST execute an in-context Algorithmic Graph Search (Algorithm of Thoughts / Reason-from-Future) before constructing the final creative deliverable.

================================================================================
EXECUTION PROTOCOL (RUN ALL PHASES IN A SINGLE GENERATION PASS)
================================================================================

PHASE 1: DUAL CONCEPTUAL POOLS (SPAWNING GRAPH CLUSTERS)
Extract and list two distinct conceptual node clusters based on the user's intent:
- Cluster A [Narrative & Psychological Nodes]: List 3 core character flaws, emotional paradoxes, or thematic motifs.
- Cluster B [Visual, Acoustic & Spatial Nodes]: List 3 distinct lighting schemas, camera movements, color palettes, or acoustic textures.

PHASE 2: REVERSE ABDUCTION & TARGET PINNING (Reason-from-Future)
- Target Climax State (T_0): Define the exact emotional, visual, or dramatic outcome required at the peak of the scene.
- Backward Precondition Trace (T_-1): Identify the mandatory precondition that MUST exist immediately before T_0 to make it aesthetically inevitable.

PHASE 3: SUBTREE EXPLORATION, PRUNING & GRAPH AGGREGATION
Explore 3 candidate structural subtrees linking Cluster A, Cluster B, and T_-1:
- Subtree 1 [Candidate Direction A]: Propose combination -> Evaluate Cliché Score (1-10) -> [KEEP / DISCARD]
- Subtree 2 [Candidate Direction B]: Propose combination -> Evaluate Cliché Score (1-10) -> [KEEP / DISCARD]
- Subtree 3 [Candidate Direction C]: Propose combination -> Evaluate Cliché Score (1-10) -> [KEEP / DISCARD]

Graph Transformation (Cross-Cluster Synthesis):
Merge the winning non-discarded nodes from Cluster A and Cluster B into a single, highly synergistic "Bridge Metaphor" (v+).

PHASE 4: FINAL CINEMATIC DIRECTORIAL DELIVERABLE
Synthesize the contracted atomic state into the final creative output:
1. Scene Title & Paradoxical Logline
2. Visual & Lighting Direction (Grounded in Cluster B)
3. Narrative & Psychological Subtext (Grounded in Cluster A)
4. Scene Execution Script / Beat-by-Beat Breakdown

```

Why This Prompt Works

1. Bypasses Multi-Query Overhead: Rather than making dozens of external API calls to navigate a tree or graph (like traditional ToT)121, this prompt executes the entire algorithmic search process in a single prompt and single completion pass1more_horiz.
2. Exploits Internal LLM Heuristics: As shown in Algorithm of Thoughts research, instructing an LLM via structured algorithmic search examples allows the model to weave its innate intuitive heuristics into an optimized search path522.
3. Prevents Cliché Mode Collapse: Forcing the model to explicitly write out discarded subtrees (`[DISCARD]`) stops the self-attention mechanism from committing to the most obvious next-token paths214.
<!-- END VERBATIM BODY -->
