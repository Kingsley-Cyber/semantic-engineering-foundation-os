---
name: powerapps-audit
description: "Audit and fix Power Apps canvas pa.yaml screens (Power Fx), and weigh every claim about them by evidence. Runs Microsoft's Power Fx compiler on every formula, the pa.yaml v3.0 schema, a reference check (missing controls, cross-screen Select/Reset, variables never set), the Power CAT performance checklist (data calls per gallery or loop row, Patch inside ForAll, First(Filter), uncached data-source queries), redundancy and type-conflict scans, then ranks leads by how often each kind proved real. Fixes are count-asserted scripted edits with proof. A Bayesian ledger of Power Fx, Studio and SharePoint claims (Studio observations, docs, compiler tests, other AI tools' analyses) says how far to trust each rule and learns from every session. Use to find bugs or inefficient Power Fx, review, lint or refactor Power Apps YAML, check screens before pasting into Studio, judge another AI's findings about a Power App, record what Studio actually did, or verify edits to pa.yaml. Trigger: /powerapps-audit."
---

# powerapps-audit

Find what is wrong in Power Apps canvas YAML before Studio does, fix it with scripts, and prove each fix.
Graphify and graft do not help here: they treat Power Fx formulas as opaque text.

Two things decide how hard to push on any finding: how sure we are that the rule behind it holds in Studio, and how
often that kind of finding has turned out to be real. Both are kept as evidence ledgers (`references/bayes.md`), because
on real projects the open-source compiler, Studio, Studio's own export and other AI tools disagree, and acting on the
wrong one breaks apps.

## Laws

1. **Originals are read-only.** Copy the target folder to a backup before any edit. Fix scripts read the backup and
   write the target, so a rerun is idempotent and the backup is the `--baseline`.
2. **A scan line is a lead, not a bug.** Read the formula before calling it a bug, and check whether the owner's
   original already had it. The triage ranking says how often each code has been right before.
3. **Weigh claims by evidence.** Every rule, fact and outside suggestion has a probability in `references/beliefs.yaml`.
   Studio observations count most; the open-source compiler counts little for Studio behavior; another AI tool's
   analysis counts least and has invented column names on real projects. Repeats count once: a second AI analysis or a
   restated argument adds nothing, and a second look at the same observation shares its `fact:` key. Act on established
   and likely claims. Apply plausible ones only when the change is harmless, and call them unconfirmed. Do not act on
   doubtful ones.
4. **Every edit asserts its match count** (`scripts/paedit.py`), and `Doc.save()` refuses a file that no longer parses as
   YAML. A stale anchor or a lost indent must fail loudly.
5. **Never strip a safety wrapper.** `ParseJSON(JSON(row))` with `IfError(Text(j.Col), Blank())` in the owner's formula
   means that column may be missing in some environment. Keep it unless the owner's schema document says otherwise.
6. **Every flag closes.** Each flagged issue gets root cause, fix and proof, or an explicit owner decision.
   Anything left alone carries its reason in the report.
7. **Claim only what was proven.** The checks prove syntax, structure and references. Runtime behavior needs Studio:
   say "not run in Studio" when that is the case. An owner's Studio error message outranks a clean run.

## Run

```
~/.claude/skills/powerapps-audit/run_audit.sh <screens_dir_or_file> [--baseline <backup_dir>] [--ds "List1,'List 2'"] [--limit N] [--no-compiler]
```

| Stage | Checks | Kind |
|---|---|---|
| 1 schema | YAML parses, no duplicate keys, Microsoft pa.yaml v3.0 schema | hard error |
| 2 compiler | Power Fx compiler parse of every formula; with `--baseline`, bind diagnostics diff | hard error |
| 3 xref | missing controls, cross-screen Select/Reset/SetFocus, variables read but never set, collections never filled | hard error |
| 4 scan | Power CAT checklist + redundancy leads (codes S2-S5, E1-E20) | lead |
| 5 structure | IfError table/Boolean, type conflicts, Reset/Select targets, circular references, DisplayMode booleans, dead hidden controls | lead |
| 6 repeats | repeated statements and dead stores inside one formula | lead |
| 7 baseline | with `--baseline`: column reads that lost their ParseJSON(JSON(row)) safety, columns newly depended on | lead |
| triage | every reported code ranked by P(real) and P(fix given real) from `references/calibration.yaml` | ranking |

- Exit code 1 means a hard error in stages 1-3. Fix those first.
- Data sources are detected from Patch/Refresh/Defaults/Choices/DataSourceInfo usage. Pass `--ds` when a read-only list is missed.
- The compiler needs a dotnet SDK 8+ or Docker. The first run pulls `mcr.microsoft.com/dotnet/sdk:8.0` and NuGet packages
  into `~/.cache/powerapps-audit`; later runs take seconds.
- New project or changed scripts: `python3 ~/.claude/skills/powerapps-audit/scripts/selftest.py <screens_dir>` plants
  errors in a temp copy and checks the triage and ledger math. Every line must PASS before trusting a clean result.

## Workflow

