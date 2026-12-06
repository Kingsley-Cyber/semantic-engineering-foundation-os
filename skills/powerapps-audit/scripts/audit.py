"""Stage 4: Power CAT checklist + redundancy scan over every formula.
usage: audit.py <screens_dir_or_file> [lines_per_section=12]
Each finding is a lead, not a verdict: read the formula before calling it a bug (references/findings.md)."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib

BEHAVIOR_FNS = {'Set', 'UpdateContext', 'Collect', 'ClearCollect', 'Clear', 'Patch', 'Navigate', 'Notify', 'Reset',
                'Select', 'Launch', 'Remove', 'RemoveIf', 'UpdateIf', 'SubmitForm', 'ResetForm', 'NewForm', 'EditForm',
                'ViewForm', 'Refresh', 'Back', 'Download', 'Copy', 'SetFocus', 'Concurrent', 'SaveData', 'LoadData',
                'ClearData', 'Exit', 'Revert'}
QUERY_FNS = {'Filter', 'LookUp', 'Search', 'CountIf', 'CountRows', 'Sum', 'First', 'Last', 'SortByColumns', 'Sort',
             'Max', 'Min', 'Average', 'Distinct', 'ShowColumns', 'AddColumns'}
LOOP_FNS = {'ForAll', 'AddColumns', 'Filter', 'LookUp', 'Sum', 'Concat', 'CountIf', 'Sort', 'SortByColumns', 'Max',
            'Min', 'Average'}
TITLES = {
    'S2': 'BUG  behavior function inside a data property',
    'S3': 'PERF control on another screen referenced',
    'S4': 'BUG  Select/Reset/SetFocus targets a control on another screen',
    'S5': 'BUG  data-source write with no IfError: failures are silent',
    'E1': 'PERF First(Filter(...)): use LookUp',
    'E2': 'STYLE CountRows(Filter(...)) compared with 0: IsEmpty reads clearer',
    'E2b': 'PERF CountRows(Filter(DataSource...)): use CountIf',
    'E3': 'STYLE Clear(col); Collect(col, ...): use ClearCollect',
    'E4': 'PERF Patch/Remove on a data source inside ForAll: one call per row',
    'E5': 'PERF data-source query inside a gallery row: one call per row',
    'E6': 'PERF data-source query in a data property: re-runs reactively; prefer a cached collection',
    'E7': 'PERF same data-source call repeated in one formula',
    'E7b': 'STYLE same expression repeated 3+ times in one formula: use With',
    'E8': 'PERF independent data-source loads in sequence: Concurrent candidate',
    'E9': 'STYLE variable/collection written but never read on these screens',
    'E10': 'PERF data-source query evaluated once per row of another table',
    'E12': 'INFO very long formula',
    'E13': 'STYLE same statement copy-pasted across formulas (any nesting depth)',
    'E14': 'STYLE redundant idiom',
    'E15': 'BUG  If/Switch whose branches are all identical',
    'E16': 'STYLE same long formula pasted on many controls: reference one control instead',
    'E19': 'INFO nested ForAll',
    'E20': 'STYLE Filter(x, true/false): App checker warns the predicate is a literal (R14)',
}

def main(target, limit=12):
    rows, ctl = fxlib.rows(target)
    ds = fxlib.detect_datasources(rows, ctl)
    DSRE = fxlib.ds_regex(ds)
    F = collections.defaultdict(list)
    def add(code, r, msg):
        F[code].append(f"{r['file']}|{r['name']}|{r['prop']} :: {re.sub(chr(10), ' ', msg)[:230]}")
    screen_of = {n: v[1] for n, v in ctl.items()}
    for r in rows:
        f, m, mq = r['f'], r['m'], r['mq']
        cl = list(fxlib.calls(mq))
        if not r['behavior']:
            for fn, st, o, c in cl:
                if fn in BEHAVIOR_FNS:
                    add('S2', r, f[st:c + 1][:120])
        for idn in set(re.findall(r"(?<![\w.'])([A-Za-z_]\w*)\.(?=[A-Z])", m)):
            if idn in ctl and screen_of[idn] != r['screen'] and ctl[idn][2] not in ('Screen', 'App', 'Component'):
                add('S3', r, f'{idn} lives on {screen_of[idn]}')
        for fn, st, o, c in cl:
            args = fxlib.split_args(mq, o, c)
            a0 = f[args[0][0]:args[0][1]].strip()
            if fn in ('Select', 'Reset', 'SetFocus') and a0 in ctl and screen_of[a0] != r['screen']:
                add('S4', r, f'{fn}({a0}) but {a0} is on {screen_of[a0]}')
            inner = mq[o + 1:c]
            if fn == 'Filter' and len(args) == 2 and f[args[1][0]:args[1][1]].strip().lower() in ('true', 'false'):
                add('E20', r, f[st:c + 1][:120])
            if fn == 'First' and re.match(r'\s*(Filter|Search)\s*\(', inner):
                add('E1', r, f[st:c + 1][:140])
            if fn == 'CountRows' and re.match(r'\s*Filter\s*\(', inner):
                if re.match(r'\s*(>\s*0|=\s*0|>=\s*1|<\s*1|<>\s*0)\b', mq[c + 1:c + 12]):
                    add('E2', r, f[st:c + 8][:140])
                fo = mq.index('(', o + 1)
                if DSRE.match(f[fo + 1:c].strip()):
                    add('E2b', r, f[st:c + 1][:140])
            if fn == 'ForAll':
                for fn2, st2, o2, c2 in fxlib.calls(mq, None, o + 1, c):
                    if fn2 in ('Patch', 'Remove', 'RemoveIf', 'SubmitForm'):
                        a = fxlib.split_args(mq, o2, c2)[0]
                        if DSRE.match(f[a[0]:a[1]].strip()):
                            add('E4', r, f[st:st + 160])
                    if fn2 == 'ForAll' and st2 > st:
                        add('E19', r, f[st:st + 110])
            if not r['behavior'] and fn in QUERY_FNS and DSRE.match(a0):
                add('E5' if r['gallery'] else 'E6', r, f[st:min(c + 1, st + 150)])
            if fn in LOOP_FNS and len(args) >= 2:
                for fn2, st2, o2, c2 in fxlib.calls(mq, {'LookUp', 'Filter', 'CountRows', 'CountIf', 'Sum', 'First', 'Search'}, args[1][0], args[-1][1]):
                    a2 = f[o2 + 1:c2].split(',')[0].strip()
                    if DSRE.match(a2):
                        add('E10', r, f'{fn}({a0[:40]} ...) runs {f[st2:c2 + 1][:110]} per row')
            if fn == 'If' and len(args) >= 3 and len(args) % 2 == 1:
                res = [fxlib.norm(f[a:b]) for a, b in args[1::2]] + [fxlib.norm(f[args[-1][0]:args[-1][1]])]
                if len(set(res)) == 1:
                    add('E15', r, f[st:min(c + 1, st + 200)])
            if fn == 'If' and len(args) == 3:
                a = [fxlib.norm(f[x:y]).lower() for x, y in args]
                if (a[1], a[2]) in (('true', 'false'), ('false', 'true')):
                    add('E14', r, 'If(c, true, false): use c or Not(c) :: ' + f[st:c + 1][:100])
            if fn == 'Coalesce' and len(args) == 2 and fxlib.norm(f[args[1][0]:args[1][1]]) == 'Blank()':
                add('E14', r, 'Coalesce(x, Blank()) is x :: ' + f[st:c + 1][:100])
            if fn == 'Not' and re.match(r'\s*Not\s*\(', inner):
                add('E14', r, 'Not(Not(x)) :: ' + f[st:c + 1][:100])
            if fn in ('Trim', 'Lower', 'Upper') and re.match(r'\s*' + fn + r'\s*\(', inner):
                add('E14', r, f'{fn}({fn}(x)) :: ' + f[st:c + 1][:100])
        for mo in re.finditer(r'(?<![<>!=:])(=|<>)\s*(true|false)\b', m):
            add('E14', r, 'compare to true/false :: ' + f[max(0, mo.start() - 50):mo.end()])
        for mo in re.finditer(r'\bClear\(\s*(\w+)\s*\)\s*;\s*Collect\(\s*\1\b', m):
            add('E3', r, f[mo.start():mo.start() + 80])
        if len(f) > 200:
            seen = collections.Counter(); text = {}
            for fn, st, o, c in cl:
                key = fxlib.norm(mq[st:c + 1])
                if len(key) >= 40 and fn not in ('Set', 'Notify', 'Reset', 'UpdateContext', 'Navigate'):
                    seen[key] += 1; text[key] = f[st:c + 1]
            for key, n in seen.items():
                isds = bool(DSRE.search(text[key]))
                if isds and n >= 2:
                    add('E7', r, f'x{n}: ' + re.sub(r'\s+', ' ', text[key])[:150])
                elif not isds and n >= 3:
                    add('E7b', r, f'x{n}: ' + re.sub(r'\s+', ' ', text[key])[:150])
        if r['behavior']:
            loads = []
            for a, b in fxlib.statements(mq):
                s = f[a:b]
                if re.match(r'\s*(?:(?:IfError|IsEmpty|Not)\s*\(\s*|!\s*)*(ClearCollect|Collect)\s*\(\s*\w+\s*,\s*(?:(?:Filter|SortByColumns|Sort|ShowColumns|AddColumns)\s*\(\s*)*' + DSRE.pattern, s):
                    loads.append(s.strip()[:70])
            if len(loads) >= 2:
                add('E8', r, ' || '.join(loads))
            if re.search(r'\b(Patch|SubmitForm|Remove|RemoveIf|UpdateIf)\s*\(', m) and not re.search(r'\bIfError\s*\(', m) \
                    and DSRE.search(m) and 'OnFailure' not in r['prop']:
                add('S5', r, 'no IfError in this formula')
        if len(f) > 6000:
            add('E12', r, f'{len(f)} chars')
    # E9: written but never read
    idents = collections.Counter(re.findall(r'\b[A-Za-z_]\w*\b', '\n'.join(r['m'] for r in rows)))
    writes = collections.Counter(); where = {}
    for r in rows:
        for mo in re.finditer(r'\b(?:Set|ClearCollect|Collect|Clear)\(\s*(\w+)', r['m']):
            writes[mo.group(1)] += 1; where.setdefault(mo.group(1), r)
        for fn, st, o, c in fxlib.calls(r['mq'], {'UpdateContext'}):
            a = fxlib.split_args(r['mq'], o, c)[0]
            if r['mq'][a[0]:a[1]].strip().startswith('{'):
                ro = r['mq'].index('{', a[0]); rc = fxlib.match_paren(r['mq'], ro)
                for k in fxlib.record_keys(r['f'], r['mq'], ro, rc):
                    writes[k] += 1; where.setdefault(k, r)
    for v, n in writes.items():
        if v in ds or f"'{v}'" in ds:
            continue
        if idents[v] - n <= 0:
            add('E9', where[v], f'{v}: {n} writes, no reads (another screen or App.OnStart may still read it)')
    # E16: one long formula pasted on 3+ controls (same screen, same property)
    grp = collections.defaultdict(list)
    for r in rows:
        if len(r['f']) >= 150 and r['ctype'] not in ('Screen', 'App', 'Component'):
            grp[(r['file'], r['prop'], fxlib.norm(r['f']))].append(r)
    for (f_, k, key), rs in grp.items():
        if len(rs) >= 3:
            F['E16'].append(f"{f_}|{','.join(x['name'] for x in rs[:8])}|{k} :: {len(rs)} copies of {len(key)} chars")
    # E13: identical top-level statements (400+ chars) in 2+ behavior formulas
    stm = collections.defaultdict(set)
    for r in rows:
        if not r['behavior']:
            continue
        for chain in fxlib.all_chains(r['mq']):
            if len(chain) < 2 and chain[0] != (0, len(r['mq'])):
                continue   # a lone argument, not a statement
            for a, b in chain:
                t = fxlib.norm(r['f'][a:b])
                if len(t) >= 400:
                    stm[t].add(f"{r['file']}|{r['name']}|{r['prop']}")
    dup_chars = 0; kept = []
    for t, locs in sorted(stm.items(), key=lambda x: -len(x[0])):
        if len(locs) < 2 or any(locs <= l2 and t in t2 for t2, l2 in kept):
            continue   # part of a bigger block already reported for the same formulas
        kept.append((t, locs)); dup_chars += len(t) * (len(locs) - 1)
        F['E13'].append(f"{len(t)} chars x{len(locs)}: {t[:70]}  @ {' ; '.join(sorted(locs))}")
    print(f'data sources: {", ".join(ds) or "none detected (pass --ds)"}')
    for code in sorted(F, key=lambda c: (c[0] != 'S', int(re.sub(r'\D', '', c) or 0), c)):
        items = F[code]
        print(f'## {code} {TITLES.get(code, "")}: {len(items)}')
        for x in items[:limit]:
            print('   ' + x)
        if len(items) > limit:
            print(f'   ... {len(items) - limit} more')
    print(f'stage4 scan: {len(rows)} formulas, {sum(len(v) for v in F.values())} leads, {dup_chars} copy-pasted chars')

if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 12)
