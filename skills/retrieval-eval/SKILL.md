---
name: retrieval-eval
description: Evaluate whether the OKF knowledge graph actually improves retrieval over raw file search. Use before claiming the graph or RAG setup works, and after material knowledge edits.
---

# Retrieval evaluation

A passing OKF schema check means the bundle is well-formed. It does **not** mean retrieval works. Do not call knowledge-graph work done without a small, real eval.

## Minimum gate

Keep a living set of queries in `docs/research/` or `knowledge/_canon/` (or a project-specific `evals/` folder). Each item has:

- **Query** — a real question the user or an agent would ask
- **Gold** — the document / section / entity that should be retrieved (canonical path + heading)
- **Negatives / contrast** — at least one nearby distractor that raw search might prefer (similar wording, wrong epistemic graph, deprecated doc, draft vs canon)
- **Why the graph should win** — e.g. entity resolution, named-graph scope, SKOS broader/narrower, typed edge, provenance filter

Run at least 5 queries, including **at least one negative/contrast case**.

## Comparison

Compare, on the same queries:

1. Raw context / filename / ripgrep-style search
2. Ordinary chunked RAG (if the project has it)
3. OKF / graph-aware retrieval (typed filters, `ir_map`, link expansion, canon-only scope)

Record precision, whether the gold chunk was in the top results, and whether a distractor outranked it. Cite the exact commands and results in the session log `verification` section.

## Stop rule

If raw papers or raw files already match the full graph design at this corpus size, say so plainly. Recommend a thin index plus the formal systems / equations you actually need, and do not grow the graph for its own sake.

## Anti-reward-hacking

Do not tune the eval set so the graph always wins. Do not drop failing queries. Do not retrieve from drafts when the question is about canon unless the query is explicitly about a draft.
