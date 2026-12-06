---
name: abductive-ideation
description: Abductive, graph-of-thoughts ideation over any knowledge graph or structured body of knowledge. Finds new concepts where distant clusters collide, where a contradiction can be resolved, and where a pattern from one region is missing in another, then proves each idea's derivation by code and by an independent judge. Use this whenever the user wants novel or non-obvious ideas, missing concepts, gaps or "what is not explored" in a framework, taxonomy, ontology, book, codebase, research corpus, product line or story world; whenever ideas feel linear, generic or cliché; whenever they mention abduction, graph of thoughts, tree of thoughts, atom of thoughts, reasoning from the future or structural analogy; and whenever they paste a layered ideation prompt. Works on a graphify graph.json, node-link JSON, a CSV of triples or a Mermaid chart; no graph database needed. Not for summarizing a graph, lookup questions, or brainstorming with no source material.
---

# Abductive ideation over a graph

## The one idea

A model that walks a graph edge by edge returns what the graph already says. It summarizes neighbours.
New ideas sit in three places a walk never visits:

| Place | What is there | Operator |
|---|---|---|
| Between two nodes that are far apart and share nothing | A property that exists only when they meet | Cross-cluster aggregation |
| Between two nodes that oppose each other | A mechanism under which both hold | Contradiction triangulation |
| Where a pattern holds in one region and is missing in another | The concept the pattern predicts | Structural isomorphism |

This skill finds those places by code, has you do the thinking, and then checks each idea's trace by code.
The split matters: code is exact about distance and edges, and you are good at meaning. Neither does the other's job well.

**Abduction** is the logic underneath (Peirce): a surprising fact C is observed; if hypothesis H were true, C would be expected; so H is worth testing.
So every idea here names the surprising fact it explains and the observation that would prove it wrong.
An idea with no surprising fact is decoration. An idea that cannot fail is not a hypothesis.

## The stack

Six layers, with two grounding steps that a prompt alone cannot do. Work them in order.
Each layer hands a small, finished state to the next. Do not blend them: the most common failure is to judge ideas while still generating them, which prunes toward the familiar.

| Step | Name | Technique | Who |
|---|---|---|---|
| Layer 0 | Frame and anti-cliché limits | Baseline list, banned; shorthand scratch; generation kept apart from scoring | you |
| Ground A | Graph and topology audit | Clusters, distance, patterns, holes, open slots | code |
| Layer 1 | Goal pinning, reverse abduction | Reason from the future: T0, T-1, the law | you |
| Layer 2 | Divergent hypotheses, k ≥ 4 | Maieutic branches: each says what else must hold if it is true | you |
| Layer 3 | Non-linear graph transformations | Aggregation, triangulation, isomorphism | you |
| Layer 4 | State reduction and contraction | Dependency DAG, solve the independent, contract to Q_next | you |
| Ground B | Schema contract | Every trace verified against the graph | code |
| Layer 5 | Judge and re-roll | Blind solve of Q_next, independent verdict, re-roll on failure | another model or person |

Why the grounding steps exist: a model cannot tell by reading whether two nodes are adjacent, which cluster a node is in, or whether an edge exists. Code can.
Why the judge is someone else: a context that wrote an idea will find it sound. Answer equivalence is a claim, and a claim needs a test.

## What you produce

A run folder (put it where the project keeps proposals or drafts, never in its canon):

| File | Made by | Holds |
|---|---|---|
| `topology.md`, `topology.json` | `got.py audit` | Clusters, distant pairs, oppositions, patterns, holes, open slots |
| `facets.yaml` | you, when needed | The mechanism vocabulary and one label set per node |
| `ideas.yaml` | you | Target, baseline, branches, ideas with traces, findings, rejected ideas |
| `ideas.judgments.json` | `got.py judge --ingest` | The independent verdict on each idea |
| `ideas.report.md` | `got.py report` | The pitches, the trace diagrams, the verification checklists |

The script is `scripts/got.py` beside this file. Run it with `uv run <path>/got.py ...` (it declares its own dependencies), or `python3` if `networkx` and `pyyaml` are installed.

## Layer 0: Frame the run

1. Write the goal in one line: what the user wants more of, and in which vocabulary (their node types).
2. Write the **baseline**: the 5 to 10 answers a competent person gives in the first minute.
3. Ban the baseline as output. It goes in `ideas.yaml`; the checker and the judge both reject an idea that matches it.
4. Keep scratch work in shorthand (a branch claim fits in 45 words). Spend full sentences only on the final pitches.

Why: your first answers are the most probable ones. Writing them down is the cheapest way to leave them behind. Shorthand keeps the working state small, so later layers read the idea and not the prose around it.

## Ground A: Get a graph and audit it by code

Use what exists before building anything.

- A graphify `graph.json`, a node-link JSON, a triples CSV or a Mermaid chart: use it as is.
- A typed store (database, YAML, spreadsheet): export nodes with `label`, `type` and the attribute that partitions them (chapter, module, product line), plus typed edges. `references/formats.md` shows the shape.
- Only prose: build the graph with graphify (or another extractor) first.

