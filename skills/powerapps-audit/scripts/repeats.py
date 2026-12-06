"""Stage 6: statements repeated inside one chain, and dead stores.
usage: repeats.py <screens_dir_or_file>
  REPEAT      the same Reset/ResetForm/NewForm/Clear/Set statement twice in one ';' chain
  DEAD-STORE  Set(v, a) overwritten by Set(v, b) later in the same chain with no read in between, where nothing
              on screen displays v (busy/loading flags that the UI shows while the formula runs are skipped)
Before deleting a repeat, check what runs in between: a Reset can fire the target's OnChange, so a later
corrective Set may be doing real work (references/fix-recipes.md)."""
import os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib

def chains(f, mq, s, e, acc):
    stm = fxlib.statements(mq, s, e)
    if len(stm) > 1:
        acc.append(stm)
    for a, b in stm:
        i = a
        while i < b:
            mo = fxlib.CALL.search(mq, i, b)
            if not mo:
                break
            o = mo.end() - 1; c = fxlib.match_paren(mq, o)
            if c < 0 or c > b:
                break
            for x, y in fxlib.split_args(mq, o, c):
                chains(f, mq, x, y, acc)
            i = c + 1

def main(target):
    rows, ctl = fxlib.rows(target)
    shown = set()
    for r in rows:
        if not r['behavior']:
            shown |= set(re.findall(r'(?<![\w.])((?:var|loc|gbl|ctx)\w+)', r['m']))
    out = collections.defaultdict(list)
    for r in rows:
        if not r['behavior']:
            continue
        f, mq = r['f'], r['mq']; where = f"{r['file']}|{r['name']}|{r['prop']}"
        acc = []; chains(f, mq, 0, len(f), acc)
        for stm in acc:
            texts = [fxlib.norm(f[a:b]) for a, b in stm]
            seen = {}
            for i, t in enumerate(texts):
                if t and t in seen and re.match(r'(Reset|ResetForm|NewForm|Clear|Set)\(', t):
                    out['REPEAT'].append(f'{where}: {t[:100]}')
                seen.setdefault(t, i)
            for i, t in enumerate(texts):
                mo = re.match(r'Set\((\w+),', t)
                if not mo or mo.group(1) in shown:
                    continue
                v = mo.group(1)
                for j in range(i + 1, len(texts)):
                    t2 = texts[j]
                    m2 = re.match(r'Set\(' + v + r',(.*)\)$', t2)
                    if m2:
                        if not re.search(r'\b' + v + r'\b', m2.group(1)) and t != t2:
                            out['DEAD-STORE'].append(f'{where}: {t[:60]} ... then {t2[:60]}')
                        break
                    if re.search(r'\b' + v + r'\b', t2) or 'Select(' in t2:
                        break
    for k in ('REPEAT', 'DEAD-STORE'):
        for x in out[k][:40]:
            print(f'  {k} {x}')
    total = len(out['REPEAT']) + len(out['DEAD-STORE'])
    print(f'stage6 repeats: {total} leads')
    return total

if __name__ == '__main__':
    main(sys.argv[1])
