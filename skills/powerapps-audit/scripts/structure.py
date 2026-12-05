"""Stage 5: structural bugs.
usage: structure.py <screens_dir_or_file>
  TYPE-CONFLICT      a variable, or a collection field, gets values of different types (Studio: "Incompatible type")
  RESET-TARGET       Reset on a control that has no value to reset (label, button, container, image...)
  SELECT-TARGET      Select on a control with no OnSelect, or one gated by DisplayMode (may not run when disabled)
  SELECT-COUNT       several Select calls in one formula (each is queued until the formula ends)
  DISPLAYMODE-BOOL   DisplayMode formula with no DisplayMode value in it
  COLOR-TEXT         colour property set to a text literal
  SELF-REFERENCE     a data property that reads itself
  CIRCULAR           data properties that depend on each other in a loop
  DEAD-CONTROL       always-hidden control that nothing references (timers and form cards excluded)
  IFERROR-TYPE       IfError whose value is a table (Collect, ClearCollect, table Patch, ForAll...) while a fallback
                     is Boolean (Notify, Clear, Set...). Studio rejects it: "Invalid argument type (Boolean). Expecting
                     a Table value instead." The open-source compiler accepts it, so stage 2 cannot see it."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib

NOT_RESETTABLE = re.compile(r'^(Classic/)?(Label|Button|GroupContainer|Container|Image|Icon|HtmlViewer|Rectangle|Shape|Circle|Video|Audio|PDF|Screen|Text@)', re.I)
TXT = {'Text', 'Concat', 'Concatenate', 'Upper', 'Lower', 'Trim', 'TrimEnds', 'Left', 'Right', 'Mid', 'Substitute',
       'Replace', 'PlainText', 'EncodeUrl', 'JSON', 'Char', 'UniChar', 'Proper', 'Base64'}
NUM = {'Value', 'CountRows', 'CountIf', 'CountA', 'Count', 'Sum', 'Len', 'Round', 'RoundUp', 'RoundDown', 'Int',
       'Abs', 'DateDiff', 'Hour', 'Minute', 'Second', 'Year', 'Month', 'Day', 'Weekday', 'Mod', 'Find', 'Rand',
       'RandBetween', 'Sqrt', 'Power', 'Exp', 'Ln', 'Log', 'Average', 'StdevP', 'VarP', 'Decimal', 'Float'}
BOOL = {'IsBlank', 'IsEmpty', 'Not', 'And', 'Or', 'IsMatch', 'StartsWith', 'EndsWith', 'IsError', 'IsNumeric',
        'IsToday', 'IsBlankOrError', 'Boolean', 'IsType'}
DATE = {'Now', 'Today', 'DateAdd', 'DateTimeValue', 'DateValue', 'Date', 'DateTime', 'EDate', 'EOMonth', 'UTCNow',
        'UTCToday', 'Workday'}
REC = {'LookUp', 'First', 'Last', 'Defaults', 'Index'}
TAB = {'Filter', 'ForAll', 'Sort', 'SortByColumns', 'AddColumns', 'ShowColumns', 'DropColumns', 'RenameColumns',
       'Table', 'Search', 'Distinct', 'GroupBy', 'Ungroup', 'Sequence', 'Split', 'MatchAll', 'FirstN', 'LastN', 'Shuffle'}
COLOR = {'RGBA', 'ColorValue', 'ColorFade'}
TIME = {'Time', 'TimeValue'}

def infer(f, mq, depth=0):
    """best-effort type of a Power Fx expression: Text, Number, Boolean, DateTime, Time, Record, Table, Color,
    Blank, or None when unknown"""
    s = f.strip(); m = mq.strip()
    if not s or depth > 6:
        return None
    off = len(f) - len(f.lstrip())
    if re.fullmatch(r'"(?:[^"]|"")*"', s) or re.fullmatch(r'\$"(?:[^"]|"")*"', s):
        return 'Text'
    if re.fullmatch(r'-?\d+(\.\d+)?', s):
        return 'Number'
    if s.lower() in ('true', 'false'):
        return 'Boolean'
    if re.fullmatch(r'Blank\(\s*\)', s):
        return 'Blank'
    if s.startswith('{'):
        return 'Record'
    if s.startswith('['):
        return 'Table'
    if re.match(r'Color\.\w+$', s):
        return 'Color'
    # operators at depth 0 only
    d = 0; top = []
    for ch in m:
        if ch in '([{':
            d += 1; top.append(' ')
        elif ch in ')]}':
            d -= 1; top.append(' ')
        else:
            top.append(ch if d == 0 else ' ')
    top = ''.join(top); ops = set()
    if re.search(r'(?<!&)&(?!&)', top):
        ops.add('&')
    if re.search(r'<>|<=|>=|(?<![<>!])=|<|>|&&|\|\|', top) or re.search(r'(?<![\w.])(And|Or|Not|in|exactin)(?!\w)', top):
        ops.add('cmp')
    if re.search(r'(?<=\S)\s*[+\-*/]\s*(?=\S)', top.strip()):
        ops.add('arith')
    if '&' in ops:
        return 'Text'
    if 'cmp' in ops:
        return 'Boolean'
    if 'arith' in ops:
        return None   # number or date arithmetic
    mo = re.match(r'([A-Z][A-Za-z]*)\s*\(', s)
    if not mo:
        return None
    fn = mo.group(1)
    o = off + mo.end() - 1; c = fxlib.match_paren(mq, o)
    if c < 0 or mq[c + 1:].strip():
        return None   # trailing member access like LookUp(...).Field
    args = fxlib.split_args(mq, o, c)
    sub = lambda a: infer(f[a[0]:a[1]], mq[a[0]:a[1]], depth + 1)
    if fn in ('If', 'Switch', 'Coalesce', 'IfError', 'With'):
        if fn == 'If':
            res = args[1::2] + ([args[-1]] if len(args) % 2 == 1 and len(args) > 2 else [])
        elif fn == 'Switch':
            res = args[2::2] + ([args[-1]] if len(args) % 2 == 0 else [])
        elif fn == 'With':
            res = [args[-1]]
        else:
            res = args
        types = {sub(a) for a in res} - {'Blank'}
        return types.pop() if len(types) == 1 and None not in types else None
    for group, name in ((TXT, 'Text'), (NUM, 'Number'), (BOOL, 'Boolean'), (DATE, 'DateTime'), (TIME, 'Time'),
                        (REC, 'Record'), (TAB, 'Table'), (COLOR, 'Color')):
        if fn in group:
            return name
    return None

def record_fields(f, mq, o, c):
    out = {}
    for a, b in fxlib.split_args(mq, o, c):
        mo = re.match(r"\s*('[^']+'|[A-Za-z_]\w*)\s*:", f[a:b])
        if mo:
            v0 = a + mo.end()
            out[mo.group(1).strip("'")] = infer(f[v0:b], mq[v0:b])
    return out

def record_literals(f, mq, a, b):
    """record literals that become rows: {..}, Table({..},..), [..], ForAll(x, {..}) (last arg)"""
    s = mq[a:b].lstrip(); i = a + (len(mq[a:b]) - len(s))
    if s.startswith('{'):
        return [(i, fxlib.match_paren(mq, i))]
    mo = re.match(r'(Table|ForAll)\s*\(', s)
    if mo:
        o = i + mo.end() - 1; c = fxlib.match_paren(mq, o)
        args = fxlib.split_args(mq, o, c)
        cand = args if mo.group(1) == 'Table' else args[-1:]
        out = []
        for x, y in cand:
            t = mq[x:y].lstrip(); j = x + (len(mq[x:y]) - len(t))
            if t.startswith('{'):
                out.append((j, fxlib.match_paren(mq, j)))
        return out
    return []

IFE_BOOL = {'Notify', 'Clear', 'Set', 'UpdateContext', 'Navigate', 'Back', 'Select', 'Reset', 'Refresh', 'Launch', 'Not',
            'IsBlank', 'IsEmpty', 'IsError', 'SetFocus', 'ResetForm', 'SubmitForm', 'NewForm', 'EditForm', 'ViewForm',
            'Download', 'Exit'}
IFE_TABLE = {'Collect', 'ClearCollect'} | TAB
IFE_TABLE_ARG = re.compile(r"\s*(ForAll|Table|Filter|ShowColumns|AddColumns|DropColumns|RenameColumns|Sort|SortByColumns|col\w+|\[)")

def last_kind(mq, a, b):
    """'table' | 'bool' | None for the last ';' statement of mq[a:b]"""
    x, y = fxlib.statements(mq, a, b)[-1]
    s = mq[x:y].strip()
    if re.fullmatch(r'true|false', s) or s.startswith('!'):
        return 'bool'
    mo = re.match(r'([A-Z]\w*)\s*\(', s)
    if not mo:
        return None
    o = x + (len(mq[x:y]) - len(mq[x:y].lstrip())) + mo.end() - 1
    c = fxlib.match_paren(mq, o)
    if c != x + len(mq[x:y].rstrip()) - 1:
        return None   # the call is not the whole statement
    fn = mo.group(1)
    if fn == 'Patch':
        args = fxlib.split_args(mq, o, c)
        return 'table' if len(args) >= 2 and IFE_TABLE_ARG.match(mq[args[1][0]:args[1][1]]) else None
    return 'table' if fn in IFE_TABLE else ('bool' if fn in IFE_BOOL else None)


def main(target):
    rows, ctl = fxlib.rows(target)
    out = collections.defaultdict(list)
    vtypes = collections.defaultdict(lambda: collections.defaultdict(list))
    ftypes = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for r in rows:
        f, m, mq = r['f'], r['m'], r['mq']; where = f"{r['file']}|{r['name']}|{r['prop']}"
        sel = 0
        for fn, st, o, c in fxlib.calls(mq):
            args = fxlib.split_args(mq, o, c)
            a0 = f[args[0][0]:args[0][1]].strip()
            if fn == 'Set' and len(args) >= 2:
                t = infer(f[args[1][0]:args[1][1]], mq[args[1][0]:args[1][1]])
                if t:
                    vtypes[a0][t].append(where)
            if fn == 'UpdateContext' and mq[args[0][0]:args[0][1]].strip().startswith('{'):
                ro = mq.index('{', args[0][0]); rc = fxlib.match_paren(mq, ro)
                for k, t in record_fields(f, mq, ro, rc).items():
                    if t:
                        vtypes[f"{r['screen']}:{k}"][t].append(where)
            if fn in ('Collect', 'ClearCollect') and len(args) >= 2 and re.fullmatch(r'col\w+', a0):
                for a, b in args[1:]:
                    for ro, rc in record_literals(f, mq, a, b):
                        if rc > 0:
                            for k, t in record_fields(f, mq, ro, rc).items():
                                if t:
                                    ftypes[a0][k][t].append(where)
            if fn == 'IfError' and len(args) >= 2 and last_kind(mq, *args[0]) == 'table' \
                    and any(last_kind(mq, a, b) == 'bool' for a, b in args[1:]):
                line = f[:st].count('\n') + 1
                out['IFERROR-TYPE'].append(f'{where} line {line}: value is a table, a fallback is Boolean; wrap the value as !IsEmpty(...)')
            if fn == 'Reset' and a0 in ctl and NOT_RESETTABLE.match(ctl[a0][2]):
                out['RESET-TARGET'].append(f'{where}: Reset({a0}) but {a0} is {ctl[a0][2]}')
            if fn == 'Select':
                sel += 1
                if a0 in ctl and ctl[a0][2] not in ('Screen',):
                    p = ctl[a0][3]
                    if not fxlib.formula_text(p.get('OnSelect')).strip():
                        out['SELECT-TARGET'].append(f'{where}: Select({a0}) but {a0} has no OnSelect')
                    elif 'DisplayMode' in p and 'Disabled' in str(p['DisplayMode']):
                        out['SELECT-TARGET'].append(f'{where}: Select({a0}) but {a0}.DisplayMode can be Disabled')
        if sel > 1:
            out['SELECT-COUNT'].append(f'{where}: {sel} Select calls')
        if r['prop'] == 'DisplayMode' and 'DisplayMode' not in f:
            out['DISPLAYMODE-BOOL'].append(f'{where}: {f[:100]}')
        if re.search(r'(Color|Fill)$', r['prop']) and re.fullmatch(r'\s*"[^"]*"\s*', f):
            out['COLOR-TEXT'].append(f'{where}: {f}')
        if not r['behavior'] and re.search(r'\bSelf\.' + re.escape(r['prop']) + r'\b', m):
            out['SELF-REFERENCE'].append(f'{where}: {f[:100]}')
    for v, ts in vtypes.items():
        ts2 = {('DateTime' if t == 'Date' else t): w for t, w in ts.items() if t != 'Blank'}
        if len(ts2) > 1:
            out['TYPE-CONFLICT'].append(f'variable {v}: ' + '; '.join(f'{t} in {w[0]}' + (f' +{len(w) - 1}' if len(w) > 1 else '') for t, w in ts2.items()))
    for col, fields in ftypes.items():
        for k, ts in fields.items():
            ts = {t: w for t, w in ts.items() if t != 'Blank'}
            if len(ts) > 1:
                out['TYPE-CONFLICT'].append(f'collection {col}.{k}: ' + '; '.join(f'{t} in {w[0]}' for t, w in ts.items()))
    # circular references among data properties
    parent = {n: (v[4][-1][0] if v[4] else v[1]) for n, v in ctl.items()}
    G = collections.defaultdict(set)
    for r in rows:
        if r['behavior']:
            continue
        for mo in re.finditer(r"(?<![\w.'])(Self|Parent|[A-Za-z_]\w*)\.([A-Z]\w*)", r['m']):
            a, p = mo.groups()
            tgt = r['name'] if a == 'Self' else (parent.get(r['name']) if a == 'Parent' else a)
            if tgt in ctl and (tgt, p) != (r['name'], r['prop']):
                G[(r['name'], r['prop'])].add((tgt, p))
    cycles = set()
    def dfs(n, stack, on):
        for x in G.get(n, ()):
            if x in on:
                cyc = stack[stack.index(x):]; k = min(range(len(cyc)), key=lambda i: cyc[i])
                cycles.add(tuple(cyc[k:] + cyc[:k])); continue
            if len(stack) < 20:
                stack.append(x); on.add(x); dfs(x, stack, on); on.discard(x); stack.pop()
    for n in list(G):
        dfs(n, [n], {n})
    for cyc in sorted(cycles):
        out['CIRCULAR'].append(' -> '.join(f'{a}.{b}' for a, b in cyc))
    # always hidden, never referenced
    alltext = '\n'.join(r['m'] for r in rows)
    for nm, (f_, s, ct, props, anc) in ctl.items():
        vis = fxlib.norm(fxlib.formula_text(props.get('Visible', 'true'))).lower()
        if vis == 'false' and not re.search(r'Timer|DataCard|Screen|App', ct) \
                and not re.search(r'(?<![\w.])' + re.escape(nm) + r'\b', alltext):
            out['DEAD-CONTROL'].append(f'{f_}|{nm} ({ct})')
    order = ['IFERROR-TYPE', 'TYPE-CONFLICT', 'CIRCULAR', 'SELF-REFERENCE', 'RESET-TARGET', 'SELECT-TARGET', 'DISPLAYMODE-BOOL',
             'COLOR-TEXT', 'DEAD-CONTROL', 'SELECT-COUNT']
    for k in order:
        for x in out.get(k, [])[:40]:
            print(f'  {k} {x}')
        if len(out.get(k, [])) > 40:
            print(f'  {k} ... {len(out[k]) - 40} more')
    total = sum(len(out.get(k, [])) for k in order)
    print(f'stage5 structure: {len(ctl)} controls, {total} leads')
    return total

if __name__ == '__main__':
    main(sys.argv[1])