Keep two node attributes if you can: a **type** (what kind of thing) and a **cluster** attribute (which region it belongs to). Both make the audit sharper.

```bash
uv run got.py audit GRAPH --cluster-by ATTR --out RUN_DIR
```

Read `topology.md`. Start with the verdict.

- **CONNECTED**: clusters share edges. Path distance between clusters means something. Go on.
- **ISLANDS**: clusters share almost no edges. This is common when the source keeps its parts apart (chapters, modules, departments). Distance is then undefined and no pattern can be compared across clusters. Stop and add a **facet layer**: a small closed vocabulary of mechanisms that does not belong to any cluster, with a label on every node. Read `references/facet-layer.md`, write `facets.yaml`, and rerun the audit with `--facets`.

Labelling every node is the same judgment repeated many times. Send it to the cheapest capable route the environment has (a local model, a small-tier worker), then check it by code: the audit fails on any label outside the vocabulary. Read the odd ones yourself.

How the audit feeds the layers:

| Audit section | What it lists | Use it for |
|---|---|---|
| Open slots | Most nodes of a type have an edge; these do not. With facets: the mechanisms those gaps concentrate in | The surprising facts of Layer 1 |
| Distant pairs, Collisions | Nodes in different clusters with no edge and nothing shared | Aggregation |
| Oppositions | Same on one axis, opposite on another | Triangulation |
| Analogies, Transfer candidates | Twins in different clusters; one has a pattern the other lacks | Isomorphism |
| Holes, Empty cells, Endemic values | A pattern or mechanism most clusters have and one lacks (or only one has) | Isomorphism |
| Families | Communities that form across clusters once facets join them | A view of the hidden structure |

The audit lists candidates. It does not rank meaning. Choosing which collision is worth an idea is your job.

## Layer 1: Pin the target and reason backward

Pick the surprising facts from the audit, not from intuition. Then write three lines in `ideas.yaml`:

- **T0, the target state.** State it as a paradox: two things that are both true in the end state and look incompatible now.
- **T-1, the precondition.** What must be true the moment before T0.
- **The law.** The one invariant of this system that turns T-1 into T0.

Why backward: generating forward from the present lands on the adjacent possible. Pinning the end state first forces you to invent the precondition, and that is where the new concept lives.

## Layer 2: Diverge

Write at least 4 branches. Each one is a claim about how T-1 comes to be, told through a different **lens**: a source field far from the graph's own (economics, ecology, immunology, law, logistics, music, cryptography, thermodynamics, game theory, architecture, epidemiology, and so on).
Choose a lens for its relational fit: it must have a known mechanism with the same shape as the surprising fact.

For each branch also write `predicts`: what else must hold if the branch is true. This is the maieutic step: a hypothesis earns its place by what it entails, and a branch whose prediction the graph contradicts is dead.

Write all branches before you judge any. Record every branch in `ideas.yaml`, including the ones you later kill, with the reason.

## Layer 3: Transform

Apply each operator at least once. Draw nodes from the audit and use the branches as catalysts (`from_branches` records which). `references/operators.md` has the procedure, tests, failure modes and examples for each.

| Operator | Input | Output | Quick test |
|---|---|---|---|
| Aggregation `{v1..vk} → v+` | 2 to 4 nodes from different clusters, no direct edge; the strongest non-overlapping parts of two branches | A new node with a property none of the inputs has alone | Remove one input. If the idea survives, it was not a collision. |
| Triangulation | Two opposed nodes, or two branches with a real trade-off | A bridge node: a mechanism under which both hold, with a closed loop | It is not a compromise (half of each) and not a toggle (one, then the other). |
| Isomorphism | A typed pattern made of edges that exist, and a different node set | The missing node or edge the mapping predicts | The mapping keeps relations. Shared surface words do not count. |

Then score, and only now. Rate each idea 1 to 5 on: grounded (the trace will verify), new (not in the graph, not on the baseline), mechanism (steps someone could act on), falsifiable, distinct (differs from its nearest existing node by a stated property), serves the goal.
Kill any idea under 3 on grounded or falsifiable. Move it to `rejected` with the reason.

Last, fit the survivors to the domain's own rules. If the domain says every X needs a Y, a new X arrives with its Y. A new concept that breaks the schema it enters is unfinished.

## Layer 4: Contract each idea to an atomic state

For each survivor:

1. Break the idea into sub-questions and note which depend on which (a small DAG).
2. Answer the independent ones (no incoming dependency).
3. Write those answers into the dependent ones as given conditions.
4. Drop the scratch work.
5. Write `q_next`: one self-contained question or statement. A reader with no access to this run must be able to act on it, and its answer must be the answer to the original problem.

Why: the next step, the next session or another agent inherits the state, not the history. A state that points back at "branch B" or "the previous layer" is useless to them, so the checker rejects it. Whether the state truly carries the answer is tested in Layer 5.

## Ground B: Verify the schema contract by code

```bash
uv run got.py check RUN_DIR/ideas.yaml
```

