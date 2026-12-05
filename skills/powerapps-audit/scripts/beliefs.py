"""Claims ledger: posterior confidence for every rule the skill acts on (see references/bayes.md).

usage:
  beliefs.py show [--scope S] [--grep WORDS] [--below P]   table of claims, lowest confidence first
  beliefs.py add CLAIM_ID TYPE "note" [--against] [--date YYYY-MM-DD] [--same-fact "words from an older note"]
  beliefs.py new CLAIM_ID --scope S "statement" [--use "how to apply"]
  beliefs.py render                                         rewrite references/powerfx-facts.md from the ledger
  beliefs.py check                                          validate the ledger (types, ids, fields)
"""
import os, sys, math, datetime, argparse, re
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "references")
LEDGER = os.path.join(REF, "beliefs.yaml")
FACTS = os.path.join(REF, "powerfx-facts.md")

LR = {"studio_observed": 10, "studio_indirect": 2, "ms_docs": 8, "export_observed": 6, "fix_worked": 6,
      "owner_rule": 10, "tool_test": 10, "reasoning": 2, "third_party_ai": 1.5}
COMPILER_STRONG = {"syntax", "compiler", "tooling"}           # compiler_test is decisive only for these scopes
SCOPES = {"syntax", "compiler", "studio", "sharepoint", "export", "tooling"}
BANDS = [(0.95, "established"), (0.80, "likely"), (0.50, "plausible"), (0.20, "doubtful"), (0.0, "refuted")]
SOFT = {"reasoning", "third_party_ai"}                        # unobserved: each counts once per side

def ratio(ev, scope):
    t = ev["type"]
    if t == "compiler_test":
        r = 20.0 if scope in COMPILER_STRONG else 1.5
    else:
        r = float(LR[t])
    return 1.0 / r if ev.get("against") else r

def counted(claim):
    """[(entry, ln LR)] that count. One fact counts once, at its strongest entry: entries sharing a `fact:` key are
    one observation, and each unobserved type (reasoning, third_party_ai) counts once per side, because restated
    arguments and AI analyses echo each other instead of adding independent evidence (references/bayes.md)."""
    best = {}
    for i, e in enumerate(claim.get("evidence") or []):
        lr = math.log(ratio(e, claim["scope"]))
        key = ("fact", e["fact"]) if e.get("fact") else ("type", e["type"]) if e["type"] in SOFT else ("entry", i)
        key += (bool(e.get("against")),)
        if key not in best or abs(lr) > abs(best[key][1]):
            best[key] = (e, lr)
    return list(best.values())

def posterior(claim):
    p0 = float(claim.get("prior", 0.5))
    lo = math.log(p0 / (1 - p0)) + sum(lr for _, lr in counted(claim))
    return 1 / (1 + math.exp(-lo))

def band(p):
    return next(name for cut, name in BANDS if p >= cut)

