# The board file

A board records one session as a small graph. Each node is one thing the session produced: the end, a step back,
a default, a pool item, a spark, a road, a salvage, a taste rule or an idea. Each node names the nodes it came from,
so every idea carries its lineage. `scripts/board.py` checks the skeleton of the method by code and draws the graph.
It never judges meaning.

## Shape

```yaml
session:
  title: "Cleared: a reason to open a budgeting app"   # optional
  mode: live            # live, solo or kit
  lens: product         # optional: the lens from references/lenses.md
  seed: "The person's starting words, quoted"
  date: 2026-12-06      # optional
nodes:
  - id: N2
    kind: near
    text: "About to buy something and nervous"
    prov: explicit
  - id: T0
    kind: target
    text: "In a shop, phone out, the app answers 'can I afford this?' before they finish asking"
    prov: inferred
    from: [N2]
```

`assets/board.template.yaml` is a blank to start from. `assets/example-board.yaml` is the finished board of the live
session in `references/example-session.md`.

## Fields

| Field | On | Required | Meaning |
|---|---|---|---|
| `id` | every node | yes | Unique and short: `T0`, `B1`, `D3`, `N2`, `F1`, `S1`, `R2`, `V1`, `K1`, `I1` |
| `kind` | every node | yes | One of the kinds below |
| `text` | every node | yes | The thing itself, in the person's words where possible |
| `prov` | every node | yes | `explicit`: the person said it. `inferred`: you proposed or derived it. `assumed`: taken as given and never confirmed |
| `from` | any node | no | The ids this node came from: its parents |
| `flips` | any node | no | Defaults whose hidden assumption this node breaks. Defaults go here, never in `from` |
| `domain` | `far` | no | The far domain the item comes from |
| `verdict` | `road` | when decided | `keep` or `kill` |
| `why` | `road` | with a verdict | The reason for the verdict, in the words used in the session |
| `salvage_none` | killed `road` | no | Why nothing from this road survives, when no salvage node takes from it |

## Kinds

| Kind | Move | What it holds |
|---|---|---|
| `target` | 1 | The end: one concrete moment |
| `before` | 2 | A step back: what must be true one beat earlier. Its `from` points at the target or at the next step |
| `default` | 3 | An obvious version to leave behind |
| `near` | 4 | The person's own material |
| `far` | 4 | An item from the distant domain |
| `spark` | 5 | A bridge sentence. Its `from` names a near item and a far item |
| `road` | 6 | A direction, with a verdict and a reason |
| `salvage` | 6 | The part kept from a killed road. Its `from` names that road |
| `taste` | 6 | A rule learned from a kill reason. Its `from` names the road |
| `idea` | 7 | The landed idea. Its `from` names what it is built on |

## Checks

`board.py check BOARD` exits 0 when the board is complete, 1 on any failure and 2 when it cannot read the file.
`--partial` turns the method checks (M) into warnings, for a board in the middle of a live session.
`--json` prints the result as JSON.

| Code | Fails when |
|---|---|
| S1 | The file has no `session` mapping or no `nodes` list |
| S2 | `session.mode` is not live, solo or kit, or `session.seed` is empty |
| S3 | A node has no id, a duplicate id, an unknown kind, empty text or an unknown `prov` |
| S4 | A `from` names a node that is not on the board, or the node itself |
| S5 | A `from` names a default. Defaults are left behind; record a broken default with `flips` |
| S6 | A `flips` names something that is not a default |
| S7 | The `from` links form a loop |
| S8 | A road's verdict is not keep or kill, or a node that is not a road has a verdict or `salvage_none` |
| M1 | There is no target |
| M2 | No step back reaches the target through its `from` links |
| M3 | There are fewer than three defaults |
| M4 | A pool has fewer than two items (warning W1 below three) |
| M5 | No spark comes from both a near item and a far item |
| M6 | There are fewer than two roads (warning W2 below three), a road has no verdict or no reason, or no road was killed or kept |
| M7 | A killed road has no salvage and no `salvage_none` |
| M8 | There is no idea |
| M9 | An idea is built straight on a killed road, or its lineage lacks the end or a step back, a near item, a far item, a spark, a kept road, or anything the person said |
| W3 | In live mode, a kill reason was not recorded as a `taste` node |

For each idea, `check` prints its **volume**: how many distinct nodes its lineage reaches. Higher volume means more
of the session went into the idea. It is a count, not a grade: a short session can land a great idea.

## Drawing

`board.py mermaid BOARD` prints a Mermaid flowchart: parents point at children, killed roads are dashed, defaults sit
apart under *Not this*, and `flips` show as dotted lines. Paste it into any Mermaid viewer, or into a Markdown file
that a Mermaid-aware reader renders.
