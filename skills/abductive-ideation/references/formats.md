# File formats and checks

## Graph input

`got.py` reads any of these. Pick by what you already have.

| Format | Shape | Notes |
|---|---|---|
| Node-link JSON | `{"nodes": [{"id", "label", ...}], "links" or "edges": [{"source", "target", "relation"}]}` | graphify `graph.json`, networkx and d3 exports. Extra node attributes are kept. |
| Triples JSON | `{"triples": [["s", "p", "o"], ...]}` | May sit beside `nodes` to add attributes. |
| YAML | Same as either JSON shape | |
| CSV or TSV | `subject,predicate,object[,provenance]` | Header optional. |
| Mermaid | `A[Label] -->|relation| B[Label]` | One edge per line. |

Node attributes the script looks for:

| Attribute | Flag | Default |
|---|---|---|
| Type | `--type-attr` | First of `type`, `class`, `kind`, `node_type`, `file_type` that most nodes have |
| Cluster | `--cluster-by` | `community` if every node has it, else Louvain communities (fixed seed) |
| Facet hubs | `--hub-types` | Nodes whose type is `facet` |

Edge relation is read from `relation`, `predicate`, `label`, `type` or `rel`.
Relations named `contradicts`, `opposes`, `conflicts_with`, `inhibits`, `blocks`, `negates`, `trade_off`, `versus`, `competes_with`, `excludes`, `undermines` or `refutes` count as stated oppositions.

### Exporting from a typed store

When concepts already live in a database or YAML, do not re-extract them from prose. Write the node-link JSON directly:

```json
{"directed": true,
 "nodes": [{"id": "wd_retry", "label": "Retry queue", "type": "Component", "module": "jobs"}],
 "links": [{"source": "wd_retry", "target": "wd_worker", "relation": "feeds", "confidence": "EXTRACTED"}]}
```

To view it in graphify, pass the same nodes and edges to `graphify.build.build_from_json` (nodes need `file_type` and `source_file`; edges need `confidence` and `confidence_score`) and export. Use `EXTRACTED` for edges the source states and `INFERRED` for a reader's links or model labels.

## facets.yaml

```yaml
facets:
  move:                       # one question asked of every node of the types below
    question: What does this node do to get its result?
    applies_to: [Tactic]
    values: [pursue, withhold, test]
    definitions:
      pursue: closes distance to force a response
    opposes: [[pursue, withhold]]
labels:
  node_id: {move: pursue}     # key: a node id, or a label that names exactly one node. One value, or a list of two
```

A label outside `values` fails the audit. A label for an unknown node fails the audit.

## ideas.yaml

```yaml
run:
  title: ...
  goal: one line
  graph: path/to/graph.json        # relative to this file
  facets: facets.yaml              # optional
  cluster_by: module               # optional
target: {t0: ..., t_minus_1: ..., law: ...}
baseline: [five or more obvious answers, banned as output]
branches:
  - {id: A, lens: economics, claim: ..., predicts: what else must hold if true, status: merged, note: into I1}
  - {id: B, lens: ecology,   claim: ..., status: killed, kill_reason: ...}
not_done: [what was skipped or left unchecked]
rejected: [{id: X1, title: ..., operator: ..., reason: killed in scoring, or the judge's reason}]
findings: [{id: F1, title: ..., claim: a fact about the source, status: why it is not a new concept, members: [...]}]   # optional
ideas:
  - id: I1
    operator: aggregation            # aggregation | triangulation | isomorphism
    from_branches: [A, C]            # optional: branches that fed it
    title: ...
    logline: one paradoxical sentence
    surprising_fact: what in the audit this explains
    trace: {inputs: [Node A, Node B]}                   # aggregation
    # trace: {poles: [A, B], loop_return: ..., opposition: ...}   # triangulation
    # trace: {source_pattern: [[S, relation, O]], mapping: {S: T, O: "NEW: name"}}   # isomorphism
    emergent: {name: New Name, kind: node type, property: what exists only in the combination}
    mechanics: [step, step, step]
    fills: [{type: ..., name: ...}]                     # optional: the full unit the schema requires
    differs_from: [{node: ..., how: ...}]               # optional
    non_obviousness: why a walk along edges misses it
    falsifier: the observation that would count against it
    score: {grounded: 5, new: 4, mechanism: 4, falsifiable: 4, distinct: 4, goal: 5}   # optional
    provenance: inferred
    q_next: one self-contained question or statement, 15 to 160 words
```

Nodes in a trace may be written as ids or as labels. A label must match exactly one node.

## Checks

| Code | Checks | Fails when |
|---|---|---|
| K0 | Facet vocabulary | A label is outside the closed vocabulary or names an unknown node |
| K1 | Run frame | Target lines empty; fewer than 5 baseline answers; fewer than 4 branches or 3 lenses; a branch has no status; a killed branch has no reason; `from_branches` names an unknown branch. Warns on a branch claim over 45 words or with no `predicts` |
| K2 | Idea fields | A required field is empty; operator unknown; provenance is not `inferred`; fewer than 3 mechanics steps; no emergent property |
| K3 | Trace nodes | A node in the trace is not in the graph or its label is ambiguous |
| K4 aggregation | Collision | Fewer than 2 or more than 4 inputs; all inputs in one cluster; two inputs share a direct edge |
| K4 triangulation | Opposition and loop | Not exactly 2 poles; no `loop_return`; no opposition in the graph and none stated. Warns when the opposition is only stated |
| K4 isomorphism | Pattern and gap | A source edge does not exist; a pattern node is unmapped; two nodes map to one; a node maps to itself; no real target; every mapped edge already exists. Warns when source and target share a cluster |
| K5 | Novelty | The emergent name is a node of the graph, matches the baseline, or repeats another idea. Warns on a near match |
| K6 | Contraction | `q_next` refers to scratch work (branch letters, layers, "as stated above") or is not 15 to 160 words |
| K7 | Coverage | Fewer than 3 ideas, or an operator is unused |
| K8 | Logline | Warns when it is more than one sentence |
| K9 | Judge | The verdict says: does not explain, contradiction, not equivalent, cliché or not testable. With `--require-judge`: also when there is no verdict or the verdict is stale. Otherwise those two warn. Warns when the judge was the author's own context |

Exit code 1 means at least one failure. Fix the idea or drop it.

## Judge packets (Layer 5)

`got.py judge` writes and reads JSON Lines so that any model route can carry them.

| Step | File | Row |
|---|---|---|
| `--emit-solve` | out | `{"id": "<idea>@<hash>", "prompt": "..."}`: the idea's `q_next` and nothing else |
| answers | in | `{"id": same, "content" or "answer": "..."}` |
| `--emit-judge --answers` | out | `{"id": same, "prompt": "..."}`: fact, target, hypothesis, baseline, blind answer |
| `--ingest --answers --by` | in | `{"id": same, "json": {"explains": bool, "contradiction": null or text, "equivalent": bool, "cliche": bool, "testable": bool, "why": text}}` (a JSON string under `content` also works) |

The hash covers `q_next`, `emergent`, `mechanics` and `trace`. Edit any of them and the stored verdict becomes stale.
Verdicts are stored in `<ideas file stem>.judgments.json`. Do not edit that file by hand.
