#!/usr/bin/env python3
"""records.py check <records_dir> [--strict] [--passages passages.json ...] [--root DIR]
   records.py build <records_dir> <out_dir> [--strict] [--passages passages.json ...] [--root DIR]

Parses record-format v1.1 (references/record-format.md) and checks every record. `build` also
writes graph.json + graph.html as one derived, byte-stable snapshot.

Refs: record ids, passage ids or aliases (from passages.json), or `file:N[-M]` /
`rel/path/file:N[-M]` resolved against files under --root (default: <records_dir>/..).
A bare filename that names two files with different content is an error (qualify the path).
Warnings (errors with --strict): orphan nodes, concepts with no claim or passage, claims cited by
nothing, integrity cycles (reported as bundles), rank without rank_reason.
Python >= 3.9 stdlib only. Exit 1 on any error.
"""
import hashlib, html, json, os, re, sys

COMMON = ["id", "type", "schema_version", "name", "claim_type", "refs"]
CLAIM_TYPES = {"source_direct", "source_derived", "project_decision", "hypothesis", "observation", "trace"}
ADMISSION = {"RAW", "DEVELOPING", "TESTED", "CANON"}
IMPL = {"none", "documented", "generated", "validated"}
EFFICACY = {"unknown", "reported_good", "reported_poor", "not_tested"}
RANK = {"preferred", "normal", "deprecated"}
CODES = {"N", "I", "X", "W", "L", "-"}
EDGE_AUTH = {"hard", "conditional_hard", "coupled", "supporting", "enriching", "exploratory"}
CONF = {"stated", "inferred", "unknown"}
LANG_KINDS = {"published", "repaired", "profile", "derived", "house_format", "extension", "input"}
RELS = {"adapts", "requires", "consists_of", "member_of", "part_of", "exclusive_with", "ordered_with", "contrasts_with",
        "maps_to", "encodes", "validated_by", "supported_by", "derived_from", "decided_by", "observed_in",
        "supersedes", "may_express", "can_amplify", "pairs_with"}
FIELD_LINKS = {"language": "part_of", "source": "derived_from", "subject": "supported_by", "adapts": "adapts"}
INTEGRITY = {"requires", "consists_of", "member_of", "exclusive_with", "ordered_with"}
EXTRA = {
    "source": ["author", "year", "path", "sha256", "usage"],
    "passage": ["source", "textlayer", "lines", "printed_page"],
    "language": ["kind", "validator"],
    "representation": ["kind", "validator"],
    "construct": ["language", "definition"],
    "concept": ["domain", "definition", "aliases", "triggers", "exclusions"],
    "configuration": ["members", "arity"],
    "claim": ["subject", "predicate", "object"],
    "mapping": ["from", "to", "code", "code_ref"],
    "prompt_rule": ["prompt", "rule"],
    "output_spec": ["family", "fixed_parts", "variable_part", "target", "size_limit"],
    "figure": ["source", "pdf_page", "printed_page", "image", "caption"],
    "trace": ["session", "date", "quote"],
    "decision": ["question", "choice", "alternatives", "rationale", "consequences", "authority", "date"],
    "experiment": ["artifact", "artifact_sha256", "changed_variable", "bundled", "observations", "unknowns"],
    "edge": ["from", "rel", "to", "why"],
}
EMPTY_REFS_OK = {"source", "language", "representation", "trace"}
LIST_LINKS = (("adapts", "adapts"), ("depends_on", "requires"), ("members", "consists_of"), ("disputed_by", "contrasts_with"),
              ("supersedes", "supersedes"))
FENCE = re.compile(r"```record\s*\n(.*?)\n```", re.S)
ID = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
FILEREF = re.compile(r"^([A-Za-z0-9._/-]+\.[A-Za-z0-9]+):(\d+)(?:-(\d+))?$")

def parse(path):
    text = open(path, encoding="utf-8").read()
    m = FENCE.search(text)
    if not m:
        return None, [f"{path}: no ```record block"]
    rec, errs = {}, []
    for n, line in enumerate(m.group(1).split("\n"), 1):
        if not line.strip():
            continue
        if ":" not in line:
            errs.append(f"{path}: record line {n}: not `key: value`")
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if k in rec:
            errs.append(f"{path}: duplicate key {k}")
        if v.startswith("[") and v.endswith("]"):
            inner = v[1:-1].strip()
            v = [x.strip() for x in inner.split("|")] if inner else []
        rec[k] = v
    return rec, errs

