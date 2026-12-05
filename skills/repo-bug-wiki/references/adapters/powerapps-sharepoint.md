# Adapter: Power Apps (canvas YAML) + SharePoint backend

This is the **Layer-0 spine** for Power Apps canvas apps whose source is the per-screen YAML you
copy out of Studio (the "copy screen → edit → paste back" workflow), backed by SharePoint lists.
Power Fx is not an LSP/AST language, so the generic skill needs this adapter to extract structure.

## What your repo looks like (assumptions)

```
screens/            # one YAML per screen, pasted from Studio (edited by hand)
  Home.yaml
  Detail.yaml
  ...
App.yaml            # STRONGLY RECOMMENDED: paste your App OnStart / Formulas here (see caveat)
datasources/        # one small schema file per SharePoint list (you fill this once)
  Projects.yaml
  Tasks.yaml
```

### Caveat that will bite you: App-level formulas are NOT in screen YAML
When you copy a **screen**, Studio does not include `App.OnStart`, named `Formulas`, or global
initializers — those live at the App level. So any global your screens read but that is `Set()` only
in OnStart will look **undefined** to the tool. Fix: paste your App's OnStart/Formulas into `App.yaml`
in the repo (one paste). Otherwise the tool lists those globals as "read, never written in-repo" — a
review list, not a hard error (they might be OnStart-defined or a real typo; you can't tell without the
App YAML).

## The SharePoint schema file (the AUTHORITY for columns + types)

Because you only paste screen YAML, there's no `DataSources/*.json`. Provide the list schema yourself —
one file per list. This is what makes column-typo and scalar-vs-record checks deterministic:

```yaml
# datasources/Projects.yaml
list: Projects
columns:
  Title:        Text
  Status:       Choice        # record → use .Value
  Owner:        Person        # record → use .DisplayName / .Email
  ClientRef:    Lookup        # record → use .Value / .Id
  Tags:         MultiChoice    # TABLE → iterate; never compare as scalar
  DueDate:      DateTime
  Budget:       Number
  IsActive:     Boolean
```

You can hand-write these, or later auto-generate from `pac` / the SharePoint REST `/fields` endpoint.

## Mapping — your goals → page types → the checkable claim

| Your goal | Page | The value-vs-value claim |
|---|---|---|
| **App.OnStart / globals** cohere across screens | Invariant Ledger + `vocab/globals.md` | every `gblX` read has a `Set(gblX` in-repo (App.yaml or a screen) **before first read** |
| **Backend formula errors** (SharePoint columns) | `vocab/<list>.md` | every column a formula references ∈ the list schema (catches typos + renamed columns) |
| **Improper scalars** | Invariant Ledger (from schema types) | a **Choice/Lookup/Person** column is used as a **record** (`.Value`/`.DisplayName`), never a bare scalar; **MultiChoice** is a table |
| **Interdependent screens** | dependency graph + blast radius | every cross-screen global/collection/`Control.Property` reference resolves |
| **Silent backend truncation** | `runtime/delegation.md` + Failure-Pattern | every `Filter/LookUp/Search/Sort` over a SharePoint list uses only **delegable** predicates |

## SharePoint-specific bug rules (encode these as invariants + failure patterns)

**1. Choice/Lookup/Person = records, not scalars.** The #1 "improper scalar" bug.
- `ThisItem.Status = "Open"` ❌  → `ThisItem.Status.Value = "Open"` ✅ (Choice)
- `ThisItem.Owner = User().FullName` ❌ → `ThisItem.Owner.DisplayName = ...` ✅ (Person)
- `ThisItem.Tags = "X"` ❌ → `"X" in ThisItem.Tags.Value` ✅ (MultiChoice is a **Table**)
Because the schema file declares the type, this is a **DERIVED** check, not a guess.

**2. Delegation — the silent 500-row truncation.** Non-delegable predicates against SharePoint return
only the first `Data row limit` (default 500) with no error. Flag as suspects when the first arg is a
known list name:
- non-delegable: `Search()`, `in` operator, `Len`/`Lower`/`Upper`/`Trim`/`IsBlank` inside a `Filter`
  predicate, filtering on calculated columns, `CountRows(Filter(...))`.
- delegable: `=`, `<`, `>`, `StartsWith`, `SortByColumns` on indexed columns, simple `And`/`Or`.
This is the "silent-fallback accounting" principle: count and surface every one.

**3. Internal vs display name.** Power Fx uses display names; a renamed SharePoint column keeps its
internal name but the app may still reference the old display name. The schema file uses display names —
keep it in sync with the list, and let the drift audit catch divergence.

## Invariant examples (`invariants.md`)

```md
INVARIANT: gblUserRole read on Detail is Set in-repo (App.yaml) — App.yaml:OnStart  [DERIVED conf: high]
  fails-if: read with no Set in-repo → undefined global (blank) OR OnStart-only (include App.yaml)
```verify
grep -Rnq "Set(gblUserRole" App.yaml screens/
```

INVARIANT: Projects.Status used as record (.Value), never bare scalar — schema Choice  [DERIVED conf: high]
  fails-if: "Status =" or "Status <>" without ".Value" → always-false compare, silent empty gallery
```verify
! grep -REn "\.Status *(=|<>) *\"" screens/
```

INVARIANT: Filter over 'Projects' is delegable (no Search/Len/in) — SharePoint 500-row cap  [INFERRED conf: med]
  fails-if: non-delegable predicate → gallery silently shows only first 500 rows
```verify
! grep -REn "Filter\(Projects,.*(Search\(|Len\(| in )" screens/
```
```

## Failure-Pattern seeds (`failures/ledger.md`)

```md
## FP-choice-as-scalar
symptom:    gallery/filter always empty though data exists; no error
shape-tags: improper-scalar, choice-column, always-false
root-cause: compared a Choice/Lookup column to a text literal without .Value
guard:      invariants.md (Choice used as record)

## FP-delegation-truncation
symptom:    only ~500 rows appear; totals/counts wrong; worse as the list grows
shape-tags: silent-truncation, delegation, sharepoint
root-cause: non-delegable Filter/Search predicate over a SharePoint list
guard:      runtime/delegation.md
```

## Run it

```bash
# 1. Layer-0 spine: extract globals/collections/context vars, def-vs-use, delegation + scalar suspects
python3 scripts/powerapps_spine.py ./screens --app App.yaml --datasources ./datasources --out .bugwiki

# 2. then generate the wiki pages (follow SKILL.md) and gate on VERIFY:
python3 scripts/verify_wiki.py .bugwiki --repo .
```

`powerapps_spine.py` is text-based (dialect-tolerant across the old `As screen` and new `Control:` YAML,
no PyYAML dependency) and tags every heuristic finding `INFERRED` so the debug agent treats it as a
hypothesis, not a fact.
