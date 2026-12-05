#!/usr/bin/env python3
"""Diagnose WHY relation F1 is low: wrong-predicate vs missed vs spurious.

Aligns predicted relations to reference relations by ENDPOINTS (subject~ & object~,
soft string match). For each aligned pair:
  - predicate equal  -> CORRECT
  - predicate differs -> WRONG_PREDICATE  (endpoints right, label wrong = fixable)
Unaligned ref relation     -> MISSED     (recall failure / under-extraction)
Unaligned pred relation    -> SPURIOUS   (precision failure / hallucination)

Outputs: the split, top ref_predicate->pred_predicate confusions, most-missed
predicates, most-spurious predicates, and a few concrete examples to eyeball.
"""
import argparse, json, unicodedata, re
from collections import Counter
from difflib import SequenceMatcher

_punct = re.compile(r"[^\w\s]")
def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return " ".join(_punct.sub(" ", s.lower()).split())

def sim(a, b):
    a, b = norm(a), norm(b)
    if not a and not b: return 1.0
    if not a or not b:  return 0.0
    if a == b:          return 1.0
    if a in b or b in a: return 0.92
    return SequenceMatcher(None, a, b).ratio()

def endpoints_match(p, r, T):
    return sim(p.get("subject"), r.get("subject")) >= T and sim(p.get("object"), r.get("object")) >= T


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--threshold", type=float, default=0.85)
    ap.add_argument("--examples", type=int, default=6, help="concrete samples to print per bucket")
    args = ap.parse_args()
    T = args.threshold

    correct = wrong_pred = missed = spurious = 0
    confusion = Counter()      # (ref_pred, pred_pred)
    missed_by = Counter()      # ref_pred
    spurious_by = Counter()    # pred_pred
    samp_wrong, samp_missed = [], []

    for line in open(args.inp):
        line = line.strip()
        if not line: continue
        rec = json.loads(line)
        try:
            obj = json.loads(rec["output"]); ro = json.loads(rec["ref"])
        except Exception:
            continue
        pred = list(obj.get("relations", []) or [])
        ref = list(ro.get("relations", []) or [])
        used = [False] * len(pred)

        for r in ref:
            best_j, best_s = -1, 0.0
            for j, p in enumerate(pred):
                if used[j]: continue
                if endpoints_match(p, r, T):
                    s = sim(p.get("subject"), r.get("subject")) + sim(p.get("object"), r.get("object"))
                    if s > best_s: best_s, best_j = s, j
            if best_j >= 0:
                used[best_j] = True
                p = pred[best_j]
                if p.get("predicate") == r.get("predicate"):
                    correct += 1
                else:
                    wrong_pred += 1
                    confusion[(r.get("predicate"), p.get("predicate"))] += 1
                    if len(samp_wrong) < args.examples:
                        samp_wrong.append((r.get("subject"), r.get("predicate"),
                                           p.get("predicate"), r.get("object")))
            else:
                missed += 1
                missed_by[r.get("predicate")] += 1
                if len(samp_missed) < args.examples:
                    samp_missed.append((r.get("subject"), r.get("predicate"), r.get("object")))
        for j, p in enumerate(pred):
            if not used[j]:
                spurious += 1
                spurious_by[p.get("predicate")] += 1

    total_ref = correct + wrong_pred + missed
    total_pred = correct + wrong_pred + spurious
    print(f"reference relations: {total_ref}    predicted relations: {total_pred}\n")
    print("OF REFERENCE RELATIONS (recall view):")
    print(f"  CORRECT (endpoints+predicate):   {correct:5d}  ({correct/max(total_ref,1):.1%})")
    print(f"  WRONG_PREDICATE (endpoints ok):  {wrong_pred:5d}  ({wrong_pred/max(total_ref,1):.1%})  <- fixable")
    print(f"  MISSED (no endpoint match):      {missed:5d}  ({missed/max(total_ref,1):.1%})  <- recall gap")
    print(f"\nOF PREDICTED RELATIONS (precision view):")
    print(f"  SPURIOUS (no ref endpoints):     {spurious:5d}  ({spurious/max(total_pred,1):.1%})  <- hallucination")
    endpoints_found = correct + wrong_pred
    print(f"\nENDPOINT RECALL (found the connection, any label): {endpoints_found}/{total_ref} = {endpoints_found/max(total_ref,1):.1%}")
    print(f"PREDICATE ACCURACY | endpoints correct:           {correct}/{max(endpoints_found,1)} = {correct/max(endpoints_found,1):.1%}")

    print("\nTOP ref_predicate -> pred_predicate CONFUSIONS:")
    for (rp, pp), c in confusion.most_common(12):
        print(f"  {str(rp):16s} -> {str(pp):16s}  x{c}")
    print("\nMOST-MISSED reference predicates:")
    for p, c in missed_by.most_common(12):
        print(f"  {str(p):16s} x{c}")
    print("\nMOST-SPURIOUS predicted predicates:")
    for p, c in spurious_by.most_common(12):
        print(f"  {str(p):16s} x{c}")

    print("\nSAMPLE WRONG-PREDICATE (subj | REF_pred vs PRED_pred | obj):")
    for s, rp, pp, o in samp_wrong:
        print(f"  {s!r:30s} {rp} vs {pp}  -> {o!r}")
    print("\nSAMPLE MISSED (subj | pred | obj):")
    for s, p, o in samp_missed:
        print(f"  {s!r:30s} {p} -> {o!r}")


if __name__ == "__main__":
    main()
