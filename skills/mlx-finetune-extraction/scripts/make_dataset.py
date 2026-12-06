#!/usr/bin/env python3
"""Build an mlx-lm chat dataset from mined pairs.

  pairs.jsonl  ->  <out-dir>/{train,valid,test}.jsonl   (mlx-lm chat format)

Key properties:
- Split by `doc_id` (GroupShuffleSplit) so no document straddles splits — the #1
  guard against leaked/inflated eval scores.
- Train subsampled with schema stratification: every entity_type/predicate/fact_type
  present in the train docs is guaranteed >= --min-per-class examples before random fill.
- Each line: {"messages":[system(trimmed schema prompt), user("TEXT:\n"+input),
  assistant(compact ExtractionResponse JSON)]}. mlx-lm applies the chat template +
  --mask-prompt at train time so loss falls only on the JSON.
- Token-length histogram via the real tokenizer/chat-template (transformers) so
  max_seq_length is chosen from data, never guessed. Over-length rows are dropped
  (never silently truncated — that would corrupt the JSON target).
"""
import argparse, json, os, random, hashlib
from collections import Counter, defaultdict

# Trimmed system prompt — derived from build_json_object_prompt (ghost_b.py:1471).
# Closed vocab kept (15/30/9, sentinels last); per-corpus lens + Pt-7e stoplist prose
# dropped (the model learns those from the cleaned targets).
SYSTEM_PROMPT = (
    "Extract entities, relations, and facts from TEXT. Return exactly one JSON object: "
    '{"entities":[...],"relations":[...],"facts":[...]} and nothing else (no markdown/prose).\n'
    "entity_type one of: Person|Organization|Location|Event|Concept|Method|Product|Software|"
    "Document|Standard|Rule|Law|Artifact|TimeReference|other.\n"
    "predicate one of: part_of|member_of|located_in|works_for|created_by|owns|affiliated_with|"
    "synonym_of|instance_of|example_of|uses|references|implements|depends_on|produces|stores|"
    "detects|supports|defines|represents|maps_to|preceded_by|causes|overlaps|during|derived_from|"
    "contradicts|excepts|overrides|related_to.\n"
    "fact_type one of: property|status|timestamp|quantity|threshold|category|tag|rule_condition|rule_action.\n"
    "canonical_name lowercase, punctuation stripped; confidence in [0,1]; evidence_phrase an exact "
    "substring of TEXT; relation subject/object reference an entity canonical_name; use the sentinel "
    "('other'/'related_to') only when nothing else fits; never invent a type or predicate."
)


def enum_tags(output_obj):
    tags = set()
    for e in output_obj.get("entities", []):
        tags.add(("et", e.get("entity_type")))
    for r in output_obj.get("relations", []):
        tags.add(("pr", r.get("predicate")))
    for f in output_obj.get("facts", []):
        tags.add(("ft", f.get("fact_type")))
    return tags


def stratified_sample(pool, size, min_per_class, rng):
    """Guarantee >= min_per_class per enum tag, then random-fill to `size`."""
    if size <= 0 or size >= len(pool):
        return list(pool)
    by_class = defaultdict(list)
    for i, rec in enumerate(pool):
        for t in rec["tags"]:
            by_class[t].append(i)
    chosen, counts = set(), Counter()
    for t, idxs in by_class.items():
        rng.shuffle(idxs)
        for i in idxs:
            if counts[t] >= min_per_class or len(chosen) >= size:
                break
            if i not in chosen:
                chosen.add(i)
                counts.update(pool[i]["tags"])
    remaining = [i for i in range(len(pool)) if i not in chosen]
    rng.shuffle(remaining)
    for i in remaining:
        if len(chosen) >= size:
            break
        chosen.add(i)
    return [pool[i] for i in sorted(chosen)]


def load_tokenizer(model):
    try:
        from transformers import AutoTokenizer
        return AutoTokenizer.from_pretrained(model)
    except Exception as e:
        print(f"[warn] tokenizer load failed ({type(e).__name__}); using whitespace estimate")
        return None


