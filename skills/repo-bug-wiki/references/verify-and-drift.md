# VERIFY blocks, drift audit, and the consumption contract

> A wiki that can go stale silently is a wiki an LLM will confidently mislead itself with.

Every page must be self-checking, and the whole wiki must be re-checkable against live code on demand.

## The `VERIFY` block

A fenced code block with info-string `verify`. Each non-blank, non-`#` line is a shell assertion run
**from the repo root** that MUST exit `0`. Put them at the bottom of every page.

````md
```verify
grep -Rnq "def claim_runnable_jobs" services/extraction_jobs.py     # anchor still exists
grep -Rnq "lease_seconds *= *7200" services/extraction_jobs.py      # the invariant's literal holds
! grep -Rnq ":8085" config/                                         # retired port is gone
test "$(grep -oE '\"[a-z_]+\"' schemas/ghost_b_schemas.py | sort -u | wc -l | tr -d ' ')" -ge 31
```
````

Assertion patterns:

- **anchor exists** — `grep -Rnq "def NAME" path` (catches a moved/renamed symbol → the page is stale).
- **literal holds** — `grep -Rnq "lease_seconds *= *7200" path` (the invariant's value is still in code).
- **forbidden value absent** — `! grep -Rnq ":8085" config/` (a retired/deleted thing didn't return).
- **count match** — compare a count in code to the asserted authority count (vocabulary drift).

Rule of thumb: **every `INVARIANT:` line should have a matching assertion.** A bare invariant with no
VERIFY is an unfalsifiable claim — the runner flags it (`bare-invariant` warning).

## Run it — `scripts/verify_wiki.py`

```bash
python3 ~/.claude/skills/repo-bug-wiki/scripts/verify_wiki.py <repo>/.bugwiki --repo <repo>
```

- Exits non-zero if any assertion fails → use it as a CI/pre-refactor gate (assert before you trust the wiki).
- `--json` for machine output; feed it to the drift-audit agent.
- Reports: per-page pass/fail, failing command + page:line, and `bare-invariant` warnings.

## Drift audit (run on a schedule and before every refactor pass)

Pages × code cross-check. Two levels:

1. **Mechanical (the script).** Run `verify_wiki.py`. Any failure = a page that no longer matches code.
2. **Semantic (an audit agent).** For each page, re-derive its Layer 0/1 facts from live code and diff
   against what the page asserts:
   - `INVARIANT` values re-extracted and re-compared (did 7200 quietly become 300 again?).
   - `AUTHORITY`/`CONSUMER` counts recomputed (did a 32nd predicate appear?).
   - Specimens re-rendered and re-diffed against their schema pages.
   - Truth-table rows re-checked against configs/compose (did a port flip active↔retired?).
   Anything that moved → mark the node stale, regenerate it (Layer 0→3), append a Failure-Pattern entry
   if the drift was itself a latent bug.

Record audit results in `index.md`'s dashboard and `.manifest.json` (`verify_status`, `last_audit`).

## Consumption contract — how the downstream debug/refactor agent uses the wiki

Give this to the debug agent as its reading protocol:

1. **Start at `index.md`**, then `invariants.md`. For any value you suspect, read the code literal and
   the INVARIANT line **side by side** — a disagreement between two concrete values is the bug. This is
   the whole design: you are looking for value-vs-value contradictions, not reading descriptions.
2. **Symptom-first?** Grep `failures/ledger.md` shape-tags. Match "burst then stall" → the lease pattern
   in seconds; the guard link tells you the exact invariant to check.
3. **Schema/vocabulary suspicion?** Open the `vocab/` page and its `specimens/` page together; compare
   verbatim value sets. Subset mismatches (prompt ⊄ schema) are silent-drop bugs.
4. **Before deploying a fix**, confirm the deploy command in `runtime/truth-tables.md`. For baked-in
   images, a restart ships nothing.
5. **Provenance discipline:** treat every `INFERRED` claim as a **hypothesis**. Confirm it against code
   (a Layer-0 fact or a passing VERIFY) before you act on it. `DERIVED`/`ASSERTED` you may trust.
6. **If a VERIFY fails while you read**, the wiki is stale on that node — trust the code, and flag the
   node for regeneration. Never act on a page whose VERIFY is red.

## Scheduling the audit (optional)

Wire `verify_wiki.py --json` into a cron/routine and alert on non-zero exit or new `bare-invariant`
warnings, so drift surfaces the day code moves — not the week a bug ships.
