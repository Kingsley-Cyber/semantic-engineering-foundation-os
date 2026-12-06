"""Shared helpers for the powerapps-audit scripts: pa.yaml discovery and walking, duplicate-key detection,
Power Fx string/comment masking, call and argument parsing, and data-source detection."""
import os, re, glob, collections
import yaml

# ---------- YAML ----------
class _DupKeyLoader(yaml.SafeLoader):
    pass
_DUPS = []
def _mapping(loader, node, deep=False):
    seen = set()
    for k, _ in node.value:
        key = loader.construct_object(k, deep=deep)
        if key in seen:
            _DUPS.append((key, k.start_mark.line + 1))
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)
_DupKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)

def load(path):
    """-> (document, [(duplicate_key, line)])"""
    del _DUPS[:]
    with open(path, encoding='utf-8') as fh:
        d = yaml.load(fh, Loader=_DupKeyLoader)
    return d, list(_DUPS)

def _is_pa(d):
    return isinstance(d, dict) and any(k in d for k in ('Screens', 'App', 'ComponentDefinitions'))

def discover(target):
    """pa.yaml sources: a file, or every *.yaml/*.yml under a folder (plus *.txt that hold a top-level 'Screens:').
    -> list of (path, doc_or_None, dup_keys, load_error)"""
    if os.path.isfile(target):
        paths = [target]
    else:
        paths = sorted(set(glob.glob(os.path.join(target, '**', '*.yaml'), recursive=True)
                           + glob.glob(os.path.join(target, '**', '*.yml'), recursive=True)))
        for p in sorted(glob.glob(os.path.join(target, '**', '*.txt'), recursive=True)):
            try:
                with open(p, encoding='utf-8', errors='ignore') as fh:
                    if re.search(r'^Screens:\s*$', fh.read(), re.M):
                        paths.append(p)
            except OSError:
                pass
    out = []
    for p in paths:
        if os.sep + '.work' + os.sep in p:
            continue
        try:
            d, dups = load(p)
        except Exception as e:  # noqa: BLE001 - report any YAML failure
            out.append((p, None, [], str(e).split('\n')[0][:200]))
            continue
        if _is_pa(d):
            out.append((p, d, dups, None))
    return out

def short(path, root):
    rel = os.path.relpath(path, root) if os.path.isdir(root) else os.path.basename(path)
    return re.sub(r'\.(pa\.)?(ya?ml|txt)$', '', rel)

def controls(d):
    """yield (screen, name, control_type, properties, ancestors[(name, type)]) for App, screens, components, controls"""
    if isinstance(d.get('App'), dict):
        yield 'App', 'App', 'App', d['App'].get('Properties') or {}, []
    for section, kind in (('Screens', 'Screen'), ('ComponentDefinitions', 'Component')):
        for s, sb in (d.get(section) or {}).items():
            sb = sb or {}
            yield s, s, kind, sb.get('Properties') or {}, []
            def walk(children, anc):
                for c in children or []:
                    for nm, b in c.items():
                        b = b or {}
                        yield s, nm, str(b.get('Control', '?')), b.get('Properties') or {}, anc
                        yield from walk(b.get('Children'), anc + [(nm, str(b.get('Control', '?')))])
            yield from walk(sb.get('Children'), [])

def formula_text(v):
    v = '' if v is None else str(v)
    return v[1:] if v.startswith('=') else v

def rows(target):
    """Every property formula: dicts with file, screen, name, ctype, prop, f (formula), m (strings masked),
    mq (strings and quoted names masked), behavior, gallery (inside a gallery template), ancestors."""
    root = target
    out, ctl = [], {}
    for path, d, dups, err in discover(target):
        if d is None:
            continue
        f = short(path, root)
        for s, nm, ct, props, anc in controls(d):
            ctl[nm] = (f, s, ct, props, anc)
            for k, v in props.items():
                t = formula_text(v)
                out.append(dict(file=f, screen=s, name=nm, ctype=ct, prop=k, f=t, m=mask(t), mq=mask(t, True),
                                behavior=k.startswith('On'), gallery=any('Gallery' in a[1] for a in anc), anc=anc))
    return out, ctl

# ---------- Power Fx text ----------
def mask(f, qid=False):
    """Blank string-literal contents and comments, keep length; qid=True also blanks 'quoted names'."""
    out = list(f); i = 0; n = len(f)
    while i < n:
        c = f[i]
        if c == '"':
            j = i + 1
            while j < n:
                if f[j] == '"':
                    if j + 1 < n and f[j + 1] == '"':
                        j += 2; continue
                    break
                j += 1
            for k in range(i + 1, min(j, n)):
                out[k] = '\n' if f[k] == '\n' else ' '
            i = j + 1; continue
        if c == "'":
            j = f.find("'", i + 1)
            if qid:
                for k in range(i + 1, j if j > 0 else n):
                    out[k] = 'q'
            i = (j + 1) if j > 0 else n; continue
        if f.startswith('//', i):
            j = f.find('\n', i); j = n if j < 0 else j
            for k in range(i, j):
                out[k] = ' '
            i = j; continue
        if f.startswith('/*', i):
            j = f.find('*/', i + 2); j = n if j < 0 else j + 2
            for k in range(i, j):
                out[k] = '\n' if f[k] == '\n' else ' '
            i = j; continue
        i += 1
    return ''.join(out)

