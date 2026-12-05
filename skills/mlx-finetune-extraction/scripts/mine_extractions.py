#!/usr/bin/env python3
"""Mine Polymath `ghost_b_extractions` rows into chat-ready training pairs.

Common path (Mongo rows) needs only pymongo — the entities/relations/facts are
already consolidated dicts and the chunk text is inline on `row["text"]`, so there
is NO JSONL parsing and NO cross-collection join. (For a raw compact-JSONL export
instead, use convert_jsonl_to_json.py, which reuses Polymath's own parser.)

Output: one JSON object per line —
  {"input": <chunk text>, "output": <compact ExtractionResponse JSON string>,
   "doc_id":..., "corpus_id":..., "chunk_id":...}

Env/creds: reads MONGODB_URI / MONGODB_DATABASE from --uri/--db, then the process
env, then --env-file (the repo .env). The Docker host `mongodb` is rewritten to
`localhost` for host-side access.
"""
import argparse, json, os
from pymongo import MongoClient

ENTITY_SENTINEL = "other"
RELATION_SENTINEL = "related_to"

# Whitelists = the LLMEntity / LLMRelation / LLMFact contracts (ghost_b_schemas.py).
# Anything outside these (e.g. source_predicate, validation_status) is dropped.
ENT_KEEP  = ("canonical_name", "surface_form", "entity_type", "confidence",
             "query_aliases", "definitional_phrase", "object_kind")
REL_KEEP  = ("subject", "predicate", "object", "object_kind", "confidence",
             "evidence_phrase", "relation_cue")
FACT_KEEP = ("subject", "fact_type", "property_name", "value", "unit",
             "condition", "confidence", "evidence_phrase")

_EMPTY = (None, "", [], {})


def load_env(path):
    env = {}
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return env


def clean_list(items, keep, drop_key=None, sentinel=None):
    """Keep only contract fields; drop empties; optionally drop sentinel-typed items."""
    out = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        if sentinel is not None and drop_key and it.get(drop_key) == sentinel:
            continue
        rec = {k: it[k] for k in keep if k in it and it[k] not in _EMPTY}
        if rec:
            out.append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--uri", default=None)
    ap.add_argument("--db", default=None)
    ap.add_argument("--env-file", default="/Users/king/polymath_v3.3/.env")
    ap.add_argument("--status", default="ok")
    ap.add_argument("--drop-sentinels", action="store_true",
                    help="drop entities typed 'other' and relations 'related_to'")
    ap.add_argument("--drop-noisy", action="store_true",
                    help="skip rows with entity/relation remap or >2 evidence drops")
    ap.add_argument("--min-items", type=int, default=1,
                    help="min (entities+relations+facts) after filtering")
    ap.add_argument("--limit", type=int, default=0, help="cap kept rows (0 = all)")
    ap.add_argument("--rank-by-richness", action="store_true",
                    help="when --limit is set, keep the richest rows first")
    args = ap.parse_args()

    env = load_env(args.env_file)
    uri = (args.uri or os.environ.get("MONGODB_URI") or env.get("MONGODB_URI")
           or "mongodb://localhost:27017/polymath")
    uri = uri.replace("@mongodb:", "@localhost:").replace("://mongodb:", "://localhost:")
    dbn = (args.db or os.environ.get("MONGODB_DATABASE") or env.get("MONGODB_DATABASE")
           or "polymath")

    cli = MongoClient(uri, serverSelectionTimeoutMS=8000)
    db = cli[dbn]
    gb, chunks = db["ghost_b_extractions"], db["chunks"]

    kept, skipped = [], 0
    ent_counts, pred_counts, fact_counts = {}, {}, {}
    cur = gb.find({"status": args.status}, no_cursor_timeout=True)
    try:
        for row in cur:
            text = row.get("text")
            if not text:  # pre-Pt-10b fallback: join to chunks
                cj = chunks.find_one({"corpus_id": row.get("corpus_id"),
                                      "doc_id": row.get("doc_id"),
                                      "chunk_id": row.get("chunk_id")})
                text = (cj or {}).get("text")
            if not text:
                skipped += 1
                continue
            if args.drop_noisy and (row.get("relation_remap_count", 0)
                                    or row.get("entity_remap_count", 0)
                                    or row.get("evidence_drop_count", 0) > 2):
                skipped += 1
                continue

            ents = clean_list(row.get("entities"), ENT_KEEP, "entity_type",
                              ENTITY_SENTINEL if args.drop_sentinels else None)
            rels = clean_list(row.get("relations"), REL_KEEP, "predicate",
                              RELATION_SENTINEL if args.drop_sentinels else None)
            facts = clean_list(row.get("facts"), FACT_KEEP)

            if len(ents) + len(rels) + len(facts) < args.min_items:
                skipped += 1
                continue

            target = {"entities": ents, "relations": rels, "facts": facts}
            kept.append({
                "input": text,
                "output": json.dumps(target, separators=(",", ":"), ensure_ascii=False),
                "doc_id": row.get("doc_id"),
                "corpus_id": row.get("corpus_id"),
                "chunk_id": row.get("chunk_id"),
                "_rich": len(ents) + len(rels) + len(facts),
            })
            for e in ents:
                ent_counts[e.get("entity_type")] = ent_counts.get(e.get("entity_type"), 0) + 1
            for r in rels:
                pred_counts[r.get("predicate")] = pred_counts.get(r.get("predicate"), 0) + 1
            for f in facts:
                fact_counts[f.get("fact_type")] = fact_counts.get(f.get("fact_type"), 0) + 1
    finally:
        cur.close()

    if args.limit and args.rank_by_richness:
        kept.sort(key=lambda r: r["_rich"], reverse=True)
    if args.limit and len(kept) > args.limit:
        kept = kept[:args.limit]

    with open(args.out, "w") as fh:
        for r in kept:
            r.pop("_rich", None)
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"kept={len(kept)}  skipped={skipped}  ->  {args.out}")
    print(f"entity_types({len(ent_counts)}):",
          dict(sorted(ent_counts.items(), key=lambda x: -x[1])))
    print(f"predicates({len(pred_counts)}):",
          dict(sorted(pred_counts.items(), key=lambda x: -x[1])))
    print(f"fact_types({len(fact_counts)}):",
          dict(sorted(fact_counts.items(), key=lambda x: -x[1])))
    cli.close()


if __name__ == "__main__":
    main()
