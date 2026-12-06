# repo-bug-wiki

An **elite, bug-hunting code wiki** generator — a Claude Code / agent skill.

Ordinary auto-docs describe *intent*, and an LLM cannot detect illogic in prose like *"the prompt
instructs the model to extract entities."* It detects illogic when **two concrete values it can see
disagree**. This skill builds a wiki whose every page holds **checkable claims with real values**, so a
downstream refactor/debug agent finds bugs by reading two artifacts side by side.

## The one rule

> Hold checkable claims, not descriptions. If a claim can't be written as *value-vs-value* or a runnable
> `grep`, it doesn't go in the wiki.

## What it produces

Seven page types, each turning one bug class into a mechanical diff:

1. **Unit / Contract** — types, effect surface, **determinism class**, **idempotency class**, blast radius.
2. **Invariant Ledger** — one line per invariant, as a comparable pair with the actual values
   (`claim lease (7200s) > p99 runtime (~5400s) — extraction_jobs.py:142`).
3. **Vocabulary** — one per enum: values verbatim, one `AUTHORITY`, every `CONSUMER` that must match.
4. **Specimen** — the real rendered prompt / JSON schema / request-response, embedded verbatim.
5. **Runtime Truth Table** — service → deploy mechanism; endpoint/port → active|retired → replacement.
6. **Failure-Pattern Ledger** — symptom → root cause → the invariant that now guards it.
7. **Index / God-node** — freshness, provenance, and drift dashboard.

It **cannot** make code deterministic or idempotent (only the refactor agent can, by editing code) — but
it *is* itself deterministic + idempotent (hash-memoized), and it makes every non-deterministic /
non-idempotent / dumb-code site **legible and grep-checkable**.

## How it stays honest

- **Provenance** on every claim: `DERIVED` (proven) · `ASSERTED` (from tests/docs) · `INFERRED`
  (hypothesis). The debug agent never acts on an `INFERRED` claim without confirming it against code.
- **`VERIFY` blocks** — grep-able assertions on every page.
- **Drift audit** — `scripts/verify_wiki.py` runs every assertion against live code and exits non-zero on
  drift. Use it as a pre-refactor / CI gate.

```bash
python3 scripts/verify_wiki.py <repo>/.bugwiki --repo <repo>
```

## Install

Clone into your agent's skills directory:

```bash
git clone <this-repo> ~/.claude/skills/repo-bug-wiki
```

Then invoke it by asking for a "bug wiki" / "repo wiki for a debug agent", or `/repo-bug-wiki`.

## Layout

```
SKILL.md                          # entry point + the one rule + workflow
references/page-schemas.md        # the 7 page templates, with filled examples
references/generation-pipeline.md # deterministic-first, 4-layer, hash-idempotent build
references/verify-and-drift.md    # VERIFY spec, drift audit, downstream consumption contract
scripts/verify_wiki.py            # VERIFY runner / drift gate (exit 1 on drift)
```

## Design pedigree

The content model comes from real postmortems — a lease-fence bug (300s lease vs multi-hour runtime
never written as a comparable pair), "same concept, three vocabularies" (31 predicates vs 4 prompt types
vs ~20 ontology), a dead-code deploy (restart ships nothing for a baked-in image), and a retired-port
config. Each page type exists to make one of those a one-line diff an LLM catches instantly.
