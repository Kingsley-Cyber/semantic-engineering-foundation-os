"""Finding-code track record and Bayesian triage (see references/bayes.md).

usage:
  calibrate.py show                                   every code: P(real), P(fix | real), priority, evidence count
  calibrate.py record CODE [--fixed N] [--kept N] [--wrong N] --note "..." [--project P] [--date D]
  calibrate.py triage AUDIT_OUTPUT.txt                rank the codes an audit run reported, most worth reading first
"""
import os, sys, re, argparse, datetime, collections
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
LEDGER = os.path.join(HERE, "..", "references", "calibration.yaml")

def load():
    with open(LEDGER, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    for c in doc["codes"].values():
        for o in (c.get("outcomes") or []) if isinstance(c, dict) else []:
            if isinstance(o.get("date"), datetime.date):   # one date style, so saves never restyle the file
                o["date"] = o["date"].isoformat()
    return doc

def save(doc):
    head = []
    with open(LEDGER, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                head.append(line)
            else:
                break
    body = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=200, default_flow_style=None)
    with open(LEDGER, "w", encoding="utf-8") as fh:
        fh.write("".join(head) + body)

def stats(doc, code):
    c = doc["codes"].get(code) or {"kind": "INFO"}
    k = doc["kinds"][c.get("kind", "INFO")]
    fixed = sum(o.get("fixed", 0) for o in c.get("outcomes") or [])
    kept = sum(o.get("kept", 0) for o in c.get("outcomes") or [])
    wrong = sum(o.get("wrong", 0) for o in c.get("outcomes") or [])
    n = fixed + kept + wrong
    p_real = (k["a"] + fixed + kept) / (k["a"] + k["b"] + n)
    p_fix = (1 + fixed) / (2 + fixed + kept)
    return {"kind": c.get("kind", "INFO"), "n": n, "fixed": fixed, "kept": kept, "wrong": wrong,
            "p_real": p_real, "p_fix": p_fix, "priority": p_real * p_fix * k["weight"], "thin": n < 5}

def advice(s, rule_band=None):
    if rule_band in ("doubtful", "refuted"):   # the band decides what to do (bayes.md), whatever the track record says
        return f"its rule is {rule_band}: not a bug on current evidence; act only where Studio shows the problem"
    if s["p_real"] >= 0.8 and s["p_fix"] >= 0.5:
        text = "usually real and worth fixing"
    elif s["p_real"] >= 0.8:
        text = "usually real, often left as is: decide case by case"
    elif s["p_real"] >= 0.5:
        text = "read the formula first; real about " + f"{s['p_real']:.0%}" + " of the time"
    else:
        text = "often a false alarm: confirm before acting"
    return text + ("; rule unconfirmed: harmless fixes only" if rule_band == "plausible" else "")

def cmd_show(a):
    doc = load()
    rows = sorted(((stats(doc, c), c) for c in doc["codes"]), key=lambda x: -x[0]["priority"])
    print(f"{'code':24s} {'kind':6s} {'n':>4s} {'P(real)':>8s} {'P(fix|real)':>12s} {'priority':>9s}")
    for s, c in rows:
        print(f"{c:24s} {s['kind']:6s} {s['n']:4d} {s['p_real']:8.2f} {s['p_fix']:12.2f} {s['priority']:9.2f}{'  thin' if s['thin'] else ''}")

def cmd_record(a):
    doc = load()
    if a.code not in doc["codes"]:
        sys.exit(f"unknown code {a.code}; known: {', '.join(doc['codes'])}")
    if not (a.fixed or a.kept or a.wrong):
        sys.exit("record at least one of --fixed, --kept, --wrong")
    c = doc["codes"][a.code]
    if not isinstance(c, dict):
        c = doc["codes"][a.code] = {"kind": "INFO"}
    before = stats(doc, a.code)
    o = {"project": a.project or "unnamed", "date": a.date or datetime.date.today().isoformat()}
    for k in ("fixed", "kept", "wrong"):
        if getattr(a, k):
            o[k] = getattr(a, k)
    o["note"] = a.note
    c.setdefault("outcomes", []).append(o)
    save(doc)
    after = stats(doc, a.code)
    print(f"{a.code}: P(real) {before['p_real']:.2f} -> {after['p_real']:.2f}, P(fix|real) {before['p_fix']:.2f} -> {after['p_fix']:.2f}")

STAGE_1_3 = {"YAML-ERROR", "DUPLICATE-KEY", "SCHEMA", "SYNTAX", "MISSING-CONTROL", "CROSS-SCREEN-CALL", "READ-NEVER-SET", "NEVER-FILLED"}

def rule_bands():
    """claim id -> (posterior, band), from beliefs.yaml"""
    sys.path.insert(0, HERE)
    import beliefs
    doc = beliefs.load()
    return {c["id"]: (beliefs.posterior(c), beliefs.band(beliefs.posterior(c))) for c in doc["claims"]}

PATTERNS = [
    (re.compile(r"^\s+(YAML-ERROR|DUPLICATE-KEY|SCHEMA|SYNTAX|MISSING-CONTROL|CROSS-SCREEN-CALL|READ-NEVER-SET|NEVER-FILLED|NAVIGATE-UNKNOWN)\b"), None),
    (re.compile(r"^## (\S+) (?:BUG|PERF|STYLE|INFO) .*: (\d+)\s*$"), "count"),
    (re.compile(r"^\s+(IFERROR-TYPE|TYPE-CONFLICT|RESET-TARGET|SELECT-TARGET|SELECT-COUNT|DISPLAYMODE-BOOL|COLOR-TEXT|SELF-REFERENCE|CIRCULAR|DEAD-CONTROL)\b"), None),
    (re.compile(r"^\s+(REPEAT|DEAD-STORE)\b"), None),
    (re.compile(r"^\s+(TOLERANT-READ-REMOVED|NEW-FIELD)\b"), None),
    (re.compile(r"^\s+WORSE\b"), "BIND-DIFF"),
]

def cmd_triage(a):
    doc = load(); seen = collections.Counter()
    with open(a.audit_output, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith(("== triage", "Triage order")):
                break   # the runner's own triage table follows; reading it would count every code twice
            for rx, mode in PATTERNS:
                m = rx.match(line)
                if not m:
                    continue
                if mode == "count":
                    seen[m.group(1)] += int(m.group(2))
                elif mode:
                    seen[mode] += 1
                else:
                    seen[m.group(1)] += 1
                break
    if not seen:
        print("triage: no findings to rank"); return
    blocking = STAGE_1_3
    rows = sorted(((stats(doc, c), c, n) for c, n in seen.items()), key=lambda x: (x[1] not in blocking, -x[0]["priority"]))
    claims = rule_bands()
    print("Triage order (Bayesian: P(real) from this skill's past outcomes; see references/bayes.md)")
    print(f"  {'code':24s} {'leads':>5s} {'P(real)':>8s} {'P(fix|real)':>12s}  advice")
    for s, c, n in rows:
        rule = (doc["codes"].get(c) or {}).get("rule") if isinstance(doc["codes"].get(c), dict) else None
        rule_txt = f"; rule {rule}: {claims[rule][1]} {claims[rule][0]:.2f}" if rule in claims else ""
        lead = "blocks the paste: fix first" if c in blocking else advice(s, claims[rule][1] if rule in claims else None)
        print(f"  {c:24s} {n:5d} {s['p_real']:8.2f} {s['p_fix']:12.2f}  {lead}{rule_txt}{' (thin record)' if s['thin'] and c not in blocking else ''}")
    print("  After triage, record what each code's leads turned out to be: calibrate.py record CODE --fixed/--kept/--wrong N --note ...")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    s = sub.add_parser("record"); s.add_argument("code"); s.add_argument("--note", required=True)
    s.add_argument("--fixed", type=int, default=0); s.add_argument("--kept", type=int, default=0)
    s.add_argument("--wrong", type=int, default=0); s.add_argument("--project"); s.add_argument("--date")
    s = sub.add_parser("triage"); s.add_argument("audit_output")
    a = ap.parse_args()
    {"show": cmd_show, "record": cmd_record, "triage": cmd_triage}[a.cmd](a)

if __name__ == "__main__":
    main()
