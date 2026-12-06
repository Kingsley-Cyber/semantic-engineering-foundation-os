#!/usr/bin/env python3
"""Test 1 — Oracle-pair predicate accuracy.

Give the model GOLD endpoints + the evidence window from the source text, and ask
ONLY for the predicate (closed vocab + 'none'). Measures pure predicate-classification
ability with zero endpoint noise. This is the gate: if accuracy is high with oracle
pairs, the 1.2B is a viable predicate classifier and the blocker is pair-filtering,
not the model.
"""
import argparse, json, sys, random
from collections import Counter
from mlx_lm import load
from mlx_lm.generate import generate
from mlx_lm.sample_utils import make_sampler

sys.path.insert(0, "/Users/king/polymath_v3.3/backend")
from services import ghost_b_schemas as S
PREDS = list(getattr(S.Predicate, "__args__", ()))
LABELS = PREDS + ["none"]


def window(text, phrase, pad=180):
    if not phrase:
        return ""
    i = text.lower().find(phrase.lower())
    if i < 0:
        return phrase
    return text[max(0, i - pad): i + len(phrase) + pad].strip()


def build_items(data_path, limit, seed):
    items = []
    for line in open(data_path):
        line = line.strip()
        if not line:
            continue
        msgs = json.loads(line)["messages"]
        text = next((m["content"] for m in msgs if m["role"] == "user"), "").replace("TEXT:\n", "")
        gold = json.loads(msgs[-1]["content"])
        for r in gold.get("relations", []) or []:
            if r.get("predicate") not in PREDS:
                continue
            ctx = window(text, r.get("evidence_phrase") or r.get("relation_cue") or "")
            if not ctx:
                continue
            items.append({"ctx": ctx, "subj": r.get("subject"), "obj": r.get("object"),
                          "gold": r.get("predicate")})
    random.Random(seed).shuffle(items)
    return items[:limit] if limit else items


def classify(model, tok, sampler, it):
    sys_msg = ("You classify the relationship between two entities using only the given context. "
               "Reply with EXACTLY ONE label from the list, or 'none' if the context does not support a relationship.")
    user = (f'Context: "{it["ctx"]}"\n\n'
            f'Entity 1 (subject): {it["subj"]}\n'
            f'Entity 2 (object): {it["obj"]}\n\n'
            f'Labels: {", ".join(LABELS)}\n\n'
            f'Which single label best describes: Entity 1 -> Entity 2 ?')
    prompt = tok.apply_chat_template(
        [{"role": "system", "content": sys_msg}, {"role": "user", "content": user}],
        add_generation_prompt=True, tokenize=False)
    out = generate(model, tok, prompt, max_tokens=12, sampler=sampler, verbose=False).strip().lower()
    # parse: first label that appears (prefer longest match to avoid 'uses' in 'causes' etc.)
    found = None
    for lab in sorted(LABELS, key=len, reverse=True):
        if lab in out:
            found = lab
            break
    return found or "none", out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter-path", default=None)
    ap.add_argument("--data", required=True)
    ap.add_argument("--limit", type=int, default=300)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    model, tok = load(args.model, adapter_path=args.adapter_path)
    sampler = make_sampler(temp=0.0)
    items = build_items(args.data, args.limit, args.seed)

    correct = 0
    none_count = 0
    by_gold = Counter(); tp_gold = Counter()
    confusion = Counter()
    for k, it in enumerate(items):
        pred, raw = classify(model, tok, sampler, it)
        by_gold[it["gold"]] += 1
        if pred == it["gold"]:
            correct += 1; tp_gold[it["gold"]] += 1
        else:
            confusion[(it["gold"], pred)] += 1
            if pred == "none":
                none_count += 1
        if (k + 1) % 50 == 0:
            print(f"  {k+1}/{len(items)}  running acc={correct/(k+1):.3f}", flush=True)

    n = len(items)
    tag = "FINE-TUNED" if args.adapter_path else "BASE"
    print(f"\n===== ORACLE PREDICATE ACCURACY [{tag}] =====")
    print(f"items: {n}   ACCURACY: {correct/max(n,1):.3f}  ({correct}/{n})")
    print(f"answered 'none' on a true pair: {none_count} ({none_count/max(n,1):.1%})  <- under-commit / none-miscalibration")
    print("\nweakest gold predicates (acc, n):")
    rows = [(tp_gold[g]/by_gold[g], g, by_gold[g]) for g in by_gold]
    for acc, g, c in sorted(rows)[:12]:
        print(f"  {g:16s} acc={acc:.2f}  (n={c})")
    print("\ntop confusions (gold -> pred  xN):")
    for (g, p), c in confusion.most_common(12):
        print(f"  {g:16s} -> {p:16s} x{c}")


if __name__ == "__main__":
    main()
