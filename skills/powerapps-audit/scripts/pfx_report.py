"""Stage 2 output.
  pfx_report.py parse <in.json> <parse.json>                     syntax errors with the offending text
  pfx_report.py diff <in_before> <check_before> <in_after> <check_after>
      compiler diagnostics that got worse after an edit. Without Studio's control, connector and SharePoint types
      most bind diagnostics are noise, so only a rise in a non-noise category is a lead; read the formula to confirm."""
import sys, json, re, collections
NOISE = re.compile(
    r"recognized but not supported|unknown or unsupported function|Name isn't valid|on (Error|Unknown) values"
    r"|Expecting a (Error|Deferred) value|types can't be compared: (Error|Deferred|Unknown)|\((Error|Deferred)\)"
    r"|Invalid argument type\.$|because of a type error|has some invalid arguments"
    r"|item you are trying to put into a (record|table)|The specified column .* does not exist|Deprecated use of"
    r"|Invalid argument type\. Expecting one of the following|Expected text or number|Invalid schema, expected a one-column table")

def load(p):
    with open(p, encoding='utf-8') as fh:
        return json.load(fh)

def parse(inp, out):
    f = {i['id']: i['f'] for i in load(inp)}
    res = load(out)
    for r in res:
        e = r['errors'][0]; t = f.get(r['id'], '')
        ctx = t[max(0, e['s'] - 70):e['e2'] + 40].replace('\n', '\\n')
        print(f"  SYNTAX {r['id']} :: {e['msg'][:90]} :: …{ctx}…")
    print(f'stage2 compiler: {len(f)} formulas, {len(res)} fail to parse')
    return len(res)

def cats(p):
    out = collections.defaultdict(collections.Counter)
    for r in load(p):
        for e in r['errors']:
            m = re.sub(r"(?<![\w])'[^']*'", "'X'", e['msg']); m = re.sub(r'\d+', 'N', m)[:100]
            out[r['id']][m] += 1
    return out

def diff(in_a, chk_a, in_b, chk_b):
    a, b = cats(chk_a), cats(chk_b)
    ids_b = {i['id'] for i in load(in_b)}
    real, noise = [], collections.Counter()
    for i in ids_b:
        for m, n in b.get(i, {}).items():
            extra = n - a.get(i, {}).get(m, 0)
            if extra > 0:
                (noise.__setitem__(m, noise[m] + extra) if NOISE.search(m) else real.append((i, m, extra)))
    for i, m, n in sorted(real):
        print(f'  WORSE {i} :: +{n} {m}')
    for m, n in noise.most_common(8):
        print(f'  (noise +{n}) {m}')
    print(f'stage2 diff: {len(real)} non-noise diagnostics added')
    return len(real)

if __name__ == '__main__':
    mode = sys.argv[1]
    n = parse(*sys.argv[2:4]) if mode == 'parse' else diff(*sys.argv[2:6])
    sys.exit(1 if n else 0)