The checker confirms that every trace node exists, that aggregation inputs sit in different clusters with no direct edge, that triangulation poles are opposed, that isomorphism source edges exist and the mapping leaves a real gap, that names collide with nothing, that no idea is on the baseline, and that each `q_next` stands alone. `references/formats.md` lists every check.

When a check fails, fix the idea or drop it. Do not edit the checker, soften a threshold or relabel a failure: a trace that does not verify means the idea was a walk, not a jump.
A `warn` is allowed but must appear in the report (for example, an opposition the graph does not mark and you claim).

## Layer 5: Judge, then re-roll or release

The judge is not you. Use a different model, a fresh context that has seen none of this run, or a person. Do not tell the judge what verdict you hope for; the packets are fixed text written by the script for that reason.

```bash
uv run got.py judge ideas.yaml --emit-solve solve.jsonl                         # 1. blind-solve packets
#   give each prompt to the judge model; collect answers as JSONL (id, content)
uv run got.py judge ideas.yaml --emit-judge judge.jsonl --answers solved.jsonl  # 2. verdict packets
#   give each prompt to the judge model; collect JSON verdicts as JSONL (id, json)
uv run got.py judge ideas.yaml --ingest verdicts.jsonl --answers solved.jsonl --by <judge name>
uv run got.py check ideas.yaml --require-judge
uv run got.py report ideas.yaml -o ideas.report.md
```

Two probes per idea:

1. **Blind solve.** The judge sees only `q_next` and answers it. This is the test of answer equivalence: if a solver with no history does not reach the same mechanism, the contraction lost information.
2. **Verdict.** The judge sees the surprising fact, the target, the hypothesis, the banned baseline and the blind answer. It rules on five points: explains the fact, free of contradiction, equivalent, not a cliché, testable.

What a failed verdict means:

| Verdict | Do this |
|---|---|
| Not equivalent | Go back to Layer 4. Redo the decomposition and bake in what the blind solver lacked. |
| Does not explain, or contradiction | Go back to Layer 3 with another pair or another operator. |
| Cliché | Drop it, or return to Layer 2 with a farther lens. |
| Not testable | Rewrite the falsifier as an observation, or drop the idea. |

A changed idea needs a fresh verdict (the checker detects a stale one by hash). Re-roll an idea at most twice. After that, move it to `rejected` with the judge's reason and say so in the report. A judge can be wrong; the user can rescue a rejected idea, but you do not overrule the judge yourself.

Use two different judges when you can. One judge can be lenient and pass everything. Ingest each judge's file with its own `--by`: the script keeps the worst verdict as the record and the other beside it, so an idea is clean only when every judge passes it.

A rejected idea often still exposes a fact about the source: a gap, an orphan pair, one pattern written several times. Keep that fact in `findings` (id, title, claim, status, plus any lists). A finding is a statement about the source, not a new concept, so it needs no trace and no judge. Say in `status` why the idea behind it failed.

With no independent judge available, run without `--require-judge`. The report then marks each idea "not judged". Say that plainly.

Give the user the report in the form they read (render the Markdown if they have a reader for it). Lead with failures and warnings.

## The pitch format

Deliver at least three pitches, one per operator. `got.py report` writes them in this shape:

```
### <id>. <High-concept title>
> <One-sentence paradoxical logline>
Surprising fact it explains: <from the audit>
Graph derivation trace: [Node A] + [Node B] → [Emergent concept]   (with a diagram)
What exists only in the combination: <the emergent property>
Operational mechanics: <numbered steps; a closed loop for triangulation>
Why a linear walk misses it: <the distance, the missing edge, or the absent pattern>
What would prove it wrong: <an observation>
Atomic state (Q_next): <self-contained>
Verification checklist: <code checks and the judge's verdict>
```

## Rules that keep the output honest

- **An idea is a hypothesis.** Its provenance is `inferred`. It never enters the source's canon without the owner's decision.
- **The graph is evidence; do not add edges to make a trace pass.** If the source lacks an opposition or a pattern you need, say so in the trace and take the warning.
- **Names are new.** An emergent concept that restates an existing node is a rename, not an idea.
- **Quote the source only where it speaks.** Mark your own words as yours.
- **Equivalence is tested, never asserted.** "100% answer equivalence" is a goal a prompt cannot guarantee; the blind solve is the test.
- **Say what you did not do.** List skipped layers, unlabelled nodes and unchecked claims under `not_done` in `ideas.yaml`; the report prints them first.
- **Prove the checker once per install.** `uv run got.py selftest` shows that it rejects broken traces, stale verdicts and failed judgments.

## Reference files

| File | Read it when |
|---|---|
| `references/operators.md` | Before Layer 3: procedure, tests, failure modes and examples for the three operators |
| `references/method.md` | You want the reasoning behind the layers, or a worked run end to end |
| `references/facet-layer.md` | The audit says ISLANDS, or the nodes have no comparable attributes |
| `references/formats.md` | Writing `ideas.yaml` or `facets.yaml`, exporting a graph, judge packet formats, or reading a check code |
| `assets/ideas.template.yaml`, `assets/facets.template.yaml` | Starting the two files you write |
