# Fix recipes

Each recipe was applied and verified on a real app (1AD DSB SPO screens, 2026-10-27). Check the preconditions first.
Every edit goes through `paedit.Doc` so a missed anchor fails instead of editing the wrong spot.

## R1 One copy of a copy-pasted block (E13)

The same loader pasted into OnVisible, a REFRESH button, a submit button and a retry button.

1. Keep the block in one button's OnSelect, usually the visible REFRESH button.
2. Replace every other copy with `Select(btnRefresh)`.

Preconditions:
- Same screen. Select cannot cross screens.
- The target button has **no DisplayMode or Visible condition** that could disable it at the time of the call;
  otherwise use a hidden helper button with neither.
- Select queues the target's OnSelect until the calling formula finishes. Nothing after the Select in the
  calling formula may need the loaded data. Resets and tab switches after it are fine.
- The project's Select rule, if any (for example one Select per formula), still holds.
- No cycle: the target must not Select the caller directly or indirectly.

Leave copies inline when a later statement in the same formula needs the result immediately (for example a
validator that computes a variable and then branches on it).

Proof: E13 no longer lists the block; xref clean; spot-read each caller.

## R2 Read a cached collection instead of the data source (E6)

Pickers whose Items and DefaultSelectedItems query a SharePoint list directly while the screen already loads that
list into a collection (and often already disables the picker until the collection is ready).

- `Items: =colCatalog`
- `DefaultSelectedItems: =Filter(colCatalog, Key in colLines.Key)`
- In OnChange, switch field names to the collection's: `m.ID` becomes `m.MasterID`, `"Vehicle:" & Text(m.ID)` becomes `m.AssetKey`.

Preconditions: the collection has every field the picker and its OnChange read (DisplayFields, SearchFields too), and
applies the same filtering (inactive rows, blank titles).
Proof: E6 gone; the delegation warnings on those properties disappear; `grep` shows no leftover old field names.

## R3 Batched Patch with error handling (E4, E10, S5)

Before: one LookUp and one Patch per row, and a success message even when saves fail.

```powerfx
With(
    {bad: Filter(colRoster, HasMismatch)},
    IfError(
        Patch(Roster, ForAll(bad As b, {ID: b.RowId}), ForAll(bad As b, {RoleKey: {Value: b.ExpectedRole}})),
        Notify("Sync failed: " & FirstError.Message, NotificationType.Error),
        Notify("Sync done.", NotificationType.Success)
    )
);
Select(btnReload)
```

`Patch(DataSource, BaseRecordsTable, ChangeRecordTable)` pairs base and change records one-for-one (Microsoft docs).
`{ID: n}` base records work for SharePoint. The third IfError argument runs only when nothing failed.

## R4 Poll for changes instead of reloading everything (timers)

Before: a timer rebuilds the whole collection every N seconds. After: read one row's change stamp; rebuild only when it moved.

```powerfx
// in the load handler, after Refresh and BEFORE the load: an edit made during the load triggers the next poll
Set(varLastMod, IfError(First(SortByColumns(Filter(List, <same predicate as the load>), "Modified", SortOrder.Descending)).Modified, Blank()));
// timer OnTimerEnd
If(Not(varBusy),
    IfError(Refresh(List), false);   // no error banner every tick while offline
    Set(varProbe, IfError(First(SortByColumns(Filter(List, <same predicate>), "Modified", SortOrder.Descending)).Modified, Blank()));
    If(Not(varLoadOk) Or IsBlank(varLoaded) Or IsBlank(varProbe) Or varProbe <> varLastMod
           Or DateDiff(varLoaded, Now(), TimeUnit.Minutes) >= 10,
        Select(btnLoad),
        Set(varChecked, Now())))
```

- Stamp before loading. A stamp taken after the load can hide an edit made in between until the next change.
- Retry while the last load failed, or a failed load with a matching stamp waits for the fallback.
- The 10-minute fallback refreshes time-based statuses (ONGOING, COMPLETE) and catches deletions, which do not move the stamp.
- A "LIVE · hh:mm" label should show the last check, not the last full load.

## R5 Surface silent truncation

`Collect`/`ClearCollect` keep at most the data row limit (500 by default, 2000 max) even when the inner Filter
delegates. If code computes a "may be truncated" flag, show it:

