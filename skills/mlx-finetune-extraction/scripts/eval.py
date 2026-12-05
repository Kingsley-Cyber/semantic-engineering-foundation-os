#!/usr/bin/env python3
"""Score extraction outputs against Polymath's production strict-Pydantic gate.

Input: outputs.jsonl with {"output": <model JSON string>, "ref": <reference JSON
string>, "doc_id": ...} (produced by generate_outputs.py).

Headline metric: validation_drop_rate (lower = better) — fraction of emitted items
that Polymath's LLMEntity/LLMRelation/LLMFact validation would DROP at ingestion.
Anything passing ExtractionResponse.model_validate survives ingestion unchanged, so
this is a faithful, zero-cost "does it adhere" measure. Also: json-parse rate,
envelope-valid rate, off-vocab/sentinel share, and content F1 (entities/relations/
facts), plus per-entity-type and per-predicate F1 to find weak classes.

Loads ghost_b_schemas.py directly (it imports only pydantic + typing), so it runs in
the MLX venv without the full Polymath dependency set.
"""
import argparse, json, importlib.util
from collections import Counter


def load_schemas(repo_backend):
    import sys
    if repo_backend not in sys.path:
        sys.path.insert(0, repo_backend)
    # Proper package import (not importlib-from-file): under `from __future__ import
    # annotations` pydantic needs the module's namespace to finalize the Literal-typed
    # models, or model_validate raises "LLMEntity is not fully defined".
    from services import ghost_b_schemas as mod
    return mod


def ne(e):  # normalized entity key
    return (str(e.get("canonical_name", "")).lower(), e.get("entity_type"))
def nr(r):
    return (str(r.get("subject", "")).lower(), r.get("predicate"), str(r.get("object", "")).lower())
def nf(f):
    return (str(f.get("subject", "")).lower(), f.get("fact_type"),
            str(f.get("property_name", "")).lower(), str(f.get("value", "")).lower())


def f1(pred, ref):
    p, r = set(pred), set(ref)
    if not p and not r:
        return 1.0
    tp = len(p & r)
    prec = tp / len(p) if p else 0.0
    rec = tp / len(r) if r else 0.0
    return 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--repo-backend", default="/Users/king/polymath_v3.3/backend")
    args = ap.parse_args()
    S = load_schemas(args.repo_backend)
    ENT = set(getattr(S.EntityType, "__args__", ()))
    PRED = set(getattr(S.Predicate, "__args__", ()))
    FACT = set(getattr(S.FactType, "__args__", ()))
    MODELS = {"entities": S.LLMEntity, "relations": S.LLMRelation, "facts": S.LLMFact}

    n = parse_ok = env_ok = 0
    items_total = items_dropped = off_vocab = sentinel = 0
    ent_f1s, rel_f1s, fact_f1s = [], [], []
    t_pred, t_ref, t_tp = Counter(), Counter(), Counter()      # per entity_type
    p_pred, p_ref, p_tp = Counter(), Counter(), Counter()      # per predicate

    for line in open(args.inp):
        line = line.strip()
        if not line:
            continue
        n += 1
        rec = json.loads(line)
        try:
            obj = json.loads(rec.get("output", ""))
            parse_ok += 1
        except Exception:
            continue
        try:
            S.ExtractionResponse.model_validate(obj)
            env_ok += 1
        except Exception:
            pass
        for field, Model in MODELS.items():
            for it in obj.get(field, []) or []:
                items_total += 1
                try:
                    Model.model_validate(it)
                except Exception:
                    items_dropped += 1
        for e in obj.get("entities", []) or []:
            t = e.get("entity_type")
            off_vocab += t not in ENT
            sentinel += t == "other"
        for r in obj.get("relations", []) or []:
            p = r.get("predicate")
            off_vocab += p not in PRED
            sentinel += p == "related_to"

        ref = rec.get("ref")
        if not ref:
            continue
        try:
            ro = json.loads(ref)
        except Exception:
            continue
        ent_f1s.append(f1([ne(x) for x in obj.get("entities", [])], [ne(x) for x in ro.get("entities", [])]))
        rel_f1s.append(f1([nr(x) for x in obj.get("relations", [])], [nr(x) for x in ro.get("relations", [])]))
        fact_f1s.append(f1([nf(x) for x in obj.get("facts", [])], [nf(x) for x in ro.get("facts", [])]))
        rset = {ne(x) for x in ro.get("entities", [])}
        for e in obj.get("entities", []):
            t_pred[e.get("entity_type")] += 1
            if ne(e) in rset:
                t_tp[e.get("entity_type")] += 1
        for e in ro.get("entities", []):
            t_ref[e.get("entity_type")] += 1
        pset = {nr(x) for x in ro.get("relations", [])}
        for r in obj.get("relations", []):
            p_pred[r.get("predicate")] += 1
            if nr(r) in pset:
                p_tp[r.get("predicate")] += 1
        for r in ro.get("relations", []):
            p_ref[r.get("predicate")] += 1

    avg = lambda xs: sum(xs) / len(xs) if xs else 0.0
    print(f"examples:             {n}")
    print(f"json_parse_rate:      {parse_ok / max(n,1):.3f}")
    print(f"envelope_valid_rate:  {env_ok / max(n,1):.3f}")
    print(f"VALIDATION_DROP_RATE: {items_dropped / max(items_total,1):.4f}  "
          f"({items_dropped}/{items_total} items)   << headline, lower=better")
    print(f"off_vocab items:      {off_vocab}    sentinel items: {sentinel}")
    print(f"entity F1:  {avg(ent_f1s):.3f}    relation F1: {avg(rel_f1s):.3f}    fact F1: {avg(fact_f1s):.3f}")

    def per_class(pred, ref, tp, label):
        print(f"\nper-{label} F1 (weakest first):")
        rows = []
        for k in ref:
            prec = tp[k] / pred[k] if pred[k] else 0.0
            rec = tp[k] / ref[k] if ref[k] else 0.0
            rows.append((2 * prec * rec / (prec + rec) if prec + rec else 0.0, k, ref[k]))
        for f, k, r in sorted(rows):
            print(f"  {str(k):16s} F1={f:.3f}  (ref={r})")
    per_class(t_pred, t_ref, t_tp, "entity_type")
    per_class(p_pred, p_ref, p_tp, "predicate")


if __name__ == "__main__":
    main()
