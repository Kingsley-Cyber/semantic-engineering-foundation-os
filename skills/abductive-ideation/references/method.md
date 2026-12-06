# Why the phases are built this way

## The layer stack

| Layer | Technique | What it prevents |
|---|---|---|
| 0 Role and anti-cliché limits | Baseline list, banned; shorthand scratch (chain of draft); generation apart from scoring | Collapse onto the first, most probable answers |
| 1 Goal pinning, reverse abduction | Reason from the future: T0, T-1, the law | Forward drift into the adjacent possible; error that compounds step by step |
| 2 Multi-branch generation | k ≥ 4 branches over different lenses; each states what it predicts (maieutic) | Early commitment to one story; local optima |
| 3 Non-linear graph transformations | Aggregation, triangulation, isomorphism (graph of thoughts) | Summaries of neighbours |
| 4 State reduction and contraction | Dependency DAG, solve the independent, contract (atom of thoughts) | Context that grows and drifts; states only the author can read |
| 5 Judge and schema contract | Code checks on every trace; blind solve and independent verdict; re-roll | Ideas that sound right and do not hold; equivalence that is only asserted |

Two grounding steps wrap the stack: the topology audit before Layer 1 and the trace checks before Layer 5. They are what a prompt alone cannot give: the model cannot reliably tell by reading whether two nodes are adjacent, which cluster a node is in, or whether an edge exists. Code can.

**Thought volume.** For an aggregated idea, count the graph nodes and branches that feed it. A volume of 1 is a restatement. Higher volume is not better by itself; it only shows the idea drew on more than one line of thought. The report prints it.

## Abduction in one page

- **Deduction:** rule + case → result. Certain, adds nothing new.
- **Induction:** many cases + results → rule. Generalizes what is seen.
- **Abduction:** a surprising result + a candidate rule → a case that would explain it. It is the only one of the three that introduces a new idea, and it is fallible by design.

So each idea carries:

1. `surprising_fact`: what in the graph is odd. Take it from the audit: an open slot, an empty cell, an unresolved opposition, a pattern missing in one place.
2. The hypothesis: the emergent concept and its mechanics.
3. `falsifier`: an observation that would count against it.

A surprising fact has a simple test: would a reader who knows the rest of the graph have predicted the opposite?
"Forty of forty-six nodes of this type have a partner and six do not" is surprising. "This node exists" is not.

## Reasoning from the future

Write T0 as a paradox because a plain goal invites a plain plan.
"Users trust the system" yields a checklist. "Users trust the system more after it admits an error" needs a mechanism.

Then step back once: T-1 is the state one moment earlier, concrete enough to observe.
The law is the invariant that connects them. A good law is short, and breaks visibly when violated.

## Divergence without scoring

Abduction needs rivals: several hypotheses for the same surprising fact, not one story told well.
Each branch gets a lens and a prediction (`predicts`): what else must hold if it is true. A branch the graph contradicts is killed with that reason.

Each branch gets a lens. A lens earns its place by shape, not by flavour.

| If the surprising fact is about | Lenses with that shape |
|---|---|
| Something given that loses value in transit | Exchange rates, signal attenuation, translation |
| Something withheld to gain power | Embargo, reservoir management, option contracts |
| A copy that passes for the real thing | Counterfeit, mimicry in ecology, forged signatures |
| A pattern that spreads | Epidemiology, rumour, invasive species |
| A missing role | Ecological niches, org charts, cast lists |
| Two demands that cannot both be met | Trade-off frontiers, CAP-style theorems, tragic dilemmas |

Write the branch in the lens's own terms first ("the central bank debases the coin"), then translate it into the graph's vocabulary.

## Contraction, worked

Problem: "Why do six nodes of type Component have no owner, and what concept would give them one?"

| Sub-question | Depends on | Kind |
|---|---|---|
| Q1 What do the six share? | nothing | independent |
| Q2 What do owned components have that these lack? | nothing | independent |
| Q3 Which existing owner types could take them? | Q1, Q2 | dependent |
| Q4 If none can, what owner type is missing? | Q3 | dependent |

Answer Q1 (all six are shared at runtime by two teams) and Q2 (owned components have exactly one deploy pipeline).
Bake them in and drop the rest:

> **Q_next:** Six components are each deployed by two pipelines, and every owner type in this system assumes one pipeline. What owner type holds a component that two pipelines deploy, and what does it do when the pipelines disagree?

That state stands alone. It names no branch, no layer and no earlier step. Its answer is the answer to the original problem.

## Testing equivalence

Answer equivalence between the contracted state and the original problem cannot be proved by the author. It can be tested.
Layer 5 gives `q_next`, and nothing else, to a solver that has not seen the run. If that solver reaches the same mechanism, the state carried the answer. If not, the contraction dropped a condition: redo the decomposition and bake in what was missing.
A second probe asks the judge whether the hypothesis explains the surprising fact, contradicts itself, repeats a banned answer, or cannot be tested.

## A full run in miniature

Graph: a cooking school's curriculum. Clusters: bread, sauces, pastry. Types: Technique, Ingredient, Failure.

1. **Audit.** ISLANDS: the three clusters share no edges. Facet layer added (`control`: time, heat, ratio, agitation). Open slot: most Techniques have a `prevents → Failure` edge; "resting" in bread has none. Empty cell: `control=time` appears in bread and pastry, not in sauces.
2. **Target.** T0: a sauce that gets better when left alone, in a cluster whose every technique demands constant attention. T-1: there is a sauce state that is stable without stirring. Law: emulsions fail by motion or by heat, never by time alone.
3. **Branches.** Finance (a deposit that matures), geology (sedimentation), software (eventual consistency), gardening (fallow fields).
4. **Operators.** Isomorphism: `resting -develops-> gluten` (bread) mapped onto sauces predicts "NEW: resting emulsion". Triangulation: "whisk constantly" vs "do not overwork" resolves into a staged emulsion. Aggregation: `autolyse` (bread) + `mounting with butter` (sauces) → a hydration rest before fat.
5. **Checks.** All traces verify. One warning: the graph marks no opposition between the two whisking rules; the author states it.
6. **Judge.** A second model solves each `q_next` blind. Two match. The third answer misses the rest step, so that idea is contracted again with the stability condition written in, and passes.
7. **Report.** Three pitches, each with a falsifier a cook can run in an afternoon.
