---
name: repo-bug-wiki
description: >-
  Build (and maintain) an elite, bug-hunting code wiki from a repository — a wiki
  engineered so a downstream refactor/debug agent can find bugs, not just read prose.
  Unlike ordinary auto-docs, every page holds CHECKABLE CLAIMS with concrete values
  (invariant lines, verbatim enum vocabularies, real specimens, runtime truth tables,
  a failure-pattern ledger) that an LLM can falsify by reading two values side by side.
  Use when the user wants: a code wiki / repo wiki / knowledge base for a repo; docs an
  AI agent can debug from; to catch "same concept, different vocabularies" bugs, lease/
  timeout/config mismatches, dead-code-deploys, or drift; or to make a codebase's
  non-determinism and non-idempotency legible and grep-checkable. Trigger on "bug wiki",
  "repo wiki for a debug agent", "checkable claims wiki", "invariant ledger",
  "make the codebase deterministic/idempotent legible". Also covers verifying the wiki
  against code (drift audit) and how the downstream agent consumes it.
---

# Repo Bug Wiki

Build a wiki whose job is to help a **downstream refactor/debug agent kill bugs and dumb
code** — not to describe the system. This is a forensic instrument, not documentation.

## The one rule (read this before anything else)

> **Hold checkable claims, not descriptions.**

An LLM cannot detect illogic in prose that says *"the prompt instructs the model to extract
entities."* It detects illogic when **two concrete values it can see disagree**. Most bugs are
invisible to a normal wiki precisely because the wiki describes *intent*; the bug lives in the
**diff between two artifacts the wiki never embedded** (a schema vs. a rendered prompt; a lease
value vs. a p99 runtime; a config port vs. a retired service).

So the test for every line you write:

- ✅ **Keep it** if it embeds real values and can be falsified by comparison or a `grep` — e.g.
  `INVARIANT: claim lease (7200s) > p99 job runtime (~5400s) — extraction_jobs.py:142`.
- ❌ **Cut it** if it's a summary of what the code is *supposed* to do. An LLM can't debug intent.

If a claim can't be written as *value-vs-value* or a runnable assertion, it does not go in the wiki.

## What you can and cannot promise

A wiki **cannot make code deterministic or idempotent** — those are runtime properties only the
refactor agent can change by editing code. What this wiki does instead:

1. It is **itself deterministic + idempotent** — regenerated from the same repo state it yields the
   same wiki; unchanged files are not rewritten (hash-memoized). See
   [references/generation-pipeline.md](references/generation-pipeline.md).
2. It makes the code's **non-determinism, non-idempotency, and dumb code legible and checkable** —
   every offending site becomes a row on a work-list the debug agent burns down, backed by a
   grep-able assertion.

## The content model — 7 page types

Each page type exists to make one class of bug a **mechanical diff**. Full templates + filled
examples in [references/page-schemas.md](references/page-schemas.md).

1. **Unit / Contract page** — per module or symbol cluster: in/out types, pre/postconditions,
   **effect surface**, **determinism class**, **idempotency class**, blast radius, dumb-code flags.
2. **Invariant Ledger** — one `INVARIANT:` line per line, each a **comparable pair with the actual
   values** and a code anchor. (Advice #1 — the lease-fence bug survived weeks because 300s vs
   multi-hour runtime was never written as a comparable pair.)
3. **Vocabulary page** — one per enum/concept: values **verbatim**, one `AUTHORITY:`, and **every
   `CONSUMER:`** that must match. (Advice #2 — turns "same concept, three vocabularies" into a diff:
   31 predicates vs 4 prompt types vs ~20 ontology.)
4. **Specimen page** — the **actual rendered artifact** embedded: the real prompt, the real JSON
   schema sent, one real request/response pair. (Advice #3 — the bug is only visible when the
   specimen sits next to the schema page.)
5. **Runtime Truth Table** — service → code baked-in-image|bind-mounted → deploy command; endpoint/
   port → status active|retired → owner → replacement. (Advice #4 — deploying dead code with a
   restart, or pointing at a retired `:8085`, becomes a one-row lookup.)
6. **Failure-Pattern Ledger** — each postmortem as **symptom → root cause → the invariant that now
   guards it**, with shape-tags. (Advice #5 — pattern-match a new symptom like "burst then stall" to
   an old shape in seconds.)
7. **Index / God-node** — entry map, freshness + provenance + drift dashboard, links to all of the above.

## Every page carries provenance and a VERIFY block

- **Provenance tag** on every claim: `DERIVED` (static analysis, proven) · `ASSERTED` (from tests/
  docs) · `INFERRED` (LLM guess, unverified) — plus a confidence. The downstream agent treats
  `INFERRED` as a **hypothesis**, never a fact.
- **`VERIFY` block**: grep-able assertions that must hold. A wiki that can go stale silently is a wiki
  an LLM will confidently mislead itself with. Format + the drift-audit protocol + the runner are in
  [references/verify-and-drift.md](references/verify-and-drift.md) and
  [scripts/verify_wiki.py](scripts/verify_wiki.py).

## Workflow

Build **deterministic-first** — the LLM only annotates a static spine it cannot invent. Full
mechanics in [references/generation-pipeline.md](references/generation-pipeline.md).

1. **Layer 0 — static spine (no LLM).** Enumerate units, build call/import graph, entrypoints, config
   keys, env vars, ports, service topology (docker-compose/launch files), and extract every
   enum/constant/schema **verbatim**. Content-address each unit by `hash(file+symbol+deps)` + commit SHA.
2. **Layer 1 — classify (static rules).** For each unit tag: nondeterminism sources (clock, random,
   uuid, network, fs, db, env, ordering, concurrency), side effects/mutations, **silent fallbacks /
   swallowed exceptions** (count them — never let one hide), and dumb-code smells. This is the raw
   material for invariant lines and truth tables.
3. **Layer 2 — annotate (LLM, grounded + memoized).** The LLM writes **only checkable claims**:
   invariant pairs, consumer maps, contracts. Every claim cites `file:line`, carries provenance +
   confidence, and is memoized by input hash so regeneration is idempotent. No intent-prose.
4. **Layer 3 — specimens + oracles + VERIFY.** Render and embed real specimens; emit a `VERIFY` block
   per page; where feasible emit an executable property test / assertion for each invariant so the
   debug agent gets a **failing check, not a paragraph**.
5. **Wire the index / god-node**, then run `scripts/verify_wiki.py` — it must pass before you call the
   wiki done (assert before you commit it).

## Output layout

```
<repo>/.bugwiki/
  index.md                 # god-node: map + freshness/provenance/drift dashboard
  invariants.md            # the Invariant Ledger
  vocab/<enum>.md          # one Vocabulary page per enum/concept
  specimens/<name>.md      # embedded real prompts / schemas / req-resp pairs
  runtime/truth-tables.md  # service/endpoint/port truth tables
  failures/ledger.md       # Failure-Pattern Ledger
  units/<path>.md          # Unit/Contract pages, mirroring the source tree
  .manifest.json           # commit SHA + per-node input hashes (idempotency ledger)
```

## Maintain it (or it lies)

Run the drift audit on a schedule and before any refactor pass: execute every `VERIFY` block and
re-derive every `INVARIANT` value from live code; flag drift; regenerate only stale nodes. See
[references/verify-and-drift.md](references/verify-and-drift.md).