class Files:
    """Index of files under root: basename -> {relpath: (lines, sha256)}."""
    def __init__(self, root):
        self.root, self.by_name = root, {}
        for d, dirs, files in os.walk(root):
            dirs[:] = sorted(x for x in dirs if x not in (".git", "__pycache__"))
            for f in files:
                p = os.path.join(d, f)
                try:
                    data = open(p, "rb").read()
                except OSError:
                    continue
                if b"\0" in data[:4096]:
                    continue
                self.by_name.setdefault(f, {})[os.path.relpath(p, root)] = (data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1), hashlib.sha256(data).hexdigest())

    def lines(self, ref):
        """Return (line_count, error)."""
        name = os.path.basename(ref)
        cands = self.by_name.get(name, {})
        if "/" in ref:
            hits = {k: v for k, v in cands.items() if k == ref or k.endswith("/" + ref)}
            if len(hits) == 1:
                return list(hits.values())[0][0], None
            return None, f"{ref} matches {len(hits)} files"
        if not cands:
            return None, f"{ref} not found under root"
        if len({h for _, h in cands.values()}) > 1:
            return None, f"{ref} is ambiguous ({len(cands)} different files share the name; qualify the path)"
        return list(cands.values())[0][0], None

def sccs(nodes, adj):
    index, low, stack, on, out, i = {}, {}, [], set(), [], [0]
    def strong(v):
        index[v] = low[v] = i[0]; i[0] += 1; stack.append(v); on.add(v)
        for w in adj.get(v, ()):
            if w not in index:
                strong(w); low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); on.discard(w); comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                out.append(sorted(comp))
    sys.setrecursionlimit(max(10000, len(nodes) * 4))
    for v in sorted(nodes):
        if v not in index:
            strong(v)
    return sorted(out)

def load(rdir, passage_files, root):
    recs, errs, warns = {}, [], []
    for d, dirs, files in os.walk(rdir):
        dirs.sort()
        for f in sorted(files):
            if not f.endswith(".md") or f.upper() == "README.MD":
                continue
            p = os.path.join(d, f)
            r, e = parse(p)
            errs += e
            if r is None:
                continue
            rid = r.get("id")
            if rid in recs:
                errs.append(f"{p}: duplicate id {rid}")
            r["_file"] = os.path.relpath(p, rdir)
            recs[rid] = r
    passages = set()
    for pf in passage_files:
        data = json.load(open(pf, encoding="utf-8"))
        if "passages" in data:
            passages |= set(data["passages"]) | set(data.get("aliases", {}))
        else:
            passages |= set(data)
    files = Files(root)
    cited = set()
    for rid, r in sorted(recs.items(), key=lambda kv: str(kv[0])):
        w, t = r["_file"], r.get("type")
        for k in COMMON + EXTRA.get(t, []):
            if k not in r or r[k] == "":
                errs.append(f"{w}: missing {k}")
        if t not in EXTRA:
            errs.append(f"{w}: unknown type {t}")
        if rid and not ID.match(str(rid)):
            errs.append(f"{w}: bad id {rid}")
        ct = r.get("claim_type")
        if ct not in CLAIM_TYPES:
            errs.append(f"{w}: claim_type {ct} not in {sorted(CLAIM_TYPES)}")
        if ct in ("project_decision", "observation", "trace") and not r.get("authority"):
            errs.append(f"{w}: {ct} needs authority")
        for k, allowed in (("status_admission", ADMISSION), ("status_implementation", IMPL),
                           ("status_efficacy", EFFICACY), ("rank", RANK)):
            if k in r and r[k] not in allowed:
                errs.append(f"{w}: {k}={r[k]} not in {sorted(allowed)}")
        if "adapts" in r:
            for k in ("change", "reason", "loss"):
                if not r.get(k):
                    errs.append(f"{w}: adapts {r['adapts']} but {k} is missing")
            if ct == "source_direct":
                errs.append(f"{w}: an adaptation cannot be source_direct")
            if r["adapts"] not in recs:
                errs.append(f"{w}: adapts {r['adapts']} is not a record")
        if "rank" in r and not r.get("rank_reason"):
            warns.append(f"{w}: rank without rank_reason")
        if t == "mapping" and r.get("code") not in CODES:
            errs.append(f"{w}: code {r.get('code')} not in {sorted(CODES)}")
        if t in ("language", "representation") and r.get("kind") not in LANG_KINDS:
            errs.append(f"{w}: kind {r.get('kind')} not in {sorted(LANG_KINDS)}")
        if t == "edge":
            if r.get("rel") not in RELS:
                errs.append(f"{w}: rel {r.get('rel')} not in closed list")
            if "authority" in r and r["authority"] not in EDGE_AUTH and ct not in ("project_decision", "observation", "trace"):
                errs.append(f"{w}: edge authority {r['authority']} not in {sorted(EDGE_AUTH)}")
            if "confidence" in r and r["confidence"] not in CONF:
                errs.append(f"{w}: confidence {r['confidence']} not in {sorted(CONF)} (no invented numbers)")
            for end in ("from", "to"):
                if r.get(end) not in recs:
                    errs.append(f"{w}: edge {end} {r.get(end)} is not a record")
        refs = r.get("refs", [])
        if not isinstance(refs, list):
            errs.append(f"{w}: refs must be a list")
            refs = []
        if not refs and t not in EMPTY_REFS_OK and ct != "hypothesis" and not (t == "decision" and ct == "project_decision"):
            errs.append(f"{w}: refs empty")
        for ref in refs + ([r["code_ref"]] if t == "mapping" and r.get("code_ref") else []):
            if ref in recs:
                cited.add(ref)
                continue
            if ref in passages:
                continue
            fm = FILEREF.match(ref)
            if fm:
                n, err = files.lines(fm.group(1))
                a, b = int(fm.group(2)), int(fm.group(3) or fm.group(2))
                if err:
                    errs.append(f"{w}: ref {ref}: {err}")
                elif not (1 <= a <= b <= n):
                    errs.append(f"{w}: ref {ref} out of range ({n} lines)")
            else:
                errs.append(f"{w}: ref {ref} is neither a record, a passage id, nor file:line")
        for field, _ in LIST_LINKS:
            v = r.get(field)
            v = [v] if isinstance(v, str) and field == "adapts" else v
            if isinstance(v, list):
                for x in v:
                    if x in recs:
                        cited.add(x)
                    elif field in ("disputed_by", "supersedes"):
                        errs.append(f"{w}: {field} {x} is not a record")
    # graph-level checks
    linked = set()
    adj = {}
    for rid, r in recs.items():
        for k, v in r.items():
            if k in ("id", "_file"):
                continue
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, str) and x in recs and x != rid:
                    linked |= {rid, x}
        if r.get("type") == "edge" and r.get("from") in recs and r.get("to") in recs:
            linked |= {r["from"], r["to"]}
            if r.get("rel") in INTEGRITY:
                adj.setdefault(r["from"], set()).add(r["to"])
        for field, rel in LIST_LINKS:
            v = r.get(field)
            v = [v] if isinstance(v, str) and field == "adapts" else v
            if isinstance(v, list):
                for x in v:
                    if x in recs:
                        linked |= {rid, x}
                        if rel in INTEGRITY:
                            adj.setdefault(rid, set()).add(x)
    for rid, r in sorted(recs.items(), key=lambda kv: str(kv[0])):
        t = r.get("type")
        if t == "edge":
            continue
        if rid not in linked and rid not in cited:
            warns.append(f"{r['_file']}: orphan (no edge, no list link, cited by nothing)")
        if t == "concept":
            refs = r.get("refs", []) if isinstance(r.get("refs"), list) else []
            if not any((x in passages) or FILEREF.match(x) or (recs.get(x, {}).get("type") == "claim") for x in refs) \
               and not any(recs.get(e, {}).get("type") == "claim" and recs[e].get("subject") == rid for e in recs):
                warns.append(f"{r['_file']}: concept with no claim and no passage ref")
        if t == "claim" and rid not in cited and rid not in linked:
            warns.append(f"{r['_file']}: claim cited by nothing")
    bundles = sccs([k for k in recs if recs[k].get("type") != "edge"], adj)
    for b in bundles:
        warns.append(f"integrity cycle (bundle, resolve once): {' -> '.join(b)}")
    return recs, errs, warns, bundles

