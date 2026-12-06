"""Stage 3: every reference resolves.
usage: xref.py <screens_dir_or_file>
  MISSING-CONTROL   Select/Reset/SetFocus/Navigate target or control.Property that no screen defines
  CROSS-SCREEN-CALL Select/Reset/SetFocus on another screen (Select can't cross screens)
  READ-NEVER-SET    var/loc/gbl/ctx variable read but never Set/UpdateContext/Navigate-context'd: always blank
  NEVER-FILLED      col collection read but never Collect/ClearCollect'd: always empty
  NAVIGATE-UNKNOWN  Navigate to a screen not in this set (fine if that screen exists elsewhere in the app)
Variables and collections are recognized by prefix (var, loc, gbl, ctx, col); names set in App.OnStart or
App.Formulas on files outside the set will show as READ-NEVER-SET, so audit the whole app when you can."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib
CTRL_PREFIX = r'(?:btn|lbl|txt|gal|con|cnt|cmb|drp|dd|tmr|img|ico|htm|html|att|frm|crd|shp|tgl|chk|rdo|sld|dte|dp|rect|grp|cmp|nav|rte|pen|lst|tab)'

def main(target):
    rows, ctl = fxlib.rows(target)
    screens = {n for n, v in ctl.items() if v[2] == 'Screen'}
    screen_of = {n: v[1] for n, v in ctl.items()}
    gvars, cvars, colls, bound = fxlib.written_names(rows)
    named = set()
    for r in rows:
        if r['name'] == 'App' and r['prop'] == 'Formulas':
            named |= set(re.findall(r'(?m)^\s*([A-Za-z_]\w*)\s*=', r['m']))
    bad = set()
    for r in rows:
        m, mq, f = r['m'], r['mq'], r['f']
        where = f"{r['file']}|{r['name']}|{r['prop']}"
        for fn, st, o, c in fxlib.calls(mq, {'Select', 'Reset', 'SetFocus', 'Navigate'}):
            a0 = f[fxlib.split_args(mq, o, c)[0][0]:fxlib.split_args(mq, o, c)[0][1]].strip()
            if not re.fullmatch(r'[A-Za-z_]\w*', a0) or a0 in ('Parent', 'Self', 'ThisItem'):
                continue
            if fn == 'Navigate':
                if a0 not in screens and a0 not in ctl:
                    bad.add(f'NAVIGATE-UNKNOWN {where} -> {a0}')
            elif a0 not in ctl:
                bad.add(f'MISSING-CONTROL {where} -> {fn}({a0})')
            elif screen_of[a0] != r['screen'] and r['screen'] != 'App':
                bad.add(f'CROSS-SCREEN-CALL {where} -> {fn}({a0}) on {screen_of[a0]}')
        for mo in re.finditer(r"(?<![\w.'@])(" + CTRL_PREFIX + r"[A-Z_0-9]\w*)\.([A-Z]\w*)", m):
            n = mo.group(1)
            if n not in ctl and n not in bound and n not in gvars and n not in cvars:
                bad.add(f'MISSING-CONTROL {where} -> {n}.{mo.group(2)}')
        for mo in re.finditer(r"(?<![\w.'])((?:var|loc|gbl|ctx)[A-Z]\w*)", m):
            v = mo.group(1)
            if v not in gvars and v not in cvars and v not in named and v not in bound:
                bad.add(f'READ-NEVER-SET {v} (first read in {where})')
        for mo in re.finditer(r"(?<![\w.'])(col[A-Z]\w*)", m):
            v = mo.group(1)
            if v not in colls and v not in named and v not in bound and v not in gvars:
                bad.add(f'NEVER-FILLED {v} (first read in {where})')
    # one line per name for the READ/NEVER kinds
    seen, out = set(), []
    for b in sorted(bad):
        key = b.split(' (first')[0]
        if key in seen:
            continue
        seen.add(key); out.append(b)
    for b in out:
        print('  ' + b)
    print(f'stage3 references: {len(ctl)} controls, {len(rows)} formulas, {len(out)} problems')
    return len(out)

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1]) else 0)
