# Finding codes

Kind: **BUG** breaks or misbehaves in Studio, **PERF** wastes calls or time, **STYLE** hygiene only, **INFO** context,
**NOISE** expected false positive. Recipes refer to `fix-recipes.md`.

The Kind sets each code's prior; its live precision comes from recorded outcomes (`scripts/calibrate.py show`), and
the runner's triage table ranks a run's codes by it. The rule behind a code has its own probability in `beliefs.yaml`.

## Hard errors (stages 1-3)

| Code | Kind | Meaning | False positives | Action |
|---|---|---|---|---|
| YAML-ERROR | BUG | file does not parse | truncated notes or concept files in the folder | fix the YAML or exclude the file |
| DUPLICATE-KEY | BUG | a key appears twice; YAML keeps only the last | none | delete the stale copy |
| SCHEMA | BUG | breaks Microsoft's pa.yaml v3.0 schema (bad Control id, unknown key, formula without `=`) | very new control versions not yet in the schema | fix the structure |
| SYNTAX | BUG | Power Fx compiler rejects the formula | Studio's `%DATACARD...%` template placeholders in copied form cards; stage 2 now skips and counts them | R10 for `;;`; otherwise read the context |
| MISSING-CONTROL | BUG | Select/Reset/SetFocus target or `control.Property` not defined anywhere | prefix-named With fields or variables (filtered when detectable) | restore the control or fix the name |
| CROSS-SCREEN-CALL | BUG | Select/Reset/SetFocus on a control of another screen; Select cannot cross screens | none | move the logic or use a variable |
| READ-NEVER-SET | BUG | variable read but never Set/UpdateContext/Navigate-context'd: always blank | set in App.OnStart, App.Formulas or a screen outside the audited set | audit the whole app; otherwise set it or remove the read |
| NEVER-FILLED | BUG | collection read but never filled: always empty | filled outside the audited set | same as above |
| NAVIGATE-UNKNOWN | INFO | Navigate to a screen not in the set | screens outside the audited set | confirm the screen exists |

## Stage 4 scan

| Code | Kind | Meaning | False positives | Action |
|---|---|---|---|---|
| S2 | BUG | behavior function (Set, Patch, Navigate...) in a data property | none | move it to an On* property |
| S3 | PERF | data property reads a control on another screen; loads that screen early | intentional cross-screen reads | pass a variable instead |
| S4 | BUG | Select/Reset/SetFocus on another screen | none | as CROSS-SCREEN-CALL |
| S5 | BUG | Patch/SubmitForm/Remove on a data source with no IfError anywhere in the formula: failures are silent and success messages lie, because the next chained statement still runs (claim `chain-continues-after-error`, likely) | form OnFailure handles it | R3 |
| E1 | PERF | `First(Filter(...))` | none | R6 |
| E2 | STYLE | `CountRows(Filter(...)) > 0` style checks | small local tables: no gain | leave unless touching the formula |
| E2b | PERF | `CountRows(Filter(DataSource...))` pulls rows to count them | none | `CountIf`, or count a cached collection |
| E3 | STYLE | `Clear(col); Collect(col, ...)` | none | `ClearCollect` |
| E4 | PERF | Patch/Remove on a data source inside ForAll: one call per row | none | R3 |
| E5 | PERF | data-source query inside a gallery row: one call per row | none | pre-join into a collection |
| E6 | PERF | data-source query in a data property (Items, Default...) | the screen has no cached copy of that list | R2 when a cache exists |
| E7 | PERF | same data-source call twice in one formula | deliberate re-read before and after a write | With, or keep and note why |
| E7b | STYLE | same expression 3+ times in one formula | trivial expressions | With when editing that formula |
| E8 | PERF | independent data-source loads in sequence | later loads depend on earlier ones | `Concurrent(...)` |
| E9 | STYLE | variable or collection written but never read | read by App or screens outside the set | remove only after a whole-app search |
| E10 | PERF | data-source query evaluated once per row of another table | the inner query does not depend on the row (still one call per evaluation) | R3 or pre-load |
| E12 | INFO | formula over 6,000 characters | loaders and validators are often long | check E13 for duplication inside it |
| E13 | STYLE | same statement copy-pasted across formulas, any nesting depth; maximal blocks only | copies that must stay inline because the owner's rules limit Select, or because later statements in the same formula need the result immediately | R1 |
| E14 | STYLE | redundant idiom: `If(c,true,false)`, `Coalesce(x,Blank())`, `Not(Not(x))`, `x = true` | none | simplify |
| E15 | BUG | If/Switch whose branches are all identical: the condition does nothing | none | find the intended branch |
| E16 | STYLE | one long formula pasted on 3+ controls of a screen | none | R7 |
| E19 | INFO | nested ForAll | expanding quantities with `Sequence(qty)` is legitimate | none unless slow |
| E20 | STYLE | `Filter(x, true)` or `Filter(x, false)`: App checker warns "This predicate is a literal value and doesn't reference the input table" (claim `filter-false-literal-warning`) | none: only a literal second argument matches | R14 |