def match_paren(m, i):
    """m[i] is an opening bracket -> index of its closing bracket in masked text, or -1"""
    d = 0
    for j in range(i, len(m)):
        if m[j] in '([{':
            d += 1
        elif m[j] in ')]}':
            d -= 1
            if d == 0:
                return j
    return -1

def split_args(m, i, j):
    """top-level comma split of m[i+1:j] -> [(start, end)]"""
    out = []; d = 0; s = i + 1
    for k in range(i + 1, j):
        ch = m[k]
        if ch in '([{':
            d += 1
        elif ch in ')]}':
            d -= 1
        elif ch == ',' and d == 0:
            out.append((s, k)); s = k + 1
    out.append((s, j))
    return out

CALL = re.compile(r"(?<![\w.'])([A-Z][A-Za-z0-9]*)\s*\(")
def calls(mq, names=None, start=0, end=None):
    """yield (function, start, open_paren, close_paren) over masked text"""
    end = len(mq) if end is None else end
    for mo in CALL.finditer(mq, start, end):
        fn = mo.group(1)
        if names and fn not in names:
            continue
        o = mo.end() - 1; c = match_paren(mq, o)
        if c > 0:
            yield fn, mo.start(), o, c

def statements(mq, s=0, e=None):
    """split mq[s:e] on top-level ';' -> [(start, end)]"""
    e = len(mq) if e is None else e
    out = []; d = 0; st = s
    for i in range(s, e):
        ch = mq[i]
        if ch in '([{':
            d += 1
        elif ch in ')]}':
            d -= 1
        elif ch == ';' and d == 0:
            out.append((st, i)); st = i + 1
    out.append((st, e))
    return out

def all_chains(mq, s=0, e=None, acc=None):
    """every ';' chain at any nesting depth -> list of [(start, end), ...] (chains of one statement included)"""
    e = len(mq) if e is None else e
    acc = [] if acc is None else acc
    stm = statements(mq, s, e)
    acc.append(stm)
    for a, b in stm:
        i = a
        while i < b:
            mo = CALL.search(mq, i, b)
            if not mo:
                break
            o = mo.end() - 1; c = match_paren(mq, o)
            if c < 0 or c > b:
                break
            for x, y in split_args(mq, o, c):
                all_chains(mq, x, y, acc)
            i = c + 1
    return acc

def norm(s):
    return re.sub(r'\s+', '', s)

def record_keys(text, mq, o, c):
    """top-level field names of a record literal text[o]=='{' .. text[c]=='}'"""
    keys = []
    for a, b in split_args(mq, o, c):
        mo = re.match(r"\s*('[^']+'|[A-Za-z_]\w*)\s*:", text[a:b])
        if mo:
            keys.append(mo.group(1).strip("'"))
    return keys

# ---------- names ----------
SCOPE_WORDS = {'ThisItem', 'ThisRecord', 'Self', 'Parent', 'App', 'Host'}
def written_names(rows_):
    """variables (Set/UpdateContext/Navigate context), collections (Collect/ClearCollect), With/As-bound names"""
    gvars, cvars, colls, bound = set(), set(), set(), set()
    for r in rows_:
        m, mq = r['m'], r['mq']
        for mo in re.finditer(r'\bSet\(\s*(\w+)', m):
            gvars.add(mo.group(1))
        for fn, st, o, c in calls(mq, {'UpdateContext', 'Navigate', 'With'}):
            args = split_args(mq, o, c)
            rec = args[0] if fn in ('UpdateContext', 'With') else (args[2] if len(args) >= 3 else None)
            if rec and mq[rec[0]:rec[1]].strip().startswith('{'):
                ro = mq.index('{', rec[0]); rc = match_paren(mq, ro)
                if rc > 0:
                    (bound if fn == 'With' else cvars).update(record_keys(r['f'], mq, ro, rc))
        for mo in re.finditer(r'\b(?:ClearCollect|Collect)\(\s*(\w+)', m):
            colls.add(mo.group(1))
        for mo in re.finditer(r'\bAs\s+([A-Za-z_]\w*)', m):
            bound.add(mo.group(1))
    # Collect(X, ...) also appends rows to a data source; a name that Defaults/Refresh/DataSourceInfo/Choices/Errors
    # also act on is a data source, not a collection
    ds_only = set()
    for r in rows_:
        for mo in re.finditer(r"\b(?:Defaults|Refresh|DataSourceInfo|Errors|Revert)\(\s*(?:\[@)?(\w+)", r['m']):
            ds_only.add(mo.group(1))
        for mo in re.finditer(r"\bChoices\(\s*(?:\[@)?(\w+)", r['m']):
            ds_only.add(mo.group(1))
    return gvars, cvars, colls - ds_only, bound

