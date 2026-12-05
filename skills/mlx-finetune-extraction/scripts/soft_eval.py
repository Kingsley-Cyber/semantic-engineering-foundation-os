#!/usr/bin/env python3
"""Soft-match scorer — reveals *useful* extraction quality vs the brutal exact-match F1.

Reports exact and soft F1 side by side for entities/relations/facts, plus a
pipeline-faithful entity score (type-agnostic + NFKD/punct normalization, matching
neo4j_writer.entity_id_from_name which ignores entity_type).

Soft matching:
  - strings normalized (lower, NFKD, strip punctuation, collapse ws) then compared
    with difflib ratio >= --threshold (default 0.85); substring containment also counts.
  - entity: name match (+ type match for the type-aware column).
  - relation: subject~ AND predicate== AND object~.
  - fact:     subject~ AND fact_type== AND property_name~ AND value~.
Greedy best-match assignment between pred and ref sets for TP counting.

Input: outputs.jsonl with {"output": <json str>, "ref": <json str>, ...} (from generate_outputs.py).
"""
import argparse, json, unicodedata, re
from difflib import SequenceMatcher

_punct = re.compile(r"[^\w\s]")
def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    s = _punct.sub(" ", s.lower())
    return " ".join(s.split())

def sim(a, b):
    a, b = norm(a), norm(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:        # substring containment ("runtime" ⊂ "tflite runtime")
        return 0.92
    return SequenceMatcher(None, a, b).ratio()

def greedy_tp(pred, ref, match_fn):
    """Count true positives via greedy best-match (each ref consumed once)."""
    used = [False] * len(pred)
    tp = 0
    for r in ref:
        best_j, best_s = -1, 0.0
        for j, p in enumerate(pred):
            if used[j]:
                continue
            s = match_fn(p, r)
            if s > best_s:
                best_s, best_j = s, j
        if best_j >= 0 and best_s >= 1.0 - 1e-9:  # match_fn returns 1.0 on accept, 0.0 else
            used[best_j] = True
            tp += 1
    return tp

def prf(tp, npred, nref):
    p = tp / npred if npred else (1.0 if nref == 0 else 0.0)
    r = tp / nref if nref else (1.0 if npred == 0 else 0.0)
    f = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--threshold", type=float, default=0.85)
    args = ap.parse_args()
    T = args.threshold

    # match_fns return 1.0 if accepted else 0.0 (so greedy_tp threshold logic works)
    def ent_exact(p, r):
        return 1.0 if (norm(p.get("canonical_name")) == norm(r.get("canonical_name"))
                       and p.get("entity_type") == r.get("entity_type")) else 0.0
    def ent_soft_typed(p, r):
        return 1.0 if (sim(p.get("canonical_name"), r.get("canonical_name")) >= T
                       and p.get("entity_type") == r.get("entity_type")) else 0.0
    def ent_soft_pipeline(p, r):  # type-agnostic — mirrors entity_id_from_name()
        return 1.0 if sim(p.get("canonical_name"), r.get("canonical_name")) >= T else 0.0

    def rel_exact(p, r):
        return 1.0 if (norm(p.get("subject")) == norm(r.get("subject"))
                       and p.get("predicate") == r.get("predicate")
                       and norm(p.get("object")) == norm(r.get("object"))) else 0.0
    def rel_soft(p, r):
        return 1.0 if (sim(p.get("subject"), r.get("subject")) >= T
                       and p.get("predicate") == r.get("predicate")
                       and sim(p.get("object"), r.get("object")) >= T) else 0.0

    def fact_exact(p, r):
        return 1.0 if (norm(p.get("subject")) == norm(r.get("subject"))
                       and p.get("fact_type") == r.get("fact_type")
                       and norm(p.get("property_name")) == norm(r.get("property_name"))
                       and norm(p.get("value")) == norm(r.get("value"))) else 0.0
    def fact_soft(p, r):
        return 1.0 if (sim(p.get("subject"), r.get("subject")) >= T
                       and p.get("fact_type") == r.get("fact_type")
                       and sim(p.get("property_name"), r.get("property_name")) >= T
                       and sim(p.get("value"), r.get("value")) >= T) else 0.0

    cats = {
        "entity (exact, type-aware)":    ("entities", ent_exact),
        "entity (SOFT, type-aware)":     ("entities", ent_soft_typed),
        "entity (SOFT, pipeline/no-type)": ("entities", ent_soft_pipeline),
        "relation (exact)":              ("relations", rel_exact),
        "relation (SOFT)":               ("relations", rel_soft),
        "fact (exact)":                  ("facts", fact_exact),
        "fact (SOFT)":                   ("facts", fact_soft),
    }
    agg = {k: [0, 0, 0] for k in cats}  # tp, npred, nref

    n = 0
    for line in open(args.inp):
        line = line.strip()
        if not line:
            continue
        rec = json.loads(line)
        try:
            obj = json.loads(rec["output"])
            ro = json.loads(rec["ref"])
        except Exception:
            continue
        n += 1
        for label, (field, fn) in cats.items():
            pred = obj.get(field, []) or []
            ref = ro.get(field, []) or []
            tp = greedy_tp(pred, ref, fn)
            agg[label][0] += tp
            agg[label][1] += len(pred)
            agg[label][2] += len(ref)

    print(f"examples scored: {n}   (soft threshold = {T})\n")
    print(f"{'category':34s} {'P':>6s} {'R':>6s} {'F1':>6s}   (tp/pred/ref)")
    print("-" * 72)
    for label in cats:
        tp, npred, nref = agg[label]
        p, r, f = prf(tp, npred, nref)
        print(f"{label:34s} {p:6.3f} {r:6.3f} {f:6.3f}   ({tp}/{npred}/{nref})")


if __name__ == "__main__":
    main()