## Stage 5 structure

| Code | Kind | Meaning | False positives | Action |
|---|---|---|---|---|
| TYPE-CONFLICT | BUG | a variable or collection field gets different types (Text vs Number...) | inference is literal-based: Blank is compatible with everything; unknowns are skipped | make the types agree |
| RESET-TARGET | BUG | Reset on a control with no value (label, button, container, image) | none | remove, or Reset the intended input |
| SELECT-TARGET | BUG | Select on a control with no OnSelect, or one whose DisplayMode can be Disabled | the DisplayMode never disables at the time of the Select | point Select at an ungated button (R1) |
| SELECT-COUNT | INFO | several Select calls in one formula: each is queued until the formula ends | none | follow the project's rule |
| DISPLAYMODE-BOOL | BUG | DisplayMode formula returns a boolean | none | `If(cond, DisplayMode.Edit, DisplayMode.Disabled)` |
| COLOR-TEXT | BUG | colour property set to a text literal | none | `ColorValue("#...")` or `RGBA()` |
| SELF-REFERENCE | BUG | data property reads itself | none | break the loop |
| CIRCULAR | BUG | data properties depend on each other in a loop | `Parent.Width` style chains that Studio resolves | read both formulas |
| IFERROR-TYPE | BUG | IfError value is a table (Collect, ClearCollect, table Patch, ForAll...) and a fallback is Boolean (Notify, Clear, Set...). Studio rejected this in one app ("Invalid argument type (Boolean). Expecting a Table value instead.") and ran it in others; claim `iferror-table-boolean-rejected` is plausible | the same pattern compiling in Studio elsewhere | R13: the wrap is harmless, so apply it, but report the original as unconfirmed |
| DEAD-CONTROL | STYLE | always-hidden control that nothing references; for a button this means its OnSelect never runs | referenced only from screens outside the set (Select cannot cross screens, so hidden helper buttons are dead) | R8 |

## Stage 6 repeats

| Code | Kind | Meaning | False positives | Action |
|---|---|---|---|---|
| REPEAT | STYLE | the same Reset/Set/Clear twice in one chain | a later corrective Set after Resets that can fire OnChange | R9 |
| DEAD-STORE | STYLE | `Set(v, a)` overwritten before anything reads v; flags the UI displays are skipped | flags read by a screen outside the set | remove the first Set |

## Stage 7 baseline (with --baseline)

| Code | Kind | Meaning | False positives | Action |
|---|---|---|---|---|
| TOLERANT-READ-REMOVED | BUG | the baseline read a column through ParseJSON(JSON(row)) + IfError, which compiles even when the column is missing; the target reads it directly | the owner's schema document approves the direct read | R12 |
| NEW-FIELD | INFO | a column the target reads or writes that the baseline never mentions | computed fields with column-like names | ask the owner to confirm the column exists on the live list |

## Known noise (do not report)

- Compiler bind mode: "recognized but not supported" (Select, Notify, Navigate, User, Choices, Defaults, JSON, ParseJSON...),
  "Name isn't valid" for collection fields, Deferred or Error type cascades, "type error" when a branch ends in Select.
- Loading/busy flags that look like dead stores: the UI reads them while the formula runs.
- Hidden timers that nothing references: timers run themselves.
- Reset on modern input controls (for example ModernDatePicker): supported.