def load():
    with open(LEDGER, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    for c in doc.get("claims") or []:
        for e in c.get("evidence") or []:
            if isinstance(e.get("date"), datetime.date):   # one date style, so saves never restyle the file
                e["date"] = e["date"].isoformat()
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

def check(doc):
    problems, seen = [], set()
    for c in doc.get("claims") or []:
        for k in ("id", "scope", "statement", "use"):
            if not c.get(k):
                problems.append(f"{c.get('id', '?')}: missing {k}")
        if c.get("id") in seen:
            problems.append(f"{c['id']}: duplicate id")
        seen.add(c.get("id"))
        if c.get("scope") not in SCOPES:
            problems.append(f"{c.get('id')}: unknown scope {c.get('scope')}")
        for e in c.get("evidence") or []:
            if e.get("type") not in LR and e.get("type") != "compiler_test":
                problems.append(f"{c.get('id')}: unknown evidence type {e.get('type')}")
            if not e.get("note") or not e.get("date"):
                problems.append(f"{c.get('id')}: evidence needs a date and a note")
            if "fact" in e and not (isinstance(e["fact"], str) and e["fact"].strip()):
                problems.append(f"{c.get('id')}: fact must be a short key shared by entries about the same observation")
        sides = {}
        for e in c.get("evidence") or []:
            if e.get("fact"):
                sides.setdefault(e["fact"], set()).add(bool(e.get("against")))
        problems += [f"{c.get('id')}: fact {k} has entries on both sides" for k, v in sides.items() if len(v) > 1]
    return problems

def cmd_show(a):
    doc = load(); rows = []
    for c in doc["claims"]:
        p = posterior(c)
        if a.scope and c["scope"] != a.scope:
            continue
        if a.grep and not all(w.lower() in (c["id"] + " " + c["statement"]).lower() for w in a.grep.split()):
            continue
        if a.below is not None and p >= a.below:
            continue
        rows.append((p, c))
    for p, c in sorted(rows, key=lambda x: x[0]):
        n, k = len(c.get("evidence") or []), len(counted(c))
        print(f"{p:5.2f} {band(p):11s} {c['scope']:10s} {c['id']:38s} n={n}{f' ({k} count)' if k < n else ''}  {c['statement'][:110]}")
    print(f"{len(rows)} claims")

def today():
    return datetime.date.today().isoformat()

def cmd_add(a):
    doc = load(); c = next((x for x in doc["claims"] if x["id"] == a.claim), None)
    if c is None:
        sys.exit(f"no claim {a.claim}; create it with: beliefs.py new {a.claim} --scope ... \"statement\"")
    if a.type not in LR and a.type != "compiler_test":
        sys.exit(f"unknown evidence type {a.type}; known: {', '.join(sorted(list(LR) + ['compiler_test']))}")
    before = posterior(c)
    ev = {"type": a.type, "date": a.date or today(), "note": a.note}
    if a.against:
        ev = {"type": a.type, "against": True, "date": a.date or today(), "note": a.note}
    if a.same_fact:   # a second look at an observation already in the ledger: both stay, the stronger one counts
        hits = [e for e in c.get("evidence") or [] if a.same_fact.lower() in e["note"].lower()]
        if len(hits) != 1:
            sys.exit(f"--same-fact matched {len(hits)} entries of {c['id']}; it must match exactly one")
        old = hits[0]
        if bool(old.get("against")) != bool(a.against):
            sys.exit("--same-fact: the older entry is on the other side; record a contradiction as its own entry")
        if not old.get("fact"):
            used = {e.get("fact") for e in c.get("evidence") or []}
            old["fact"] = next(f"f{k}" for k in range(1, 1000) if f"f{k}" not in used)
        ev["fact"] = old["fact"]
        print(f"same fact as: {old['type']} ({old['date']}): {old['note'][:90]}")
    c.setdefault("evidence", []).append(ev)
    save(doc)
    after = posterior(c)
    print(f"{c['id']}: {before:.2f} {band(before)} -> {after:.2f} {band(after)}")
    if band(before) != band(after):
        print("band changed: run `beliefs.py render`, and revisit any recipe, finding or report text that leans on this claim")

def cmd_new(a):
    doc = load()
    if any(x["id"] == a.claim for x in doc["claims"]):
        sys.exit(f"{a.claim} exists; add evidence with beliefs.py add")
    if a.scope not in SCOPES:
        sys.exit(f"scope must be one of {sorted(SCOPES)}")
    doc["claims"].append({"id": a.claim, "scope": a.scope, "statement": a.statement,
                          "use": a.use or "Treat as a hypothesis until evidence arrives.", "evidence": []})
    save(doc)
    print(f"{a.claim}: 0.50 plausible (no evidence yet)")

def cmd_render(a):
    doc = load()
    groups = {name: [] for _, name in BANDS}
    for c in doc["claims"]:
        p = posterior(c)
        groups[band(p)].append((p, c))
    out = ["# Power Fx, Studio and SharePoint facts, weighted by evidence", "",
           "Generated by `scripts/beliefs.py render` from `beliefs.yaml`. Edit the YAML, not this file.",
           "Each line shows the posterior probability and the evidence behind it; `references/bayes.md` explains the weights",
           "and what each band allows.", ""]
    titles = {"established": "Established: act on these", "likely": "Likely: act when the change is harmless or reversible",
              "plausible": "Plausible: hypotheses; apply only harmless changes and say they are unconfirmed",
              "doubtful": "Doubtful: do not act on these", "refuted": "Refuted: kept as warnings"}
    for _, name in BANDS:
        rows = sorted(groups[name], key=lambda x: -x[0])
        if not rows:
            continue
        out += [f"## {titles[name]}", ""]
        for p, c in rows:
            live = {id(e) for e, _ in counted(c)}
            ev = "; ".join(f"{'' if id(e) in live else 'not counted, same fact as a stronger entry: '}"
                           f"{'against: ' if e.get('against') else ''}{e['type']} ({e['date']}): {e['note']}" for e in c.get("evidence") or [])
            out.append(f"- **{c['id']}** ({p:.2f}, {c['scope']}): {c['statement']}")
            out.append(f"  - Use: {c['use']}")
            out.append(f"  - Evidence: {ev or 'none yet'}")
        out.append("")
    with open(FACTS, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    counts = ", ".join(f"{name} {len(groups[name])}" for _, name in BANDS)
    print(f"rendered {FACTS}: {counts}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show"); s.add_argument("--scope"); s.add_argument("--grep"); s.add_argument("--below", type=float)
    s = sub.add_parser("add"); s.add_argument("claim"); s.add_argument("type"); s.add_argument("note")
    s.add_argument("--against", action="store_true"); s.add_argument("--date")
    s.add_argument("--same-fact", help="words from the note of an older entry that saw the same observation")
    s = sub.add_parser("new"); s.add_argument("claim"); s.add_argument("statement"); s.add_argument("--scope", required=True)
    s.add_argument("--use")
    sub.add_parser("render"); sub.add_parser("check")
    a = ap.parse_args()
    if a.cmd == "check":
        probs = check(load())
        print("\n".join(probs) if probs else "ledger ok")
        sys.exit(1 if probs else 0)
    {"show": cmd_show, "add": cmd_add, "new": cmd_new, "render": cmd_render}[a.cmd](a)

if __name__ == "__main__":
    main()