```powerfx
If(CountRows(colX) >= 500 And Not(Coalesce(varTrunc, false)), Notify("500+ rows in this window; some may be missing. Narrow the filter.", NotificationType.Warning));
Set(varTrunc, CountRows(colX) >= 500)
```

## R6 Small query rewrites

- `First(Filter(col, k = x))` becomes `LookUp(col, k = x)`.
- `CountRows(Filter(col, c))` becomes `CountIf(col, c)`.
- The same filter repeated per field: `With({rows: Filter(...)}, {A: CountIf(rows, S = "A"), B: CountIf(rows, S = "B")})`.

## R7 One rule, many controls (E16)

Keep the formula on one control and point the rest at it: `DisplayMode: =cmbFirstEditor.DisplayMode`.
Precondition: the copies are byte-identical (E16 checks this after whitespace normalization).

## R8 Delete dead hidden controls (DEAD-CONTROL)

`paedit.Doc.delete_ctrl(name)` refuses while anything still references the control or its children. After deleting,
rerun stage 5: a control that only the deleted one read is now dead too (a cascade).

## R9 Repeated statements in one chain (REPEAT)

- A repeated **Reset** later in the chain is a no-op when nothing in between sets that control: delete the later one.
- A repeated **Set** after a run of Resets may be corrective, because a Reset can fire the control's OnChange,
  which may change the variable. Keep the later Set.
- Two Sets in a block that must stay identical across copies (for example a routing block pasted for sequencing):
  leave them; consistency beats saving a line.

## R10 Separators

pa.yaml formulas always use US separators. `;;` is a syntax error. A trailing `;` before `)`, `,` or the end is
accepted, but remove it when touching that formula.

## R11 Writing formulas into YAML

- A plain scalar cannot contain `": "`. Write such formulas as a `|-` block scalar; `paedit.Doc.set_prop` does this.
- Formulas inside block scalars carry the property's indentation. When inserting lines with a regex, capture the
  indentation of the neighbouring line and reuse it.
- Screen-level properties (OnVisible) sit under `Screens: <name>: Properties:`. `paedit` finds both screens and controls.
- Raw multi-line inserts (new statements, a With around a record) must carry the block's indentation: use
  `Doc.indent_like(text, index)`. `Doc.save()` refuses to write YAML that no longer parses, so a slip fails loudly.

## R12 Keep JSON-tolerant column reads (TOLERANT-READ-REMOVED)

`With({j: ParseJSON(JSON(row, JSONFormat.IgnoreBinaryData & JSONFormat.IgnoreUnsupportedTypes))}, IfError(Text(j.Col), Blank()))`
reads `Col` without binding to it, so the formula compiles on lists that lack the column. Choice columns read as
`IfError(Text(j.Col.Value), Blank())` with a plain-text fallback; multi-choice as
`IfError(Concat(Table(j.Col) As u, Text(u.Value.Value), ", "), Blank())`.
Replace it with a direct `row.Col` only when the owner's schema document confirms the column and its type on every
list the app points at. Found the hard way: a COP loader stopped compiling against the live list (2026-10-29).

## R13 IfError with a table value (IFERROR-TYPE)

Studio rejected `IfError(ClearCollect(...), Clear(...))` and `IfError(Collect(...), Notify(...))` in one app and accepted the same
pattern elsewhere (claim `iferror-table-boolean-rejected`, plausible). The wrap is harmless either way. Make both sides Boolean:
`IfError(!IsEmpty(ClearCollect(col, ...)), Clear(col))`. In a chain only the last statement sets the type:
`IfError(ClearCollect(a, ...); !IsEmpty(Collect(a, ...)), Clear(a))`. The result is unchanged when nothing reads it.

## R14 Empty default selection without a warning

`Filter(list, false)` returns an empty table of the right shape, but App checker warns "This predicate is a literal
value" (E20). On a classic ComboBox's DefaultSelectedItems use `Blank()`, as spo-1ad does on 23 combo boxes (claim
`blank-default-selected-items`, plausible). Where the empty table must keep its columns (Items, a collection seed), use
`FirstN(list, 0)` (claim `firstn-zero-no-warning`, plausible). Both are unconfirmed in Studio; App checker after the
paste settles them. Do not use `{Value: ThisItem.Col}` style rewrites unless the combo box sits inside a form card where
ThisItem is the record.