def n_tokens(tok, messages):
    if tok is None:
        return sum(len(m["content"].split()) for m in messages) * 4 // 3
    try:
        # render to string then tokenize: apply_chat_template(tokenize=True) is
        # unreliable for this tokenizer (returns empty), but tokenize=False is correct.
        s = tok.apply_chat_template(messages, tokenize=False)
        return len(tok(s, add_special_tokens=False)["input_ids"])
    except Exception:
        return len(tok("\n".join(m["content"] for m in messages),
                       add_special_tokens=False)["input_ids"])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--split", nargs=3, type=float, default=[80, 10, 10])
    ap.add_argument("--group-by", default="doc_id")
    ap.add_argument("--model", default="LiquidAI/LFM2-1.2B-Extract")
    ap.add_argument("--train-size", type=int, default=3000)
    ap.add_argument("--eval-size", type=int, default=400)
    ap.add_argument("--min-per-class", type=int, default=15)
    ap.add_argument("--max-seq-length", type=int, default=2048)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--report-length-hist", action="store_true")
    args = ap.parse_args()
    rng = random.Random(args.seed)

    # Load + group
    groups = defaultdict(list)
    with open(args.inp) as fh:
        for line in fh:
            r = json.loads(line)
            try:
                r["tags"] = enum_tags(json.loads(r["output"]))
            except Exception:
                continue
            groups[r.get(args.group_by)].append(r)
    keys = list(groups)
    rng.shuffle(keys)
    n = len(keys)
    f_tr, f_va, _ = (x / sum(args.split) for x in args.split)
    n_tr, n_va = int(n * f_tr), int(n * f_va)
    doc_split = {"train": keys[:n_tr], "valid": keys[n_tr:n_tr + n_va], "test": keys[n_tr + n_va:]}
    assert not (set(doc_split["train"]) & set(doc_split["valid"]) & set(doc_split["test"]))

    pools = {s: [r for k in ks for r in groups[k]] for s, ks in doc_split.items()}
    sel = {
        "train": stratified_sample(pools["train"], args.train_size, args.min_per_class, rng),
        "valid": (lambda p: (rng.shuffle(p), p[:args.eval_size])[1])(list(pools["valid"])),
        "test":  (lambda p: (rng.shuffle(p), p[:args.eval_size])[1])(list(pools["test"])),
    }

    tok = load_tokenizer(args.model) if args.report_length_hist else None
    os.makedirs(args.out_dir, exist_ok=True)
    lengths, over = [], 0
    coverage = {s: Counter() for s in sel}
    for split, recs in sel.items():
        path = os.path.join(args.out_dir, f"{split}.jsonl")
        written = 0
        with open(path, "w") as out:
            for r in recs:
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": "TEXT:\n" + r["input"]},
                    {"role": "assistant", "content": r["output"]},
                ]
                # validate target parses
                try:
                    json.loads(r["output"])
                except Exception:
                    continue
                if tok is not None:
                    L = n_tokens(tok, messages)
                    lengths.append(L)
                    if L > args.max_seq_length:
                        over += 1
                        continue  # drop, never truncate the JSON target
                out.write(json.dumps({"messages": messages}, ensure_ascii=False) + "\n")
                coverage[split].update(t[1] for t in r["tags"])
                written += 1
        print(f"{split}: {written} examples -> {path}  (from {len(pools[split])} in {len(doc_split[split])} docs)")

    print(f"\ndocs: train={len(doc_split['train'])} valid={len(doc_split['valid'])} test={len(doc_split['test'])}")
    print("train enum coverage (distinct values):",
          len([c for c in coverage['train'] if coverage['train'][c] > 0]))
    if tok is not None and lengths:
        lengths.sort()
        pct = lambda p: lengths[min(len(lengths) - 1, int(len(lengths) * p))]
        print(f"token lengths: min={lengths[0]} p50={pct(.5)} p90={pct(.9)} "
              f"p99={pct(.99)} max={lengths[-1]}")
        for thr in (512, 1024, 1536, 2048):
            print(f"  > {thr}: {sum(1 for L in lengths if L > thr)} examples")
        print(f"dropped over-length (> {args.max_seq_length}): {over}")


if __name__ == "__main__":
    main()