def build(recs, out, bundles):
    os.makedirs(out, exist_ok=True)
    nodes = {k: {kk: vv for kk, vv in v.items() if kk != "_file"} for k, v in recs.items() if v.get("type") != "edge"}
    edges = []
    for k, v in recs.items():
        if v.get("type") == "edge":
            e = {"id": k, "from": v["from"], "rel": v["rel"], "to": v["to"], "why": v["why"],
                 "integrity": v["rel"] in INTEGRITY, "refs": v.get("refs", [])}
            for opt in ("authority", "activation_if", "scope", "confidence"):
                if opt in v:
                    e[opt] = v[opt]
            edges.append(e)
        for field, rel in LIST_LINKS:
            fv = v.get(field)
            fv = [fv] if isinstance(fv, str) and field == "adapts" else fv
            for tgt in fv if isinstance(fv, list) else []:
                if tgt in recs:
                    edges.append({"id": f"{k}~{field}~{tgt}", "from": k, "rel": rel, "to": tgt,
                                  "why": f"declared in {field}", "integrity": rel in INTEGRITY, "refs": []})
    for k, v in recs.items():
        t = v.get("type")
        if t == "mapping" and v.get("from") in recs and v.get("to") in recs:
            edges.append({"id": f"{k}~maps", "from": v["from"], "rel": "maps_to", "to": v["to"], "why": f"mapping {k} (code {v.get('code')})",
                          "integrity": False, "refs": [], "via": k})
        for field, rel in FIELD_LINKS.items():
            if field == "adapts" or t in ("edge", "mapping"):
                continue
            tgt = v.get(field)
            if isinstance(tgt, str) and tgt in recs and tgt != k:
                edges.append({"id": f"{k}~{field}~{tgt}", "from": k, "rel": rel, "to": tgt, "why": f"declared in {field}",
                              "integrity": False, "refs": []})
        for ref in v.get("refs", []) if isinstance(v.get("refs"), list) else []:
            if ref in recs and ref != k and t != "edge":
                edges.append({"id": f"{k}~ref~{ref}", "from": k, "rel": "supported_by", "to": ref, "why": "cited in refs",
                              "integrity": False, "refs": []})
    edges.sort(key=lambda e: e["id"])
    body = json.dumps({"nodes": nodes, "edges": edges, "bundles": bundles}, sort_keys=True, ensure_ascii=False)
    graph = {"input_sha256": hashlib.sha256(body.encode()).hexdigest(), "format": "record-format v1.1",
             "counts": {"nodes": len(nodes), "edges": len(edges), "bundles": len(bundles)},
             "nodes": nodes, "edges": edges, "bundles": bundles}
    with open(os.path.join(out, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(graph, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    by_type, out_e, in_e = {}, {}, {}
    for k, v in sorted(nodes.items()):
        by_type.setdefault(v["type"], []).append(k)
    for e in edges:
        out_e.setdefault(e["from"], []).append(e)
        in_e.setdefault(e["to"], []).append(e)
    esc = html.escape
    parts = ["<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Record graph</title>",
             "<style>:root{--bg:#fff;--fg:#111;--code:#f2f2f2;--line:#ddd}@media(prefers-color-scheme:dark){:root{--bg:#111;--fg:#ddd;--code:#222;--line:#333}}"
             "body{font:14px system-ui;margin:16px;max-width:1100px;background:var(--bg);color:var(--fg)}details{margin:4px 0}"
             "code{background:var(--code);padding:1px 3px}td,th{border-bottom:1px solid var(--line);padding:3px 6px;text-align:left;vertical-align:top}"
             "input{width:100%;padding:6px;margin:8px 0}</style>",
             f"<h1>Record graph</h1><p>Derived from records (input sha256 <code>{graph['input_sha256'][:16]}</code>). "
             f"{len(nodes)} nodes, {len(edges)} edges, {len(bundles)} integrity bundles. Rebuild, never edit.</p>",
             "<input id=q placeholder='filter by id or name'>"]
    for t in sorted(by_type):
        parts.append(f"<h2>{esc(t)} ({len(by_type[t])})</h2>")
        for k in by_type[t]:
            v = nodes[k]
            rows = "".join(f"<tr><th>{esc(f)}</th><td>{esc(' | '.join(x) if isinstance(x, list) else str(x))}</td></tr>" for f, x in sorted(v.items()))
            links = "".join(f"<li>→ <b>{esc(e['rel'])}</b>{' ['+esc(e['authority'])+']' if 'authority' in e else ''} <a href='#{esc(e['to'])}'>{esc(e['to'])}</a> — {esc(e['why'])}</li>" for e in out_e.get(k, []))
            links += "".join(f"<li>← <b>{esc(e['rel'])}</b> <a href='#{esc(e['from'])}'>{esc(e['from'])}</a></li>" for e in in_e.get(k, []))
            parts.append(f"<details id='{esc(k)}' data-k='{esc((k + ' ' + str(v.get('name', ''))).lower())}'><summary><code>{esc(k)}</code> {esc(str(v.get('name', '')))}</summary><table>{rows}</table><ul>{links}</ul></details>")
    parts.append("<script>q.oninput=()=>{const s=q.value.toLowerCase();document.querySelectorAll('details').forEach(d=>d.style.display=d.dataset.k.includes(s)?'':'none')}</script>")
    with open(os.path.join(out, "graph.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")
    return graph

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("check", "build"):
        sys.exit(__doc__)
    strict = "--strict" in a
    pfiles = [a[i + 1] for i, x in enumerate(a) if x == "--passages"]
    root = a[a.index("--root") + 1] if "--root" in a else os.path.join(a[1], "..")
    recs, errs, warns, bundles = load(a[1], pfiles, root)
    for e in errs:
        print("ERROR " + e)
    for wn in warns:
        print(("ERROR " if strict else "WARN  ") + wn)
    print(f"records: {len(recs)} checked, {len(errs)} errors, {len(warns)} warnings, {len(bundles)} integrity bundles")
    if errs or (strict and warns):
        sys.exit(1)
    if a[0] == "build":
        g = build(recs, a[2], bundles)
        print(f"graph: {g['counts']['nodes']} nodes, {g['counts']['edges']} edges -> {a[2]}")

if __name__ == "__main__":
    main()