1. **Inventory.** List screen files, control counts and data sources. Read the project's own rules first (a
   constitution, README or memory note), for example "one Select per formula" or naming conventions.
2. **Audit** the current files. Fix stage 1-3 errors before anything else.
3. **Triage** in the order the triage table prints. Read each formula; use `references/findings.md` for what each code
   means and its known false positives. A code marked "thin" has too few recorded outcomes to trust its number yet.
4. **Check the rule behind each lead.** `python3 scripts/beliefs.py show --grep "<words>"` gives the claim's posterior and
   evidence. Claims that arrive from elsewhere (an analysis the owner pastes, a forum post) go in as hypotheses:
   check every name they cite against the files, then `beliefs.py new <id> --scope studio "<claim>"` and
   `beliefs.py add <id> third_party_ai "<source>"`.
5. **Decide** per lead with the claim's band: established or likely and harmless, fix now; plausible, fix only if the
   change is harmless and say it is unconfirmed; anything that changes what users see, or rests on a doubtful claim,
   goes to the owner; otherwise leave it with a reason.
6. **Fix by script.** Back up, then edit with `paedit.Doc` (`rep`, `rrep`, `rep_in`, `set_prop`, `delete_ctrl`,
   `indent_like` for raw multi-line inserts). Use `references/fix-recipes.md`; each recipe lists its preconditions.
7. **Prove.** Rerun with `--baseline <backup>`: stages 1-3 at zero, no new non-noise compiler diagnostics, the targeted
   leads gone. Spot-read every edited formula. Run project-specific checks too (for example a SharePoint column checker).
8. **Update the ledgers.** This is how the skill gets better instead of repeating mistakes:
   - `scripts/calibrate.py record CODE --fixed N --kept N --wrong N --note "..." --project <name>` for every code you triaged.
   - `scripts/beliefs.py add <claim> <type> "<what was seen>"` when Studio, the owner or a test confirms or contradicts a
     claim (`--against` for contradictions; `--same-fact "<words>"` when it is a second look at an observation already
     recorded). Add evidence; never delete it.
   - `scripts/beliefs.py render` after any change, then reread recipes and findings that lean on a claim whose band moved.
9. **Report** in the format below. The repaste list is every file that differs from the backup (`cmp`).

## Report format

- Open with the answer: what was wrong and that it is fixed.
- **Bugs fixed**: table of Where, Problem, Fix.
- **Waste removed**: table of Where, What it was, Now. Add the size change.
- **Left alone on purpose**: one bullet each, with the reason.
- **How sure**: for any fix or advice resting on a claim below established, its band in words ("likely", "unconfirmed")
  and the observation that would settle it.
- **Decisions for the owner**: one question each.
- **Proof**: stage counts, compiler syntax errors, references, before and after numbers.
- **Ledgers**: the outcomes and evidence recorded, and any claim whose band changed.
- **Repaste**: changed files only, plus "not run in Studio" when true.

## Compiler notes

Parse mode is exact: a parse error here is a formula Studio rejects. Bind mode runs without Studio's control,
connector and SharePoint types, so it reports many false type errors. Use bind mode only through `--baseline`, where
`pfx_report.py diff` separates known noise (Studio-only functions such as Select, Notify, Navigate and User; unknown
collection schemas) from new diagnostics worth reading. Studio is stricter than the compiler in places, which is why
compiler evidence counts little for Studio claims in the ledger.

## Files

| Path | Purpose |
|---|---|
| `run_audit.sh` | one-command runner, ends with the triage ranking |
| `scripts/fxlib.py` | discovery, masking, call parsing, data-source detection |
| `scripts/paedit.py` | count-asserted YAML edits, YAML-validated saves, control deletion with reference check |
| `scripts/schema_validate.py`, `pfx_extract.py`, `pfx_report.py`, `xref.py`, `audit.py`, `structure.py`, `repeats.py` | stages 1-6 |
| `scripts/pfxcheck/` | Power Fx compiler wrapper, Microsoft.PowerFx.Core pinned to 1.8.1 |
| `scripts/baseline_diff.py` | stage 7 |
| `scripts/calibrate.py` | finding-code track record: show, record, triage |
| `scripts/beliefs.py` | claims ledger: show, add, new, render, check |
| `scripts/selftest.py` | plant-and-detect proof |
| `references/bayes.md` | how evidence is weighed: likelihood ratios, bands, Beta priors, the update loop |
| `references/beliefs.yaml` | every claim with dated evidence (source of truth) |
| `references/calibration.yaml` | every finding code's recorded outcomes |
| `references/powerfx-facts.md` | rendered from beliefs.yaml, grouped by band; read it before relying on a rule |
| `references/findings.md` | every finding code: meaning, false positives, action |
| `references/fix-recipes.md` | proven rewrites with preconditions |
| `references/pa.schema.yaml` | Microsoft pa.yaml v3.0 schema |

Sources: [Power Fx](https://github.com/microsoft/Power-Fx), [PowerApps-Tooling schema](https://github.com/microsoft/PowerApps-Tooling/tree/master/schemas/pa-yaml),
[Power CAT analyze-canvas-performance](https://github.com/microsoft/power-cat-skills).
