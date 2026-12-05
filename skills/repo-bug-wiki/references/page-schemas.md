# Page schemas — the 7 page types

Every template below is copy-paste ready. Filled examples use real bug shapes so the pattern is
concrete. **Rule for all of them:** embed actual values; tag provenance; end with a `VERIFY` block.

Provenance tag is one of: `DERIVED` (static analysis, proven) · `ASSERTED` (from a test/doc) ·
`INFERRED` (LLM guess — a hypothesis, not a fact). Add `conf: high|med|low`.

`VERIFY` blocks are fenced with the info-string `verify`; each line is a shell assertion run from the
repo root that MUST exit 0. `scripts/verify_wiki.py` runs them.

---

## 1. Unit / Contract page — `units/<path>.md`

The spine node. Enriched by the other pages, but stands alone as the contract for one unit.

```md
# unit: services/extraction_jobs.py :: claim_runnable_jobs
anchor: services/extraction_jobs.py:118-164   commit: <sha>   hash: <sha256[:12]>

## contract
in:  worker_id: str, batch_id: str, lease_seconds: int
out: list[Job]  (rows transitioned queued→running, lease stamped)
pre:  lease_seconds > p99_job_runtime            [INFERRED conf: med → see invariants.md#lease]
post: every returned job has lease_expiry = now + lease_seconds  [DERIVED conf: high]

## effect surface        [DERIVED conf: high]
- DB write: UPDATE extraction_jobs SET status,lease_expiry  (mutating, NOT idempotent w/o dedup)
- reads clock: now()  → NONDETERMINISTIC (time)

## determinism class:  NONDETERMINISTIC (clock-dependent ordering + concurrent claim race)
## idempotency class:  UNSAFE — re-invocation re-claims in-flight jobs if lease < runtime

## blast radius         [DERIVED]
callers: worker_loop.py:run(), medic.py:heal_partial()
breaks-if-changed: any consumer assuming lease_expiry is absolute epoch seconds

## dumb-code flags
- magic number: default lease_seconds=300 literal at :121  ⚠ contradicts intended 7200 (invariants.md#lease)

## VERIFY
```verify
grep -Rnq "def claim_runnable_jobs" services/extraction_jobs.py
grep -Rnq "lease_expiry" services/extraction_jobs.py
```
```

---

## 2. Invariant Ledger — `invariants.md`  (Advice #1)

One `INVARIANT:` per line, each a **comparable pair with the real values** + anchor + provenance.
This is the single highest-value page. The lease-fence bug survived weeks because `300s` vs
`multi-hour` was never written as one comparable line.

```md
# Invariant Ledger

INVARIANT: claim lease (7200s) > p99 job runtime (~5400s) — services/extraction_jobs.py:121  [INFERRED conf: med]
  fails-if: lease_seconds <= p99_runtime  →  burst-then-stall (jobs re-claimed & duplicated mid-run)
  guards:   failures/ledger.md#FP-lease-fence
```verify
# the literal in code must equal the asserted safe value, not the old 300
grep -Rnq "lease_seconds *= *7200" services/extraction_jobs.py
```

INVARIANT: predicate count — AUTHORITY ghost_b_schemas.py (31) == prompt types emitted (31) — prompts/extract_v2.py  [DERIVED conf: high]
  fails-if: |authority| != |consumer|  →  silent under-extraction (prompt can only emit a subset)
  guards:   vocab/predicates.md, failures/ledger.md#FP-vocab-split
```verify
test "$(grep -oE '\"[a-z_]+\"' schemas/ghost_b_schemas.py | sort -u | wc -l | tr -d ' ')" -ge 31
```

INVARIANT: active corpus controller port == 8087 (NOT retired 8085) — config/corpus_lifecycle.yaml  [ASSERTED conf: high]
  fails-if: config points at 8085  →  requests hit a dead controller (connection refused / 404)
  guards:   runtime/truth-tables.md#controllers
```verify
! grep -Rnq "8085" config/corpus_lifecycle.yaml
```
```

**How the downstream agent uses it:** it reads a literal in code (`lease_seconds=300`) and this line
(`> 5400s`) side by side and flags the contradiction instantly. That is the entire point.

---

## 3. Vocabulary page — `vocab/<enum>.md`  (Advice #2)

One per enum/concept. Values **verbatim**, one `AUTHORITY`, and **every** consumer that must match.
Turns "same concept, three vocabularies" bugs into a mechanical diff.

```md
# VOCAB: extraction predicates
AUTHORITY: schemas/ghost_b_schemas.py :: PREDICATES   (count: 31)   [DERIVED conf: high]

## values (verbatim, from authority)
related_to, part_of, instance_of, located_in, causes, precedes, depends_on, ...  (list all 31)

## consumers — MUST MATCH authority
| consumer                         | anchor                     | count | status      |
| prompt builder                   | prompts/extract_v2.py:44   | 4     | ⚠ MISMATCH  |
| ontology                         | config/ontology.yaml       | ~20   | ⚠ MISMATCH  |
| battery gold                     | tests/gold/predicates.json | 12    | ⚠ MISMATCH  |

## VERIFY
```verify
grep -Rnq "PREDICATES" schemas/ghost_b_schemas.py
# every predicate the prompt emits must exist in the authority list
```
```

