# Generation pipeline — deterministic + idempotent by construction

The wiki cannot make the code deterministic. It **can** be a deterministic, idempotent artifact, and
it **can** make the code's non-determinism legible. Both come from one discipline: **the LLM never
invents structure — it annotates a static spine it cannot fabricate, and its output is memoized by
input hash.**

Most LLM wikis fail here in three ways — avoid all three structurally:

- ❌ *Prose-first* (LLM writes narrative) → drifts from code, hallucinates, never reproduces.
- ❌ *Whole-repo-in-one-prompt* → nondeterministic, no incremental convergence.
- ❌ *Describes behavior instead of contracts/values* → useless for debugging (bugs are value diffs).

## The four layers

### Layer 0 — Static spine (NO LLM). Deterministic by construction.
Pure tooling; identical output for identical repo state.

- Enumerate units: files → symbols via tree-sitter / LSP / ctags / language AST.
- Graphs: call graph, import graph, entrypoints, dependency edges.
- Runtime facts: config keys, env vars, ports, service topology (parse `docker-compose*.yml`,
  `launch.json`, LaunchAgent plists, Procfiles).
- Verbatim extraction: every enum, constant, and JSON/pydantic schema — copied byte-for-byte (these
  become the Vocabulary and Specimen pages; never paraphrase them).
- **Content-address each unit:** `node_id = hash(relpath + symbol + normalized_source + dep_hashes)`.
  Record `commit_sha`. This is the idempotency key.

### Layer 1 — Effect & (non)determinism classifier (static rules; typed, not vibes).
For each unit, detect and tag:

- **Nondeterminism sources:** clock (`now`, `time`, `datetime.now`), randomness (`random`, `uuid`,
  `secrets`), network, filesystem, DB, env reads, hash/dict/set ordering, concurrency/locks.
- **Effect surface:** external mutations (DB write, file write, network POST, global mutation).
- **Silent-fallback / swallowed-exception sites:** `except: pass`, bare `except`, `.get(...,default)`
  masking absence, try/except returning a default. **Count them and list every one** — a fallback that
  isn't surfaced is how "fixed" ships broken.
- **Dumb-code smells:** dead code, duplicated logic, magic numbers, unbounded loops, missing timeouts,
  copy-paste divergence.

Layer 1 is deterministic too (rule-based). Its output is the raw material for the Invariant Ledger,
Unit determinism/idempotency classes, and the Truth Tables.

### Layer 2 — LLM annotation (grounded, provenance-tagged, memoized). The ONLY nondeterministic step.
Constrain it hard so it can't drift:

- **Input:** one unit's Layer 0/1 facts (not the whole repo). Small, bounded prompt.
- **Output contract:** only checkable claims — invariant *pairs*, consumer maps, pre/postconditions.
  Forbid intent-prose. If the model can't phrase a claim as value-vs-value or a grep, it emits nothing.
- **Grounding:** every claim cites `file:line`; every claim carries `[DERIVED|ASSERTED|INFERRED conf:…]`.
  The model may only mark `DERIVED` when the fact came from Layer 0/1; its own guesses are `INFERRED`.
- **Idempotency:** cache key = the Layer 0/1 input hash. Unchanged input → return cached annotation,
  do not re-call the model. (Temperature 0 is NOT determinism — models still drift. Hash-keyed
  memoization is the only real idempotency. Store it in `.manifest.json`.)

### Layer 3 — Specimens + oracles + VERIFY.
- **Specimens:** render the real artifact (prompt, request body, schema, one req/resp pair) and embed
  it verbatim, pinned to a commit. Cross-link the pages it MUST AGREE with.
- **Oracles:** for each invariant, emit — where feasible — an executable property test or runtime
  assertion, so the debug agent gets a *failing check*, not a paragraph. This is the difference between
  a wiki that describes and a wiki that kills bugs.
- **VERIFY:** every page gets a `verify` block of grep-able assertions (see verify-and-drift.md).

## The idempotency ledger — `.manifest.json`

```json
{
  "commit_sha": "abc123",
  "generated_at": "<ts>",
  "nodes": {
    "units/services/extraction_jobs.py.md": {
      "input_hash": "9f2c...",       // hash(Layer0+Layer1 facts)
      "provenance_mix": {"DERIVED": 7, "ASSERTED": 1, "INFERRED": 2},
      "verify_status": "pass"
    }
  }
}
```

Regeneration algorithm (idempotent + convergent):

1. Re-run Layer 0/1 → new `input_hash` per node.
2. If `input_hash` unchanged → keep the existing page (no LLM call). **Same repo state ⇒ same wiki.**
3. If changed → regenerate only that node; mark neighbors whose `dep_hashes` changed for review.
4. Update `.manifest.json`. Run `verify_wiki.py`; a node isn't "done" until its VERIFY passes.

This is the same **deterministic-first** shape that works elsewhere: cheap deterministic routers do the
structural work; the expensive nondeterministic model runs only as a thin, cached annotation layer on
top — never as the source of structure.
