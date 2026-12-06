# The facet layer

## When you need it

- The audit says **ISLANDS**: clusters share almost no edges.
- Or the nodes have names and prose but no attribute you can compare across clusters.

Without a way to compare nodes across clusters, "distant" has no meaning and no pattern can be mapped from one cluster onto another. The facet layer supplies that comparison.

## What it is

A **facet** is one question you can ask of every node of a type, with a small closed set of answers.
A facet value is a mechanism: what the node does, not what it is about.

| Good facet (mechanism) | Poor facet (topic) |
|---|---|
| `move`: pursue, withhold, test, perform | `theme`: love, money, family |
| `failure`: silent, loud, delayed, cascading | `area`: frontend, backend |
| `control`: time, heat, ratio, agitation | `course`: starter, main |

Topic facets rebuild the clusters you already have. Mechanism facets cut across them, and that is the point.

## How to design the vocabulary

1. Read 15 to 20 nodes spread over all clusters and all types.
2. For each node type, pick 1 to 3 questions. One facet per question.
3. Give each facet 6 to 14 values. Fewer and everything matches; more and nothing does.
4. Write one line per value: what it means and how it differs from its nearest value.
5. Mark the pairs of values that oppose each other (`opposes`). Triangulation feeds on these.
6. Allow no "other". When a node fits nothing, the vocabulary is wrong: add or split a value, then relabel.
7. Prefer one value per facet per node. Allow two only where the node truly does both.

The vocabulary is a small SKOS-style scheme: values can carry a broader term and a definition. Keep it in `facets.yaml` (template in `assets/`).

## How to label

Labelling is the same judgment over every node. Do not spend the main model on it when a cheaper route exists.

Prompt shape that works for a small or local model, one node per request, JSON out:

```
You label one concept with a closed vocabulary. Use only the listed values.
Facet "<name>": <question>
Values:
- <value>: <one-line definition>
...
Concept type: <type>
Concept: <label>
Text: <the node's own text>
Return JSON: {"<facet>": "<value>", "why": "<12 words, quoting the text>"}
If no value fits, return {"<facet>": "NONE", "why": "..."}.
```

Then check, in this order:

1. **By code:** every label is in the vocabulary (`got.py audit --facets` fails otherwise). Count `NONE`: each one is a vocabulary gap.
2. **Distribution:** a value that takes more than 40 percent of a type is too broad; a value used once may be noise or a real endemic. Read both.
3. **By reading:** read a sample (about 10 percent, and every label whose `why` does not quote the text). Fix by hand and record that you did.

**Speed rule: a closed-vocabulary label needs no reasoning.** Send it to the fastest model with thinking off. Reasoning adds time and no accuracy here. Measured on one run of 147 concepts: about 13 s per item with thinking on low, about 0.8 s per item with thinking off, on the same box. Run a pilot of five items first and read the seconds per item before the full batch.

4. **By a second model:** label a sample of about 30 again with a different model and count the agreement. Report the number. Agreement under about 75 percent on a facet means its values overlap: sharpen the definitions.

Model labels are provenance `inferred`. Say so in the report.

## Two ways to store it

- **A facets file** (`--facets facets.yaml`): simplest. The graph file stays as the source wrote it.
- **Hub nodes in the graph:** one node per facet value with `type: facet`, `facet: <name>` and `value: <value>` (the label is used when `value` is absent), joined to each labelled node. Use this when you want the layer visible in a graph viewer. The audit sets hub nodes aside before it measures distance, so a shared hub never counts as a path.

## What the audit does with it

| Output | Built from |
|---|---|
| Collisions | Pairs in different clusters with no shared value, rare values first |
| Analogies | Same-type pairs in different clusters that share values |
| Oppositions | Same-type pairs holding values the vocabulary marks as opposed |
| Empty cells | A value half the clusters use and one does not |
| Endemic values | A value only one cluster uses |
| Transfer candidates | Near twins where one has a typed edge the other lacks |
| Families | Communities that appear once facet values join the clusters |