---

## 4. Specimen page — `specimens/<name>.md`  (Advice #3)

Embed the **actual rendered artifact**, not a summary. The bug is only visible when the specimen
sits next to the schema/vocab page. (Tonight's root cause was found only by rendering the live prompt:
`person|org|concept|other` in the prompt vs `Person, Organization, Location…` in the schema.)

```md
# SPECIMEN: rendered extraction prompt (live)
source: prompts/extract_v2.py :: build()   rendered-at commit: <sha>
cross-check: vocab/entity_types.md, specimens/extract_schema.md   [MUST AGREE]

## rendered prompt (verbatim)
> ...Extract entities of type: person | org | concept | other ...

## JSON schema actually sent (verbatim)
{ "entity_type": { "enum": ["Person","Organization","Location","Event","Product"] } }

## observed mismatch  [DERIVED conf: high]
prompt vocabulary {person,org,concept,other} ⊄ schema enum {Person,Organization,Location,...}
→ model returns "concept"/"other" → schema-invalid → dropped silently

## VERIFY
```verify
grep -Rnq "person | org | concept | other" prompts/extract_v2.py || grep -Rnq "concept" prompts/extract_v2.py
```
```

---

## 5. Runtime Truth Table — `runtime/truth-tables.md`  (Advice #4)

One-row lookups an LLM cross-checks configs against. Two tables minimum: **deploy mechanics** and
**endpoints/lifecycle**.

```md
# Runtime truth tables

## services — code source & deploy
| service            | code source      | deploy command (the ONLY one that ships code) | notes |
| ghost-b extractor  | baked-in-image   | docker compose up -d --build ghost-b          | restart alone ships NOTHING |
| ingest worker      | baked-in-image   | up -d --build + all 3 -f files + --profile    | API backend is separate |
| apple-ml sidecars  | rsynced copy     | re-run install_apple_mlx_runtime.sh           | git pull alone is a no-op |

## endpoints — lifecycle
| endpoint/port | service            | status  | owner        | replacement |
| :8084         | ghost-b extractor  | active  | apple-ml     | —           |
| :8085         | corpus controller  | RETIRED | corpus-svc   | :8087       |
| :8087         | corpus controller  | active  | corpus-svc   | —           |

## VERIFY
```verify
! grep -Rnq ":8085" config/
grep -Rnq "8087" config/corpus_lifecycle.yaml
```
```

**Why it matters:** "I deployed dead code with a restart" and "the lifecycle pointed at retired :8085"
are both a single-row lookup here, not tribal knowledge.

---

## 6. Failure-Pattern Ledger — `failures/ledger.md`  (Advice #5)

Each postmortem as **symptom → root cause → guarding invariant**, with shape-tags. Pattern-matching a
new symptom to an old shape is what LLMs are strongest at.

```md
# Failure-Pattern Ledger

## FP-lease-fence
symptom:    burst of completions, then total stall; workers idle but jobs stuck in 'running'
shape-tags: burst-then-stall, lease, re-claim, silent-duplication
root-cause: claim lease (300s) < job runtime (hours) → jobs re-claimed and processed twice mid-run
guard:      invariants.md#lease  (claim lease > p99 runtime)

## FP-vocab-split
symptom:    extraction yields far fewer relations than gold; no error
shape-tags: same-concept-N-vocabularies, silent-under-extraction
root-cause: prompt emits 4 predicate types; authority defines 31 → 27 never requested
guard:      invariants.md (predicate count authority == consumer), vocab/predicates.md

## FP-dead-deploy
symptom:    fix "deployed" but behavior unchanged
shape-tags: restart-ships-nothing, baked-in-image
root-cause: service code is baked into the image; a restart reuses the old layer
guard:      runtime/truth-tables.md#services (deploy command column)
```

---

## 7. Index / God-node — `index.md`

Entry map + live health. Mirrors the "god node" idea: the single page an agent starts from.

```md
# Bug Wiki — <repo> @ <commit sha>

## dashboard
- units documented: N   |  invariants: M   |  open MISMATCH flags: K
- provenance mix: DERIVED x% · ASSERTED y% · INFERRED z%   (INFERRED = unverified hypotheses)
- last drift audit: <ts>   |  stale nodes: [...]   |  VERIFY failures: [...]

## start here
- [Invariant Ledger](invariants.md)          ← check code literals against these first
- [Failure-Pattern Ledger](failures/ledger.md) ← match your symptom to a known shape
- [Runtime Truth Tables](runtime/truth-tables.md)
- vocab/  specimens/  units/

## how to use this wiki (for the debug agent)
1. Symptom in hand → grep failures/ledger.md shape-tags for a match.
2. Suspect a value → find its INVARIANT line; read the code literal next to it; a disagreement is the bug.
3. Suspect a vocabulary/schema mismatch → open the vocab + specimen pages together.
4. About to deploy → confirm the deploy command in the truth table (restart ≠ ship for baked images).
5. Treat every INFERRED claim as a hypothesis; confirm against code before acting.
```