STRONG = {'Patch', 'Remove', 'RemoveIf', 'Refresh', 'Defaults', 'DataSourceInfo', 'UpdateIf', 'Choices', 'Errors', 'Revert'}
CHAIN = {'Filter', 'Search', 'Sort', 'SortByColumns', 'ShowColumns', 'AddColumns', 'DropColumns', 'RenameColumns',
         'FirstN', 'LastN', 'Distinct'}

def fed_source(mq, f, a, b):
    """the table a ClearCollect/Collect argument loads: follow first arguments through table functions to a bare name"""
    for _ in range(12):
        a += len(mq[a:b]) - len(mq[a:b].lstrip())
        mo = re.match(r'([A-Za-z_]\w*)\s*\(', mq[a:b])
        if not mo or mo.group(1) not in CHAIN:
            break
        o = a + mo.end() - 1; c = match_paren(mq, o)
        if c < 0:
            return None
        a, b = split_args(mq, o, c)[0]
    name = re.sub(r'^\[@(.+?)\]', r'\1', f[a:b].strip())
    return name if re.fullmatch(r"'[^']+'|[A-Za-z_]\w*", name) else None
WEAK = {'Filter', 'LookUp', 'Search', 'CountIf', 'SortByColumns', 'Sort', 'First', 'Last', 'ShowColumns',
        'AddColumns', 'DropColumns', 'Distinct', 'ForAll', 'Sum', 'Concat', 'CountRows', 'Max', 'Min', 'Average', 'GroupBy'}
def detect_datasources(rows_, ctl, override=None):
    """Data-source names: from --ds/POWERAPPS_AUDIT_DS, else names that Patch/Refresh/Defaults/Choices/... act on
    (strong), or that 2+ queries read (weak), minus collections, variables, controls and scope-bound names."""
    override = override or os.environ.get('POWERAPPS_AUDIT_DS')
    if override:
        return [x.strip() for x in override.split(',') if x.strip()]
    gvars, cvars, colls, bound = written_names(rows_)
    skip = set(ctl) | gvars | cvars | colls | bound | SCOPE_WORDS
    score = collections.Counter()
    strong = set()
    hits = collections.defaultdict(list)   # name -> [(row, start)] of its query calls
    for ri, r in enumerate(rows_):
        mq, f = r['mq'], r['f']
        for fn, st, o, c in calls(mq, {'ClearCollect', 'Collect'}):
            for a, b in split_args(mq, o, c)[1:]:
                n = fed_source(mq, f, a, b)
                if n and n.strip("'") not in skip and n not in skip:
                    score[n] += 3; strong.add(n); hits[n].append((ri, a))
        for fn, st, o, c in calls(mq, STRONG | WEAK):
            a, b = split_args(mq, o, c)[0]
            a0 = f[a:b].strip()
            a0 = re.sub(r'^\[@(.+?)\]', r'\1', a0)
            if fn == 'Choices':
                a0 = re.sub(r"\.('[^']+'|\w+)$", '', a0)
            if not re.fullmatch(r"'[^']+'|[A-Za-z_]\w*", a0) or a0.strip("'") in skip or a0 in skip:
                continue
            score[a0] += 3 if fn in STRONG else 1
            hits[a0].append((ri, st))
            if fn in STRONG:
                strong.add(a0)
    # a name queried only inside the row predicate of a query on a strong data source is a column of that
    # source (First(Email).Email on a Person column), not a data source
    def inside_ds_predicate(ri, pos):
        mq, f = rows_[ri]['mq'], rows_[ri]['f']
        for fn, st, o, c in calls(mq, WEAK):
            if not (o < pos < c):
                continue
            args = split_args(mq, o, c)
            a0 = re.sub(r'^\[@(.+?)\]', r'\1', f[args[0][0]:args[0][1]].strip())
            if a0 in strong and any(x <= pos < y for x, y in args[1:]):
                return True
        return False
    for n in list(score):
        if n not in strong and all(inside_ds_predicate(ri, pos) for ri, pos in hits[n]):
            del score[n]
    return sorted(n for n, w in score.items() if w >= 2)

def ds_regex(names):
    if not names:
        return re.compile(r'(?!x)x')
    alts = '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    return re.compile(r"(?:\[@)?(?:" + alts + r")\]?(?![\w'])")
