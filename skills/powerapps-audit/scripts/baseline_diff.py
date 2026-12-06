"""Stage 7 (with --baseline): what the edits changed about the data the formulas depend on.
usage: baseline_diff.py <baseline_dir_or_file> <target_dir_or_file>
  TOLERANT-READ-REMOVED  the baseline read a row through ParseJSON(JSON(row)) and IfError(Text(j.Col), ...), which still
                         compiles when Col is missing from the list; the target reads Col directly. If the column is
                         absent in any environment, the target fails in Studio ("Name isn't valid").
  NEW-FIELD              a .Field the target reads that the baseline never mentions and the target never defines
                         (record key or AddColumns): usually a data-source column the app now depends on."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib

ENUMS = {'SortOrder', 'FontWeight', 'ImagePosition', 'Align', 'VerticalAlign', 'DisplayMode', 'NotificationType',
         'TimeUnit', 'Color', 'BorderStyle', 'ScreenTransition', 'JSONFormat', 'StartOfWeek', 'LayoutDirection',
         'LayoutAlignItems', 'LayoutJustifyContent', 'LayoutOverflow', 'Font', 'FormMode', 'Icon', 'Transition',
         'TextFormat', 'TextMode', 'Overflow', 'DateTimeFormat', 'Match', 'MatchOptions', 'ErrorKind', 'Direction',
         'PenMode', 'TeamsTheme', 'RemoveFlags', 'SelectedState', 'ListItemTemplate', 'GridStyle', 'Zoom', 'AlignInContainer', 'LoadingSpinner'}
ERROR_FIELDS = {'Message', 'Kind', 'Source', 'Observed', 'Details'}   # FirstError / AllErrors / Errors() records
JSON_ROW = re.compile(r"(\w+)\s*:\s*ParseJSON\(\s*JSON\(\s*(\w+)\s*,")
def by_id(target):
    rows, _ = fxlib.rows(target)
    return {(r['screen'], r['name'], r['prop']): r for r in rows}, rows

def main(base, target):
    B, brows = by_id(base); T, trows = by_id(target)
    out = collections.defaultdict(list)
    for k, b in B.items():
        t = T.get(k)
        if not t:
            continue
        for mo in JSON_ROW.finditer(b['f']):
            alias, row = mo.groups()
            wrapped = set(re.findall(r"(?<![\w.])" + re.escape(alias) + r"\.('[^']+'|\w+)", b['m'])) - {'Value'}
            now = {c for c in wrapped if re.search(r"(?<![\w.])" + re.escape(row) + r"\." + re.escape(c) + r"\b", t['m'])}
            still = {c for c in wrapped if re.search(r"(?<![\w.])" + re.escape(alias) + r"\." + re.escape(c) + r"\b", t['m'])}
            direct = sorted(now - still)
            if direct:
                out['TOLERANT-READ-REMOVED'].append(f"{'|'.join(k)}: {row}.{', '.join(direct)} now read directly (baseline used {alias} = ParseJSON(JSON({row})))")
    btext = '\n'.join(r['m'] for r in brows)
    _, tctl0 = fxlib.rows(target)
    dss = set(fxlib.detect_datasources(trows, tctl0))
    defined = set(); written = collections.defaultdict(set)
    for r in trows:
        mq = r['mq']
        for fn, st, o, c in fxlib.calls(mq, {'Patch', 'Collect', 'UpdateIf'}):
            args = fxlib.split_args(mq, o, c)
            a0 = re.sub(r'^\[@(.+?)\]', r'\1', r['f'][args[0][0]:args[0][1]].strip())
            if a0 not in dss:
                continue
            for a, b in args[1:]:   # top-level keys of record literals written to a data source are its columns
                s = mq[a:b]
                if s.strip().startswith('{'):
                    ro = a + s.index('{'); rc = fxlib.match_paren(mq, ro)
                    if rc > 0:
                        for k in fxlib.record_keys(r['f'], mq, ro, rc):
                            written[k].add(f"{r['screen']}|{r['name']}")
        defined.update(re.findall(r"[{,]\s*('[^']+'|[A-Za-z_]\w*)\s*:", r['m']))
        for fn, st, o, c in fxlib.calls(r['mq'], {'AddColumns', 'RenameColumns'}):
            args = fxlib.split_args(r['mq'], o, c)
            defined.update(r['f'][a:b].strip().strip('"') for a, b in args[1::2])
    defined = {d.strip("'") for d in defined}
    _, tctl = fxlib.rows(target)
    seen = collections.defaultdict(set)
    for r in trows:
        for mo in re.finditer(r"(\b[A-Za-z_]\w*\s*\(\s*\)|\b[A-Za-z_]\w*|\)|\]|')\.('[^']+'|[A-Za-z_]\w*)", r['m']):
            obj, f = mo.group(1), mo.group(2).strip("'")
            if obj in ENUMS or obj in tctl or obj in fxlib.SCOPE_WORDS or re.match(r"(User|Host|App|Today|Now)\s*\(", obj):
                continue   # enum member, control property, User().Email...
            if obj in ('FirstError', 'AllErrors') or (f in ERROR_FIELDS and re.search(r'\b(FirstError|AllErrors|Errors)\b', r['m'])):
                continue   # error record fields, not columns
            if (f in defined and f not in written) or re.search(r"(?<![\w])'?" + re.escape(f) + r"'?(?![\w])", btext):
                continue
            seen[f].add(f"{r['screen']}|{r['name']}")
    for f, w in written.items():
        if not re.search(r"(?<![\w])'?" + re.escape(f) + r"'?(?![\w])", btext):
            seen[f].update(w)
    for f, w in sorted(seen.items()):
        out['NEW-FIELD'].append(f"{f}: used in {len(w)} formula(s), e.g. {sorted(w)[0]}")
    for k in ('TOLERANT-READ-REMOVED', 'NEW-FIELD'):
        for x in out.get(k, []):
            print(f'  {k} {x}')
    n = sum(len(v) for v in out.values())
    print(f'stage7 baseline: {len(out.get("TOLERANT-READ-REMOVED", []))} tolerant reads removed, {len(out.get("NEW-FIELD", []))} new fields')
    return n

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
