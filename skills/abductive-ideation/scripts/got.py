#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["networkx>=3.0", "pyyaml>=6.0"]
# ///
"""got.py: topology audit and trace checks for abductive, graph-of-thoughts ideation.

Code owns the mechanics (clusters, distance, patterns, trace checks).
The model owns the meaning (which collision is worth an idea).

  uv run got.py audit   GRAPH [--facets F] [--cluster-by ATTR] [--type-attr ATTR] [--out DIR] [--top N]
  uv run got.py check   IDEAS [--graph GRAPH] [--facets F] [--cluster-by ATTR] [--type-attr ATTR]
  uv run got.py judge   IDEAS --emit-solve FILE | --emit-judge FILE --answers FILE | --ingest FILE --by WHO   (ingest once per judge: the worst verdict is the record)
  uv run got.py report  IDEAS [-o REPORT.md] [same graph options as check]
  uv run got.py selftest

GRAPH: node-link JSON (graphify graph.json, networkx, d3), {"nodes","edges"} JSON or YAML,
       {"triples": [[s,p,o]]}, a CSV/TSV of subject,predicate,object, or a Mermaid flowchart.
Exit codes: 0 ok, 1 a check failed, 2 bad input.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import re
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

try:
    import networkx as nx
except ImportError:  # pragma: no cover
    sys.exit("got.py needs networkx. Run it with `uv run got.py ...` or `pip install networkx pyyaml`.")
try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

OPPOSE_REL = {"contradicts", "opposes", "conflicts_with", "conflicts", "inhibits", "blocks", "negates",
              "trade_off", "tradeoff", "versus", "competes_with", "excludes", "undermines", "refutes"}
TYPE_ATTRS = ("type", "class", "kind", "node_type", "file_type")
REL_ATTRS = ("relation", "predicate", "label", "type", "rel")
OPERATORS = ("aggregation", "triangulation", "isomorphism")
SCRATCH = re.compile(r"\b(hypothes[ie]s|branch|option|candidate)\s+[A-H]\b|\bv\+|\bas (stated|shown|said) above\b|"
                     r"\bsee above\b|\bthe previous (step|layer|branch)\b|\blayer\s+[0-4]\b|\bQ_(ind|dep)\b", re.I)


# ----------------------------------------------------------------------------- loading
def norm(s: object) -> str:
    t = re.sub(r"[^a-z0-9]+", " ", str(s).casefold()).strip()
    return re.sub(r"^(the|a|an) ", "", t)


def read_struct(path: Path):
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        return json.loads(text)
    if yaml is None:
        sys.exit(f"{path}: reading YAML needs pyyaml (use `uv run`), or give JSON.")
    return yaml.safe_load(text)


MERMAID = re.compile(
    r'^\s*([\w.-]+)\s*(?:[\[\(\{]+\s*"?([^\]\)\}"]+?)"?\s*[\]\)\}]+)?\s*'
    r'(?:--\s*([^->|][^>|]*?)\s*--+>|-\.\s*([^.>|]+?)\s*\.->|[-=.]+>\s*\|\s*([^|]+?)\s*\||[-=.]+>|---)\s*'
    r'([\w.-]+)\s*(?:[\[\(\{]+\s*"?([^\]\)\}"]+?)"?\s*[\]\)\}]+)?')


class Graph:
    """nodes: id -> {label, type, attrs}; edges: (s, t, relation, confidence)."""

    def __init__(self):
        self.nodes: dict[str, dict] = {}
        self.edges: list[tuple[str, str, str, str]] = []
        self.directed = True

    def add_node(self, nid, **attrs):
        nid = str(nid)
        cur = self.nodes.setdefault(nid, {"label": nid, "attrs": {}})
        if attrs.get("label"):
            cur["label"] = str(attrs["label"])
        cur["attrs"].update({k: v for k, v in attrs.items() if k != "label" and v is not None})
        return nid

    def add_edge(self, s, t, rel="related_to", conf=""):
        s, t = self.add_node(s), self.add_node(t)
        if s != t:
            self.edges.append((s, t, str(rel or "related_to"), str(conf or "")))


def load_graph(path: Path) -> Graph:
    g = Graph()
    suf = path.suffix.lower()
    if suf in (".csv", ".tsv"):
        with path.open(encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh, delimiter="\t" if suf == ".tsv" else ","))
        if rows and norm(rows[0][0]) in ("subject", "source", "s", "from", "head"):
            rows = rows[1:]
        for r in rows:
            if len(r) >= 3 and r[0].strip() and r[2].strip():
                g.add_edge(r[0].strip(), r[2].strip(), r[1].strip(), r[3].strip() if len(r) > 3 else "")
        return g
    if suf in (".mmd", ".mermaid", ".md", ".txt"):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            m = MERMAID.match(line)
            if not m or m.group(1) in ("graph", "flowchart", "subgraph", "classDef", "class", "style", "linkStyle"):
                continue
            a, la, r1, r2, r3, b, lb = m.groups()
            g.add_node(a, label=la)
            g.add_node(b, label=lb)
            g.add_edge(a, b, (r1 or r2 or r3 or "related_to").strip())
        if not g.edges:
            sys.exit(f"{path}: no Mermaid edges found (one edge per line, e.g. `A -->|causes| B`).")
        return g
    d = read_struct(path)
    if not isinstance(d, dict):
        sys.exit(f"{path}: expected an object with nodes and edges.")
    if "triples" in d:
        for s, p, o, *rest in d["triples"]:
            g.add_edge(s, o, p, rest[0] if rest else "")
    g.directed = bool(d.get("directed", True))
    for n in d.get("nodes", []):
        if isinstance(n, dict) and "id" in n:
            g.add_node(n["id"], **{k: v for k, v in n.items() if k != "id"})
        elif not isinstance(n, dict):
            g.add_node(n)
    for e in d.get("links", d.get("edges", [])):
        s, t = e.get("source", e.get("from")), e.get("target", e.get("to"))
        s = s.get("id") if isinstance(s, dict) else s
        t = t.get("id") if isinstance(t, dict) else t
        if s is None or t is None:
            continue
        rel = next((e[k] for k in REL_ATTRS if e.get(k)), "related_to")
        g.add_edge(s, t, rel, e.get("confidence", e.get("provenance", "")))
    if not g.nodes:
        sys.exit(f"{path}: no nodes found.")
    return g


class World:
    """The graph plus everything the audit and the checks need."""

    def __init__(self, g: Graph, facets_path: Path | None, cluster_by: str | None, type_attr: str | None,
                 hub_types: set[str], seed: int = 7):
        self.problems: list[str] = []
        self.type_attr = type_attr or next(
            (a for a in TYPE_ATTRS if sum(1 for n in g.nodes.values() if n["attrs"].get(a)) > len(g.nodes) / 2), None)
        ntype = {n: str(v["attrs"].get(self.type_attr, "")) if self.type_attr else "" for n, v in g.nodes.items()}
        hubs = {n for n in g.nodes if ntype[n].casefold() in hub_types}
        # facet layer: hub nodes inside the graph and/or a facets file
        self.facet_def: dict[str, dict] = {}
        self.labels: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
        for s, t, rel, _ in g.edges:
            for h, n in ((s, t), (t, s)):
                if h in hubs and n not in hubs:
                    fname = str(g.nodes[h]["attrs"].get("facet") or ntype[h])
                    self.labels[n][fname].add(str(g.nodes[h]["attrs"].get("value") or g.nodes[h]["label"]))
        if facets_path:
            fd = read_struct(facets_path)
            self.facet_def = fd.get("facets", {}) or {}
            by_label = defaultdict(list)
            for n, v in g.nodes.items():
                by_label[norm(v["label"])].append(n)
            for key, lab in (fd.get("labels", {}) or {}).items():
                key = str(key)  # a node id, or a label that names exactly one node
                hit = by_label.get(norm(key), [])
                nid = key if key in g.nodes else (hit[0] if len(hit) == 1 else key)
                for f, v in (lab or {}).items():
                    vals = v if isinstance(v, list) else [v]
                    self.labels[nid][f].update(str(x) for x in vals if x not in (None, ""))
        self.full = g
        self.hubs = hubs
        self.nodes = {n: v for n, v in g.nodes.items() if n not in hubs}
        self.ntype = {n: ntype[n] for n in self.nodes}
        self.edges = [(s, t, r, c) for s, t, r, c in g.edges if s not in hubs and t not in hubs]
        self.directed = g.directed
        self.rel: dict[tuple[str, str], set[str]] = defaultdict(set)
        for s, t, r, _ in self.edges:
            self.rel[(s, t)].add(r)
        self.U = nx.Graph()
        self.U.add_nodes_from(self.nodes)
        self.U.add_edges_from((s, t) for s, t, _, _ in self.edges)
        self.deg = dict(self.U.degree())
        self.by_norm: dict[str, list[str]] = defaultdict(list)
        for n, v in self.nodes.items():
            self.by_norm[norm(v["label"])].append(n)
        # closed-world facet vocabulary
        for n, lab in self.labels.items():
            if n not in self.nodes:
                self.problems.append(f"facet label for unknown node `{n}`")
            for f, vals in lab.items():
                allowed = (self.facet_def.get(f) or {}).get("values")
                if facets_path and f not in self.facet_def and not hubs:
                    self.problems.append(f"node `{n}` uses facet `{f}`, which the vocabulary does not define")
                for v in vals:
                    if allowed and v not in allowed:
                        self.problems.append(f"node `{n}`: `{f}: {v}` is outside the closed vocabulary")
        self.opp: dict[str, set[frozenset]] = {
            f: {frozenset(map(str, p)) for p in (d or {}).get("opposes", []) or []} for f, d in self.facet_def.items()}
        # clusters
        self.cluster_by = cluster_by
        if not cluster_by and all("community" in v["attrs"] for v in self.nodes.values()):
            self.cluster_by = "community"
        self.cluster: dict[str, str] = {}
        if self.cluster_by:
            for n, v in self.nodes.items():
                c = v["attrs"].get(self.cluster_by)
                name = v["attrs"].get(f"{self.cluster_by}_name")
                self.cluster[n] = "(none)" if c in (None, "") else (f"{c}:{name}" if name else str(c))
            self.cluster_source = f"node attribute `{self.cluster_by}`"
        else:
            comms = nx.community.louvain_communities(self.U, seed=seed) if self.U.number_of_edges() else [
                {n} for n in self.nodes]
            for i, com in enumerate(sorted(comms, key=lambda c: (-len(c), min(c)))):
                hub = max(com, key=lambda n: (self.deg[n], n))
                for n in com:
                    self.cluster[n] = f"{i}:{self.nodes[hub]['label']}"
            self.cluster_source = f"Louvain communities (seed {seed})"

    # -- helpers
    def lab(self, n):
        return self.nodes[n]["label"] if n in self.nodes else str(n)

    def resolve(self, ref):
        ref = str(ref)
        if ref in self.nodes:
            return ref
        hit = self.by_norm.get(norm(ref), [])
        return hit[0] if len(hit) == 1 else None

    def adjacent(self, a, b):
        return self.U.has_edge(a, b)

    def has_rel(self, s, r, o):
        rels = set(self.rel.get((s, o), ()))
        if not self.directed:
            rels |= self.rel.get((o, s), set())
        return bool(rels) if r in ("*", "", None) else r in rels

    def dist(self, a, b, cutoff=8):
        try:
            return nx.shortest_path_length(self.U, a, b)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def sig(self, n):
        return {(f, v) for f, vals in self.labels.get(n, {}).items() for v in vals}

    def opposing(self, a, b):
        out = []
        for f, pairs in self.opp.items():
            for va in self.labels.get(a, {}).get(f, ()):
                for vb in self.labels.get(b, {}).get(f, ()):
                    if frozenset((va, vb)) in pairs:
                        out.append((f, va, vb))
        return out

    def profile(self, n):
        """Typed neighbourhood: (direction, relation, neighbour type) -> neighbour ids."""
        p = defaultdict(list)
        for s, t, r, _ in self.edges:
            if s == n:
                p[("out", r, self.ntype[t])].append(t)
            elif t == n:
                p[("in", r, self.ntype[s])].append(s)
        return p


def make_world(args, graph_path=None, facets=None, cluster_by=None, type_attr=None) -> World:
    gp = Path(graph_path or args.graph)
    if not gp.exists():
        sys.exit(f"graph not found: {gp}")
    fp = facets or getattr(args, "facets", None)
    hubs = {h.casefold() for h in (getattr(args, "hub_types", None) or "facet").split(",") if h}
    return World(load_graph(gp), Path(fp) if fp else None, cluster_by or getattr(args, "cluster_by", None),
                 type_attr or getattr(args, "type_attr", None), hubs)


# ----------------------------------------------------------------------------- audit
def audit(w: World, top: int = 25) -> dict:
    clusters = defaultdict(list)
    for n, c in w.cluster.items():
        clusters[c].append(n)
    order = sorted(clusters, key=lambda c: (-len(clusters[c]), c))
    internal, cross = Counter(), Counter()
    cross_edges = 0
    for s, t, _, _ in w.edges:
        cs, ct = w.cluster[s], w.cluster[t]
        if cs == ct:
            internal[cs] += 1
        else:
            cross[cs] += 1
            cross[ct] += 1
            cross_edges += 1
    total = len(w.edges)
    sealed = [c for c in order if cross[c] == 0]
    islands = len(order) > 1 and (cross_edges == 0 or cross_edges / max(total, 1) < 0.02 or len(sealed) * 2 >= len(order))
    out: dict = {
        "nodes": len(w.nodes), "edges": total, "hub_nodes": len(w.hubs), "directed": w.directed,
        "type_attr": w.type_attr, "cluster_source": w.cluster_source, "cross_cluster_edges": cross_edges,
        "components": nx.number_connected_components(w.U), "islands": islands,
        "labelled_nodes": sum(1 for n in w.nodes if w.labels.get(n)), "problems": w.problems,
        "types": dict(Counter(w.ntype.values()).most_common()),
        "clusters": [{
            "name": c, "nodes": len(clusters[c]), "internal_edges": internal[c], "cross_edges": cross[c],
            "cohesion": round(2 * internal[c] / (len(clusters[c]) * (len(clusters[c]) - 1)), 3) if len(clusters[c]) > 1 else 0.0,
            "top": [w.lab(n) for n in sorted(clusters[c], key=lambda n: (-w.deg[n], w.lab(n)))[:5]]} for c in order],
    }
    # bridges: nodes that touch two or more clusters
    br = []
    for n in w.nodes:
        cs = {w.cluster[m] for m in w.U[n]} | {w.cluster[n]}
        if len(cs) > 1:
            br.append({"node": w.lab(n), "cluster": w.cluster[n], "touches": len(cs), "degree": w.deg[n]})
    out["bridges"] = sorted(br, key=lambda b: (-b["touches"], -b["degree"]))[:top]

    # candidate pairs
    labelled = [n for n in w.nodes if w.labels.get(n)]
    use_facets = bool(labelled)
    if use_facets and len(labelled) <= 700:
        pool = labelled
    else:
        pool = [n for c in order[:30] for n in sorted(clusters[c], key=lambda n: (-w.deg[n], n))[:6]]
    freq = Counter(fv for n in labelled for fv in w.sig(n))
    dist_cache = {}

    def d(a, b):
        if a not in dist_cache:
            dist_cache[a] = nx.single_source_shortest_path_length(w.U, a)
        return dist_cache[a].get(b)

    far, analog, collide, oppose = [], [], [], []
    for a, b in itertools.combinations(pool, 2):
        if w.adjacent(a, b):
            continue
        same_cluster = w.cluster[a] == w.cluster[b]
        dd = d(a, b)
        row = {"a": w.lab(a), "b": w.lab(b), "a_id": a, "b_id": b, "cluster_a": w.cluster[a], "cluster_b": w.cluster[b],
               "type_a": w.ntype[a], "type_b": w.ntype[b], "distance": dd}
        if not use_facets:
            if not same_cluster and (dd is None or dd >= 2):
                row["rank"] = (0 if dd is None else -dd, -(w.deg[a] * w.deg[b]))
                far.append(row)
            continue
        sa, sb = w.sig(a), w.sig(b)
        shared = sorted(sa & sb)
        opp = w.opposing(a, b)
        row["shared"] = [f"{f}={v}" for f, v in shared]
        same_type = w.ntype[a] == w.ntype[b]
        if opp and same_type:
            row["opposes"] = [f"{f}: {x} vs {y}" for f, x, y in opp]
            row["rank"] = (-len(shared), same_cluster, w.lab(a))
            oppose.append(row)
        elif shared and same_type and not same_cluster:
            row["rank"] = (-len(shared), -sum(1 / freq[fv] for fv in shared), w.lab(a))
            analog.append(row)
        elif not shared and not same_cluster and sa and sb:
            row["rank"] = (-sum(1 / freq[fv] for fv in sa | sb) / len(sa | sb), w.lab(a))
            collide.append(row)

    def cut(rows):
        rows = sorted(rows, key=lambda r: r["rank"])[:top]
        for r in rows:
            r.pop("rank", None)
        return rows

    for s, t, r, _ in w.edges:  # oppositions the graph states as edges
        if norm(r).replace(" ", "_") in OPPOSE_REL:
            oppose.insert(0, {"a": w.lab(s), "b": w.lab(t), "a_id": s, "b_id": t, "cluster_a": w.cluster[s],
                              "cluster_b": w.cluster[t], "type_a": w.ntype[s], "type_b": w.ntype[t], "distance": 1,
                              "shared": [], "opposes": [f"edge: {r}"], "rank": (-99, False, w.lab(s))})
    out["pair_counts"] = {"distant": len(far), "analogy": len(analog), "collision": len(collide), "opposition": len(oppose)}
    out["distant_pairs"], out["analogies"], out["collisions"], out["oppositions"] = cut(far), cut(analog), cut(collide), cut(oppose)

    # typed pattern census, holes and open slots
    if w.type_attr:
        triple_by_cluster = defaultdict(Counter)
        triple_total = Counter()
        has_out, has_in = defaultdict(set), defaultdict(set)
        for s, t, r, _ in w.edges:
            key = (w.ntype[s], r, w.ntype[t])
            triple_total[key] += 1
            for c in {w.cluster[s], w.cluster[t]}:
                triple_by_cluster[key][c] += 1
            has_out[key].add(s)
            has_in[key].add(t)
        nodes_of = defaultdict(list)
        for n, t in w.ntype.items():
            nodes_of[t].append(n)
        census, holes, slots = [], [], []
        for key, per in sorted(triple_by_cluster.items(), key=lambda kv: (-triple_total[kv[0]], kv[0])):
            ts, r, to = key
            census.append({"pattern": f"{ts} -{r}-> {to}", "total": triple_total[key], "clusters": len(per),
                           "per_cluster": dict(per)})
            eligible = [c for c in order if any(w.ntype[n] in (ts, to) for n in clusters[c])]
            if len(eligible) >= 3 and len(per) / len(eligible) >= 0.6:
                for c in eligible:
                    if c not in per:
                        holes.append({"cluster": c, "pattern": f"{ts} -{r}-> {to}", "present_in": f"{len(per)}/{len(eligible)}"})
            for side, have, typ, word in (("out", has_out[key], ts, "has no"), ("in", has_in[key], to, "is the object of no")):
                pool_t = nodes_of[typ]
                cov = len(have) / len(pool_t) if pool_t else 0
                if 0.5 <= cov < 1 and len(pool_t) >= 4:
                    missing = sorted((n for n in pool_t if n not in have), key=w.lab)
                    skew = []
                    if use_facets:  # which mechanisms the open slots concentrate in
                        tot, mis = Counter(), Counter()
                        for n in pool_t:
                            for fv in w.sig(n):
                                tot[fv] += 1
                                mis[fv] += n not in have
                        base = len(missing) / len(pool_t)
                        skew = sorted(({"facet": f, "value": v, "missing": mis[(f, v)], "total": tot[(f, v)]}
                                       for (f, v) in tot if tot[(f, v)] >= 2 and mis[(f, v)] / tot[(f, v)] >= min(1.0, 2 * base)),
                                      key=lambda x: (-x["missing"] / x["total"], -x["total"]))[:8]
                    slots.append({"pattern": f"{ts} -{r}-> {to}", "side": side, "coverage": round(cov, 2), "skew": skew,
                                  "missing_count": len(missing), "rule": f"{typ} {word} `{r}` edge",
                                  "missing": [{"node": w.lab(n), "cluster": w.cluster[n]} for n in missing[:60]]})
        out["patterns"], out["holes"], out["open_slots"] = census[:40], holes[:top * 2], slots
    # facet matrix: empty cells and endemic values
    if use_facets:
        empties, endemic, matrix = [], [], {}
        for f in sorted({f for n in labelled for f in w.labels[n]}):
            cell = defaultdict(Counter)
            for n in labelled:
                for v in w.labels[n].get(f, ()):
                    cell[w.cluster[n]][v] += 1
            vals = Counter(v for c in cell for v in cell[c])
            cl = [c for c in order if c in cell]
            matrix[f] = {c: dict(cell[c]) for c in cl}
            for v, _ in vals.most_common():
                present = [c for c in cl if cell[c][v]]
                if len(cl) >= 3 and len(present) / len(cl) >= 0.5:
                    for c in cl:
                        if not cell[c][v]:
                            empties.append({"facet": f, "value": v, "cluster": c, "present_in": f"{len(present)}/{len(cl)}"})
                if len(present) == 1 and len(cl) >= 3:
                    endemic.append({"facet": f, "value": v, "only_in": present[0], "nodes": [
                        w.lab(n) for n in labelled if w.cluster[n] == present[0] and v in w.labels[n].get(f, ())]})
        out["facet_matrix"], out["empty_cells"], out["endemic_values"] = matrix, empties, endemic
        # twins: same type, other cluster, near-identical facet signature; what one has that the other lacks
        transfers = []
        if w.type_attr:
            prof = {n: w.profile(n) for n in labelled}
            for a, b in itertools.combinations(labelled, 2):
                if w.ntype[a] != w.ntype[b] or w.cluster[a] == w.cluster[b]:
                    continue
                sa, sb = w.sig(a), w.sig(b)
                jac = len(sa & sb) / len(sa | sb)
                if jac < 0.6 or len(sa & sb) < 2:
                    continue
                for x, y in ((a, b), (b, a)):
                    for key, nbrs in prof[x].items():
                        if key not in prof[y] and key[2] not in ("",):
                            direction, r, nt = key
                            if w.cluster[nbrs[0]] != w.cluster[x]:
                                continue  # only patterns local to the source cluster transfer
                            transfers.append({"has": w.lab(x), "has_cluster": w.cluster[x], "lacks": w.lab(y),
                                              "lacks_cluster": w.cluster[y], "similarity": round(jac, 2),
                                              "pattern": f"{'-' + r + '-> ' + nt if direction == 'out' else '<-' + r + '- ' + nt}",
                                              "example": [w.lab(m) for m in nbrs[:3]],
                                              "shared": [f"{f}={v}" for f, v in sorted(sa & sb)]})
        out["transfer_candidates"] = sorted(transfers, key=lambda t: (-t["similarity"], t["lacks"]))[:top * 2]
        # families: communities found once the facet layer joins the islands
        F = w.U.copy()
        for n in labelled:
            for f, v in w.sig(n):
                F.add_edge(n, f"__facet__{f}={v}")
        fams = nx.community.louvain_communities(F, seed=7)
        fam_rows = []
        for com in sorted(fams, key=lambda c: -len(c)):
            members = [n for n in com if n in w.nodes]
            spans = Counter(w.cluster[n] for n in members)
            if len(members) >= 3 and len(spans) >= 2:
                fam_rows.append({"size": len(members), "clusters_spanned": len(spans),
                                 "facets": sorted(x.replace("__facet__", "") for x in com if str(x).startswith("__facet__")),
                                 "types": dict(Counter(w.ntype[n] for n in members)),
                                 "members": sorted(w.lab(n) for n in members)[:40]})
        out["families"] = fam_rows[:20]
    return out


def md_table(head, rows):
    if not rows:
        return "_None found._\n"
    s = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    for r in rows:
        s += "| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in r) + " |\n"
    return s


def dtxt(v):
    return "no path" if v is None else str(v)


def audit_md(a: dict, graph_path: str) -> str:
    L = [f"# Topology audit: {Path(graph_path).name}\n"]
    if a["problems"]:
        L.append("## Failures first\n\n" + "\n".join(f"- {p}" for p in a["problems"][:50]) + "\n")
    verdict = ("**ISLANDS.** The clusters share almost no edges. Distance and pattern transfer between clusters are "
               "not computable on these edges alone. "
               + ("A facet layer is present, so pairs are ranked by mechanism." if a["labelled_nodes"] else
                  "Add a facet layer before ideation (see references/facet-layer.md).")) if a["islands"] else \
        "**CONNECTED.** Clusters share edges, so path distance between clusters is meaningful."
    L.append(f"## Verdict\n\n{verdict}\n")
    L.append(md_table(["Measure", "Value"], [
        ["Nodes (hub nodes set aside)", f"{a['nodes']} ({a['hub_nodes']})"], ["Edges", a["edges"]],
        ["Clusters", f"{len(a['clusters'])}, from {a['cluster_source']}"], ["Cross-cluster edges", a["cross_cluster_edges"]],
        ["Connected components", a["components"]], ["Node type attribute", a["type_attr"] or "none found"],
        ["Nodes with facet labels", a["labelled_nodes"]],
        ["Candidate pairs", ", ".join(f"{k} {v}" for k, v in a["pair_counts"].items())]]))
    L.append("\n## Clusters\n\n" + md_table(["Cluster", "Nodes", "Internal edges", "Cross edges", "Cohesion", "Top nodes"], [
        [c["name"], c["nodes"], c["internal_edges"], c["cross_edges"], c["cohesion"], ", ".join(c["top"])] for c in a["clusters"][:40]]))
    L.append("\n## Bridges (nodes that touch two or more clusters)\n\n" + md_table(
        ["Node", "Home cluster", "Clusters touched", "Degree"], [[b["node"], b["cluster"], b["touches"], b["degree"]] for b in a["bridges"]]))
    if a["distant_pairs"]:
        L.append("\n## Distant pairs (different clusters, no direct edge)\n\nInput for cross-cluster aggregation.\n\n" + md_table(
            ["A", "Cluster", "B", "Cluster", "Distance"],
            [[p["a"], p["cluster_a"], p["b"], p["cluster_b"], dtxt(p["distance"])] for p in a["distant_pairs"]]))
    if a["labelled_nodes"]:
        L.append("\n## Collisions (different clusters, no shared facet, rare mechanisms first)\n\nInput for cross-cluster aggregation.\n\n" + md_table(
            ["A", "Type", "Cluster", "B", "Type", "Cluster", "Distance"],
            [[p["a"], p["type_a"], p["cluster_a"], p["b"], p["type_b"], p["cluster_b"], dtxt(p["distance"])] for p in a["collisions"]]))
        L.append("\n## Analogies (same type, different clusters, shared mechanism)\n\nInput for structural isomorphism.\n\n" + md_table(
            ["A", "Cluster", "B", "Cluster", "Shared facets"],
            [[p["a"], p["cluster_a"], p["b"], p["cluster_b"], ", ".join(p["shared"])] for p in a["analogies"]]))
    L.append("\n## Oppositions\n\nInput for contradiction triangulation. Most shared facets first: same on one axis, opposite on another.\n\n" + md_table(
        ["A", "Cluster", "B", "Cluster", "Opposed on", "Shared"],
        [[p["a"], p["cluster_a"], p["b"], p["cluster_b"], "; ".join(p["opposes"]), ", ".join(p.get("shared", []))] for p in a["oppositions"]]))
    if "patterns" in a:
        L.append("\n## Typed patterns\n\n" + md_table(["Pattern", "Instances", "Clusters with it"],
                                                    [[p["pattern"], p["total"], p["clusters"]] for p in a["patterns"]]))
        L.append("\n### Holes (a cluster lacks a pattern most clusters have)\n\n" + md_table(
            ["Cluster", "Missing pattern", "Present in"], [[h["cluster"], h["pattern"], h["present_in"]] for h in a["holes"]]))
        L.append("\n### Open slots (most nodes of a type have this edge; these do not)\n\nEach one is a surprising fact to explain.\n\n")
        for s in a["open_slots"]:
            L.append(f"- **{s['rule']}** in pattern `{s['pattern']}`: coverage {s['coverage']}, {s['missing_count']} missing: "
                     + "; ".join(f"{m['node']} ({m['cluster']})" for m in s["missing"])
                     + (". **Concentrated in:** " + ", ".join(f"{k['facet']}={k['value']} {k['missing']}/{k['total']}" for k in s["skew"])
                        if s.get("skew") else "") + "\n")
        if not a["open_slots"]:
            L.append("_None found._\n")
    if "empty_cells" in a:
        by = defaultdict(list)
        for e in a["empty_cells"]:
            by[(e["facet"], e["value"], e["present_in"])].append(e["cluster"])
        L.append("\n## Empty cells (a mechanism most clusters have; these clusters do not)\n\n" + md_table(
            ["Facet", "Value", "Present in", "Absent from"], [[f, v, p, "; ".join(cs)] for (f, v, p), cs in sorted(by.items())]))
        L.append("\n## Endemic values (a mechanism only one cluster has)\n\nCandidates to carry into other clusters.\n\n" + md_table(
            ["Facet", "Value", "Only in", "Nodes"], [[e["facet"], e["value"], e["only_in"], ", ".join(e["nodes"])] for e in a["endemic_values"]]))
        L.append("\n## Transfer candidates (near twins; one has a pattern the other lacks)\n\n" + md_table(
            ["Has it", "Cluster", "Pattern", "Example", "Twin that lacks it", "Cluster", "Similarity"],
            [[t["has"], t["has_cluster"], t["pattern"], ", ".join(t["example"]), t["lacks"], t["lacks_cluster"], t["similarity"]]
             for t in a.get("transfer_candidates", [])]))
        L.append("\n## Families (communities once the facet layer joins the clusters)\n\n" + md_table(
            ["Size", "Clusters spanned", "Facet values", "Types", "Members"],
            [[f["size"], f["clusters_spanned"], ", ".join(f["facets"]), ", ".join(f"{k} {v}" for k, v in f["types"].items()),
              ", ".join(f["members"])] for f in a.get("families", [])]))
    return "\n".join(L)


# ----------------------------------------------------------------------------- judge (Layer 5)
def idea_hash(it: dict) -> str:
    core = {k: it.get(k) for k in ("q_next", "emergent", "mechanics", "trace")}
    return hashlib.sha1(json.dumps(core, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:12]


def judgments_path(ideas_path: Path) -> Path:
    return ideas_path.with_name(ideas_path.stem + ".judgments.json")


SOLVE_PROMPT = """You are given one self-contained problem. Solve it from what it states and nothing else.
Answer in at most 90 words: name the concept or mechanism that answers it, then say how it works in two or three steps.
If the problem cannot be answered from what it states, say exactly what is missing.

Problem:
{q}"""

JUDGE_PROMPT = """You are an independent judge of one proposed hypothesis. Be strict. Nobody has told you what verdict to give.

The surprising fact that needs an explanation:
{fact}

The pinned target of the whole run:
- end state: {t0}
- precondition: {t1}
- law: {law}

The proposed hypothesis:
- name: {name}
- what is new in it: {prop}
- how it works: {mech}
- what would prove it wrong: {fals}

Obvious answers that were banned before the run:
{baseline}

A second solver saw only this contracted problem statement:
<<<{q}>>>
and answered:
<<<{blind}>>>

Judge four things. Return JSON only, with these keys:
"explains": true if the surprising fact would be expected were the hypothesis true, else false
"contradiction": null, or one sentence naming a step of the hypothesis that contradicts another step, the law or the surprising fact
"equivalent": true if the second solver's answer lands on the same mechanism as the hypothesis (wording may differ), else false
"cliche": true if the hypothesis is one of the banned obvious answers in other words, or a generic trope of its field, else false
"testable": true if the stated falsifier is an observation someone could make, else false
"why": at most 40 words"""


def verdict_faults(v: dict) -> list:
    """The faults a judge's verdict names. An empty list means the idea passed this judge."""
    bad = []
    if v.get("explains") is not True:
        bad.append("does not explain the surprising fact")
    if v.get("contradiction"):
        bad.append(f"contradiction: {v['contradiction']}")
    if v.get("equivalent") is not True:
        bad.append("a blind solver given only q_next did not reach the same mechanism (answer equivalence lost)")
    if v.get("cliche") is True:
        bad.append("judged a cliche or a banned obvious answer")
    if v.get("testable") is False:
        bad.append("the falsifier is not an observation")
    return bad


def merge_verdict(old: dict | None, new: dict) -> dict:
    """Several judges, one record: an idea is clean only when every judge passes it.
    A verdict from another judge on the same state of the idea is kept beside the record, and the worst one is the record."""
    if not old or old.get("hash") != new.get("hash") or old.get("by") == new.get("by"):
        return new                                       # a fresh state, or the same judge again: the new verdict replaces
    others = [o for o in old.get("others") or [] if o.get("by") != new.get("by")]
    old_flat = {k: v for k, v in old.items() if k != "others"}
    keep_old = bool(verdict_faults(old.get("verdict") or {})) or not verdict_faults(new.get("verdict") or {})
    rec, other = (old_flat, new) if keep_old else (new, old_flat)
    return {**rec, "others": others + [other]}


def run_judge(args) -> int:
    ip = Path(args.ideas)
    doc = read_struct(ip)
    ideas, tgt = doc.get("ideas") or [], doc.get("target") or {}
    if args.emit_solve:
        rows = [{"id": f"{it['id']}@{idea_hash(it)}", "prompt": SOLVE_PROMPT.format(q=it.get("q_next", ""))} for it in ideas]
        Path(args.emit_solve).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(f"judge: wrote {len(rows)} blind-solve packets to {args.emit_solve}. Give each prompt to a model that has not seen this run.")
        return 0

    def rows_of(path):
        out = {}
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            body = r.get("json")
            if body is None:
                body = next((r[k] for k in ("content", "answer", "output", "response", "text") if r.get(k)), None)
            if isinstance(body, str):
                m = re.search(r"\{.*\}", body, re.S)
                try:
                    body = json.loads(m.group(0)) if m else body
                except json.JSONDecodeError:
                    pass
            out[str(r.get("id"))] = body
        return out

    if args.emit_judge:
        if not args.answers:
            sys.exit("--emit-judge needs --answers: the blind solver's output file")
        ans = rows_of(args.answers)
        rows, missing = [], []
        for it in ideas:
            key = f"{it['id']}@{idea_hash(it)}"
            blind = ans.get(key)
            if blind is None:
                missing.append(key)
                continue
            blind = blind if isinstance(blind, str) else json.dumps(blind, ensure_ascii=False)
            em = it.get("emergent") or {}
            rows.append({"id": key, "prompt": JUDGE_PROMPT.format(
                fact=it.get("surprising_fact", ""), t0=tgt.get("t0", ""), t1=tgt.get("t_minus_1", ""), law=tgt.get("law", ""),
                name=em.get("name", ""), prop=em.get("property", ""),
                mech=" ".join(f"({i}) {m}" for i, m in enumerate(it.get("mechanics") or [], 1)), fals=it.get("falsifier", ""),
                baseline="\n".join(f"- {b}" for b in doc.get("baseline") or []), q=it.get("q_next", ""), blind=blind.strip())})
        Path(args.emit_judge).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        print(f"judge: wrote {len(rows)} verdict packets to {args.emit_judge}" + (f"; no blind answer for {missing}" if missing else ""))
        return 1 if missing else 0
    if args.ingest:
        if not args.by:
            sys.exit("--ingest needs --by: who judged (a model id, a person). The author's own context is not a judge.")
        verdicts = rows_of(args.ingest)
        answers = rows_of(args.answers) if args.answers else {}
        jp = judgments_path(ip)
        store = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
        n = 0
        for key, v in verdicts.items():
            iid, _, h = key.partition("@")
            if not isinstance(v, dict):
                print(f"judge: verdict for {key} is not JSON; skipped")
                continue
            blind = answers.get(key)
            store[iid] = merge_verdict(store.get(iid), {"hash": h, "by": args.by, "verdict": v,
                          "blind_answer": blind if isinstance(blind, str) or blind is None else json.dumps(blind, ensure_ascii=False)})
            n += 1
        jp.write_text(json.dumps(store, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"judge: stored {n} verdicts by {args.by} in {jp}")
        return 0
    sys.exit("judge: give --emit-solve, --emit-judge or --ingest")


# ----------------------------------------------------------------------------- check
REQ_IDEA = ("id", "operator", "title", "logline", "surprising_fact", "trace", "emergent", "mechanics",
            "non_obviousness", "falsifier", "provenance", "q_next")


def check(w: World, doc: dict, min_ideas: int = 3, judgments: dict | None = None, require_judge: bool = False) -> list[dict]:
    res: list[dict] = []

    def add(code, idea, level, msg):
        res.append({"check": code, "idea": idea, "level": level, "msg": msg})

    run = doc.get("run") or {}
    tgt = doc.get("target") or {}
    for k in ("t0", "t_minus_1", "law"):
        if not str(tgt.get(k, "")).strip():
            add("K1", "-", "fail", f"target.{k} is empty: pin the target state before generating")
    baseline = [str(b) for b in (doc.get("baseline") or [])]
    if len(baseline) < 5:
        add("K1", "-", "fail", f"baseline lists {len(baseline)} obvious answers; write at least 5 before generating")
    branches = doc.get("branches") or []
    lenses = {norm(b.get("lens", "")) for b in branches if b.get("lens")}
    if len(branches) < 4:
        add("K1", "-", "fail", f"{len(branches)} branches recorded; the method needs at least 4")
    if len(lenses) < min(4, max(len(branches), 4)) - 1:
        add("K1", "-", "fail", f"branches use {len(lenses)} distinct lenses; at least 3 are needed")
    for b in branches:
        st = b.get("status")
        if st not in ("kept", "merged", "killed"):
            add("K1", str(b.get("id")), "fail", "branch status must be kept, merged or killed")
        if st == "killed" and not str(b.get("kill_reason", "")).strip():
            add("K1", str(b.get("id")), "fail", "a killed branch needs kill_reason")
    if any(r["level"] == "fail" for r in res):
        pass
    else:
        for b in branches:
            if len(str(b.get("claim", "")).split()) > 45:
                add("K1", str(b.get("id")), "warn", "branch claim is over 45 words: keep scratch work in shorthand")
            if b.get("status") in ("kept", "merged") and not str(b.get("predicts", "")).strip():
                add("K1", str(b.get("id")), "warn", "branch has no `predicts`: say what else must hold if it is true")
    if not any(r["level"] == "fail" for r in res):
        add("K1", "-", "pass", f"target pinned; baseline {len(baseline)}; {len(branches)} branches over {len(lenses)} lenses")

    ideas = doc.get("ideas") or []
    names = Counter()
    ops = Counter()
    for it in ideas:
        iid = str(it.get("id", "?"))
        before = len(res)
        miss = [k for k in REQ_IDEA if it.get(k) in (None, "", [], {})]
        if miss:
            add("K2", iid, "fail", "missing fields: " + ", ".join(miss))
        op = it.get("operator")
        if op not in OPERATORS:
            add("K2", iid, "fail", f"operator `{op}` is not one of {', '.join(OPERATORS)}")
        ops[op] += 1
        if it.get("provenance") != "inferred":
            add("K2", iid, "fail", "provenance must be `inferred`: an idea is a hypothesis, not a fact of the graph")
        mech = it.get("mechanics") or []
        if not isinstance(mech, list) or len(mech) < 3:
            add("K2", iid, "fail", "mechanics needs at least 3 ordered steps")
        tr = it.get("trace") or {}
        em = it.get("emergent") or {}
        ename = str(em.get("name", "")).strip()
        if not str(em.get("property", "")).strip():
            add("K2", iid, "fail", "emergent.property is empty: state what exists only in the combination")

        def need(refs, what):
            ids = []
            for r in refs:
                n = w.resolve(r)
                if n is None:
                    add("K3", iid, "fail", f"{what} `{r}` is not a node of the graph (or the label is ambiguous)")
                ids.append(n)
            return ids

        if op == "aggregation":
            ids = need(tr.get("inputs") or [], "input")
            if not 2 <= len(ids) <= 4:
                add("K4", iid, "fail", f"aggregation takes 2 to 4 inputs, got {len(ids)}")
            if all(ids) and len(ids) >= 2:
                cl = {w.cluster[n] for n in ids}
                if len(cl) < 2:
                    add("K4", iid, "fail", f"all inputs sit in one cluster ({cl.pop()}): this is not a cross-cluster move")
                for a, b in itertools.combinations(ids, 2):
                    if w.adjacent(a, b):
                        add("K4", iid, "fail", f"`{w.lab(a)}` and `{w.lab(b)}` share a direct edge: a one-hop walk, not a collision")
                if len(res) == before:
                    ds = ", ".join(f"{w.lab(a)}~{w.lab(b)}: {dtxt(w.dist(a, b))}" for a, b in itertools.combinations(ids, 2))
                    add("K4", iid, "pass", f"{len(cl)} clusters; no direct edge; distances {ds}")
        elif op == "triangulation":
            ids = need(tr.get("poles") or [], "pole")
            if len(ids) != 2:
                add("K4", iid, "fail", f"triangulation takes exactly 2 poles, got {len(ids)}")
            if not str(tr.get("loop_return", "")).strip():
                add("K4", iid, "fail", "trace.loop_return is empty: name what the last step feeds back into the first")
            if len(ids) == 2 and all(ids):
                a, b = ids
                ev = [f"{f}: {x} vs {y}" for f, x, y in w.opposing(a, b)]
                ev += [f"edge {r}" for (s, t), rs in w.rel.items() if {s, t} == {a, b} for r in rs
                       if norm(r).replace(" ", "_") in OPPOSE_REL]
                if ev:
                    add("K4", iid, "pass", "opposition found in the graph: " + "; ".join(ev))
                elif str(tr.get("opposition", "")).strip():
                    add("K4", iid, "warn", "the graph does not mark these poles as opposed; the opposition is the author's claim")
                else:
                    add("K4", iid, "fail", "no opposition in the graph and trace.opposition is empty")
        elif op == "isomorphism":
            src = tr.get("source_pattern") or []
            mp = {str(k): str(v) for k, v in (tr.get("mapping") or {}).items()}
            if not src:
                add("K4", iid, "fail", "isomorphism needs trace.source_pattern: edges that exist in the graph")
            s_nodes, ok = set(), True
            for e in src:
                if len(e) != 3:
                    add("K4", iid, "fail", f"source_pattern entry {e} is not [subject, relation, object]")
                    ok = False
                    continue
                s, r, o = need([e[0]], "pattern node")[0], e[1], need([e[2]], "pattern node")[0]
                if s is None or o is None:
                    ok = False
                    continue
                s_nodes |= {s, o}
                if not w.has_rel(s, r, o):
                    add("K4", iid, "fail", f"source edge `{w.lab(s)} -{r}-> {w.lab(o)}` does not exist in the graph")
                    ok = False
            mres = {}
            for k, v in mp.items():
                ks = w.resolve(k)
                if ks is None:
                    add("K3", iid, "fail", f"mapping key `{k}` is not a node of the graph")
                    ok = False
                    continue
                if v.upper().startswith("NEW:"):
                    mres[ks] = None
                else:
                    vs = w.resolve(v)
                    if vs is None:
                        add("K3", iid, "fail", f"mapping target `{v}` is not a node; write `NEW: name` for a node that does not exist yet")
                        ok = False
                    mres[ks] = vs
            if ok and src:
                if s_nodes - set(mres):
                    add("K4", iid, "fail", "mapping leaves pattern nodes unmapped: " + ", ".join(w.lab(n) for n in s_nodes - set(mres)))
                real = [v for v in mres.values() if v]
                if len(real) != len(set(real)):
                    add("K4", iid, "fail", "mapping sends two pattern nodes to one target")
                if any(k == v for k, v in mres.items()):
                    add("K4", iid, "fail", "mapping keeps a node fixed: map the pattern onto a different node set")
                if not real:
                    add("K4", iid, "fail", "mapping has no existing target node: anchor the pattern on at least one real node")
                gaps = 0
                for e in src:
                    s, r, o = w.resolve(e[0]), e[1], w.resolve(e[2])
                    ms, mo = mres.get(s), mres.get(o)
                    if ms is None or mo is None or not w.has_rel(ms, r, mo):
                        gaps += 1
                if gaps == 0:
                    add("K4", iid, "fail", "every mapped edge already exists: the mapping finds nothing unstated")
                if len(res) == before:
                    sc = {w.cluster[n] for n in s_nodes}
                    tc = {w.cluster[n] for n in real}
                    add("K4", iid, "pass" if not (sc & tc) else "warn",
                        f"{len(src)} source edges exist; {gaps} mapped edges are missing (the gap); "
                        + ("source and target clusters differ" if not (sc & tc) else "source and target share a cluster"))
        # K5 novelty
        nn = norm(ename)
        if ename:
            names[nn] += 1
            if nn in w.by_norm:
                add("K5", iid, "fail", f"emergent name `{ename}` is already a node of the graph")
            else:
                toks = set(nn.split())
                near = [v["label"] for v in w.nodes.values()
                        if toks and len(toks & set(norm(v["label"]).split())) / len(toks | set(norm(v["label"]).split())) >= 0.75]
                if near:
                    add("K5", iid, "warn", f"emergent name `{ename}` is close to existing node(s): {', '.join(near[:3])}")
            hit = [b for b in baseline if norm(b) and (norm(b) == nn or norm(b) in norm(it.get('title', '')) or nn in norm(b))]
            if hit:
                add("K5", iid, "fail", f"matches the baseline of obvious answers: {hit[0]}")
        # K6 contraction
        q = str(it.get("q_next", ""))
        words = len(q.split())
        m = SCRATCH.search(q)
        if m:
            add("K6", iid, "fail", f"q_next points at scratch work (`{m.group(0)}`): it must stand alone")
        if q and not 15 <= words <= 160:
            add("K6", iid, "fail", f"q_next has {words} words; keep it between 15 and 160")
        # K8 logline
        if len(re.findall(r"[.!?](\s|$)", str(it.get("logline", "")).strip())) > 1:
            add("K8", iid, "warn", "logline is more than one sentence")
        # K1 branch references
        bids = {str(b.get("id")) for b in branches}
        for b in it.get("from_branches") or []:
            if str(b) not in bids:
                add("K1", iid, "fail", f"from_branches names `{b}`, which is not a recorded branch")
        # K9 judge
        j = (judgments or {}).get(iid)
        if not j:
            add("K9", iid, "fail" if require_judge else "warn", "not judged: no independent verdict on record for this idea")
        elif j.get("hash") != idea_hash(it):
            add("K9", iid, "fail" if require_judge else "warn", "the verdict on record is stale: the idea changed after it was judged")
        else:
            bad = verdict_faults(j.get("verdict") or {})
            if bad:
                add("K9", iid, "fail", f"judge ({j.get('by')}): " + "; ".join(bad) + ". Re-roll or drop the idea.")
            else:
                self_judged = re.search(r"\b(self|author|same (context|session))\b", str(j.get("by", "")), re.I)
                add("K9", iid, "warn" if self_judged else "pass",
                    f"judge ({j.get('by')}): explains, consistent, equivalent, not a cliche"
                    + ("; judged by the author's own context, which is weak evidence" if self_judged else ""))
        if not any(r["level"] == "fail" for r in res[before:]):
            add("OK", iid, "pass", f"{op}: `{ename}`")
    for nn, c in names.items():
        if c > 1:
            add("K5", "-", "fail", f"two ideas share the emergent name `{nn}`")
    if len(ideas) < min_ideas:
        add("K7", "-", "fail", f"{len(ideas)} ideas; at least {min_ideas} are needed")
    for op in OPERATORS:
        if not ops[op]:
            add("K7", "-", "fail", f"no idea uses the {op} operator")
    for p in w.problems:
        add("K0", "-", "fail", p)
    return res


def run_check(args) -> int:
    ip = Path(args.ideas)
    doc = read_struct(ip)
    run = doc.get("run") or {}
    base = ip.parent

    def rel(p):
        return None if not p else (str(p) if Path(p).is_absolute() else str(base / p))

    w = make_world(args, rel(getattr(args, "graph", None) or run.get("graph")), getattr(args, "facets", None) or rel(run.get("facets")),
                   getattr(args, "cluster_by", None) or run.get("cluster_by"), getattr(args, "type_attr", None) or run.get("type_attr"))
    jp = judgments_path(ip)
    judgments = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
    res = check(w, doc, getattr(args, "min_ideas", 3), judgments, getattr(args, "require_judge", False))
    args._judgments = judgments
    fails = [r for r in res if r["level"] == "fail"]
    for r in res:
        if r["level"] != "pass" or getattr(args, "verbose", False):
            print(f"[{r['level'].upper():4}] {r['check']} {r['idea']}: {r['msg']}")
    n_ok = sum(1 for r in res if r["check"] == "OK")
    print(f"check: {len(doc.get('ideas') or [])} ideas, {n_ok} clean, {len(fails)} failures, "
          f"{sum(1 for r in res if r['level'] == 'warn')} warnings")
    if fails:
        print("STOPPED: fix the ideas or drop them. Do not edit the checker to pass.")
    args._world, args._doc, args._res = w, doc, res
    return 1 if fails else 0


# ----------------------------------------------------------------------------- report
def mm(s):
    return re.sub(r'["\[\]{}()|<>]', " ", str(s)).strip()


def trace_block(w: World, it: dict) -> tuple[str, str]:
    tr, op, em = it.get("trace") or {}, it.get("operator"), mm((it.get("emergent") or {}).get("name", "?"))
    L = ["```mermaid", "flowchart LR"]

    def nid(i):
        return f"n{i}"

    if op == "aggregation":
        refs = tr.get("inputs") or []
        line = " + ".join(f"[{w.lab(w.resolve(r) or r)}]" for r in refs) + f" → [{em}]"
        for i, r in enumerate(refs):
            n = w.resolve(r)
            L.append(f'  {nid(i)}["{mm(w.lab(n or r))}<br/><i>{mm(w.cluster.get(n, "?"))}</i>"] --> E')
        L.append(f'  E(["{em}"])')
    elif op == "triangulation":
        a, b = (list(tr.get("poles") or []) + ["?", "?"])[:2]
        la, lb = w.lab(w.resolve(a) or a), w.lab(w.resolve(b) or b)
        line = f"[{la}] ⟂ [{lb}] → bridge [{em}]"
        L += [f'  A["{mm(la)}"] <-. opposes .-> B["{mm(lb)}"]', f'  A --> E(["{em}"])', "  B --> E",
              f'  E -. "{mm(tr.get("loop_return", "loop"))[:60]}" .-> A']
    else:
        mp = {str(k): str(v) for k, v in (tr.get("mapping") or {}).items()}
        ids = {}

        def node(ref, side):
            key = (side, ref)
            if key not in ids:
                ids[key] = f"{side}{len(ids)}"
                txt = ref.split(":", 1)[1].strip() if ref.upper().startswith("NEW:") else w.lab(w.resolve(ref) or ref)
                shape = f'(["{mm(txt)}"])' if ref.upper().startswith("NEW:") else f'["{mm(txt)}"]'
                L.append(f"  {ids[key]}{shape}")
            return ids[key]

        parts = []
        for s, r, o in (tr.get("source_pattern") or []):
            L.append(f'  {node(str(s), "s")} -- "{mm(r)}" --> {node(str(o), "s")}')
            ms, mo = mp.get(str(s), "?"), mp.get(str(o), "?")
            L.append(f'  {node(ms, "t")} -. "{mm(r)}" .-> {node(mo, "t")}')
            parts.append(f"[{s}] -{r}-> [{o}]  ⇒  [{ms}] -{r}-> [{mo}]")
        line = "; ".join(parts) + f" → [{em}]"
    L.append("```")
    return line, "\n".join(L)


def run_report(args) -> int:
    code = run_check(args)
    w, doc, res = args._world, args._doc, args._res
    ideas, tgt = doc.get("ideas") or [], doc.get("target") or {}
    run = doc.get("run") or {}
    fails = [r for r in res if r["level"] == "fail"]
    warns = [r for r in res if r["level"] == "warn"]
    L = [f"# {run.get('title') or 'Abductive ideation report'}\n"]
    L.append(f"**Result:** {len(ideas)} ideas; {sum(1 for r in res if r['check'] == 'OK')} pass every trace check; "
             f"{len(fails)} failures; {len(warns)} warnings. Every idea is a hypothesis (provenance `inferred`), not a fact of the graph.\n")
    if run.get("goal"):
        L.append(f"**Goal:** {run['goal']}\n")
    if fails or warns:
        L.append("## Failures and warnings first\n\n" + md_table(["Level", "Check", "Idea", "What"],
                                                                 [[r["level"], r["check"], r["idea"], r["msg"]] for r in fails + warns]))
    for n in doc.get("not_done") or []:
        L.append(f"- NOT DONE: {n}")
    L.append("\n## Ideas at a glance\n\n" + md_table(["Id", "Operator", "Title", "Emergent concept", "Logline"], [
        [i.get("id"), i.get("operator"), i.get("title"), (i.get("emergent") or {}).get("name"), i.get("logline")] for i in ideas]))
    L.append("\n## The pinned target\n\n" + md_table(["Step", "Statement"], [
        ["T0, the target state", tgt.get("t0", "")], ["T-1, the precondition", tgt.get("t_minus_1", "")],
        ["The system law", tgt.get("law", "")]]))
    if doc.get("baseline"):
        L.append("\n## Obvious answers, written first and then banned\n\n" + "\n".join(f"- {b}" for b in doc["baseline"]) + "\n")
    if doc.get("branches"):
        L.append("\n## Branches (generated before any scoring)\n\n" + md_table(["Id", "Lens", "Claim", "Status", "Why"], [
            [b.get("id"), b.get("lens"), b.get("claim"), b.get("status"), b.get("kill_reason") or b.get("note") or ""] for b in doc["branches"]]))
    L.append("\n## Pitches\n")
    for it in ideas:
        iid = it.get("id")
        line, diagram = trace_block(w, it)
        em = it.get("emergent") or {}
        L.append(f"\n### {iid}. {it.get('title')}\n\n> {it.get('logline')}\n")
        tr_ = it.get("trace") or {}
        volume = len(tr_.get("inputs") or tr_.get("poles") or {x for e in tr_.get("source_pattern") or [] for x in (e[0], e[2])}) \
            + len(it.get("from_branches") or [])
        L.append(f"**Operator:** {it.get('operator')}. **Emergent concept:** {em.get('name')}"
                 + (f" ({em.get('kind')})" if em.get("kind") else "") + f". **Thought volume:** {volume}"
                 + (f" (graph nodes plus branches {', '.join(map(str, it['from_branches']))})" if it.get("from_branches") else "") + ".\n")
        L.append(f"**Surprising fact it explains:** {it.get('surprising_fact')}\n")
        L.append(f"**Graph derivation trace:** {line}\n\n{diagram}\n")
        L.append(f"**What exists only in the combination:** {em.get('property')}\n")
        L.append("**Operational mechanics:**\n\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(it.get("mechanics") or [], 1)) + "\n")
        if (it.get("trace") or {}).get("loop_return"):
            L.append(f"**Loop closes:** {it['trace']['loop_return']}\n")
        for k, title in (("fills", "What it adds to the graph"), ("differs_from", "How it differs from its nearest neighbours")):
            v = it.get(k)
            if isinstance(v, list) and v:
                L.append(f"**{title}:**\n\n" + "\n".join(
                    "- " + (", ".join(f"{a}: {b}" for a, b in x.items()) if isinstance(x, dict) else str(x)) for x in v) + "\n")
            elif v:
                L.append(f"**{title}:** {v}\n")
        L.append(f"**Why a linear walk misses it:** {it.get('non_obviousness')}\n")
        L.append(f"**What would prove it wrong:** {it.get('falsifier')}\n")
        if it.get("score"):
            L.append("**Score:** " + ", ".join(f"{k} {v}" for k, v in it["score"].items()) + "\n")
        L.append(f"**Atomic state (Q_next):** {it.get('q_next')}\n")
        j = (args._judgments or {}).get(str(iid)) or {}
        if j.get("blind_answer"):
            L.append(f"**What a blind solver made of Q_next** ({j.get('by')}): {str(j['blind_answer']).strip()}\n")
        for o in j.get("others") or []:
            of = verdict_faults(o.get("verdict") or {})
            L.append(f"**Another judge** ({o.get('by')}): " + ("passed it." if not of else "; ".join(of) + ".") + "\n")
        L.append("**Verification checklist:**\n\n" + md_table(["Check", "Result", "Detail"], [
            [r["check"], r["level"], r["msg"]] for r in res if r["idea"] == str(iid) and r["check"] != "OK"]))
    if doc.get("findings"):
        L.append("\n## Findings\n\nA finding is a fact about the source that the run exposed. It is not a new concept. "
                 "Most findings are what was left of an idea that failed the judge.\n")
        for f in doc["findings"]:
            L.append(f"### {f.get('id')}. {f.get('title')}\n\n{f.get('claim', '')}\n\n**Standing:** {f.get('status', '')}\n")
            for k, v in f.items():
                if k in ("id", "title", "claim", "status") or v in (None, "", []):
                    continue
                if isinstance(v, list):
                    L.append(f"**{k.replace('_', ' ').capitalize()}:**\n\n" + "\n".join(
                        "- " + ("; ".join(f"{a}: {b}" for a, b in x.items()) if isinstance(x, dict) else str(x)) for x in v) + "\n")
                else:
                    L.append(f"**{k.replace('_', ' ').capitalize()}:** {v}\n")
    if doc.get("rejected"):
        L.append("\n## Rejected ideas (kept on file)\n\n" + md_table(["Id", "Title", "Operator", "Why rejected"], [
            [r.get("id"), r.get("title"), r.get("operator"), r.get("reason")] for r in doc["rejected"]]))
    L.append("\n## How to check this report\n\n1. Run `got.py check` on the ideas file. It must print 0 failures.\n"
             "2. Run `got.py selftest`. It proves the checker rejects broken traces.\n"
             "3. Read each falsifier. An idea with no way to fail is not an abduction.\n")
    out = Path(args.output or Path(args.ideas).with_suffix(".report.md"))
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"report: {out}")
    return code


# ----------------------------------------------------------------------------- selftest
def selftest() -> int:
    import copy
    g = {"directed": True, "nodes": [], "links": []}
    spec = {"kitchen": [("Dough", "Material"), ("Yeast", "Agent"), ("Oven", "Process")],
            "forge": [("Ore", "Material"), ("Flux", "Agent"), ("Furnace", "Process")],
            "garden": [("Soil", "Material"), ("Compost", "Agent")]}
    for c, items in spec.items():
        for name, t in items:
            g["nodes"].append({"id": name.lower(), "label": name, "type": t, "domain": c})
    for s, r, o in [("yeast", "transforms", "dough"), ("oven", "fixes", "dough"), ("flux", "transforms", "ore"),
                    ("furnace", "fixes", "ore"), ("compost", "transforms", "soil")]:
        g["links"].append({"source": s, "target": o, "relation": r})
    facets = {"facets": {"pace": {"values": ["fast", "slow"], "opposes": [["fast", "slow"]]}},
              "labels": {"yeast": {"pace": "slow"}, "flux": {"pace": "fast"}, "compost": {"pace": "slow"}}}
    good = {
        "run": {"graph": "g.json", "facets": "f.json", "cluster_by": "domain", "goal": "selftest"},
        "target": {"t0": "x", "t_minus_1": "y", "law": "z"},
        "baseline": ["bread oven", "hot forge", "rich soil", "more yeast", "more heat"],
        "branches": [{"id": c, "lens": l, "claim": "c", "status": "kept"} for c, l in zip("ABCD", ["law", "trade", "ecology", "music"])],
        "ideas": [
            {"id": "I1", "operator": "aggregation", "title": "Leavened metal", "logline": "A metal that rises before it sets.",
             "surprising_fact": "s", "trace": {"inputs": ["Yeast", "Ore"]}, "emergent": {"name": "Foam Ingot", "property": "p"},
             "mechanics": ["a", "b", "c"], "non_obviousness": "n", "falsifier": "f", "provenance": "inferred",
             "q_next": "Given a slow agent from one craft and a raw material from another, what must hold for the agent to change it at all?"},
            {"id": "I2", "operator": "triangulation", "title": "Patient flash", "logline": "Speed that waits.",
             "surprising_fact": "s", "trace": {"poles": ["Yeast", "Flux"], "loop_return": "the result feeds the start"},
             "emergent": {"name": "Staged Catalyst", "property": "p"}, "mechanics": ["a", "b", "c"], "non_obviousness": "n",
             "falsifier": "f", "provenance": "inferred",
             "q_next": "Given one slow agent and one fast agent that never meet, what single process lets the fast one start what the slow one finishes?"},
            {"id": "I3", "operator": "isomorphism", "title": "The missing kiln", "logline": "The garden has no fire and needs one.",
             "surprising_fact": "s", "trace": {"source_pattern": [["Oven", "fixes", "Dough"]], "mapping": {"Oven": "NEW: Soil Kiln", "Dough": "Soil"}},
             "emergent": {"name": "Soil Kiln", "property": "p"}, "mechanics": ["a", "b", "c"], "non_obviousness": "n",
             "falsifier": "f", "provenance": "inferred",
             "q_next": "Two crafts each have a process that fixes their material; the third craft has a material and an agent but no fixing process: what is it?"}]}

    def mut(fn):
        d = copy.deepcopy(good)
        fn(d)
        return d

    cases = [
        ("valid file passes", good, False),
        ("unknown node", mut(lambda d: d["ideas"][0]["trace"].update(inputs=["Yeast", "Unobtainium"])), True),
        ("aggregation over a direct edge", mut(lambda d: d["ideas"][0]["trace"].update(inputs=["Yeast", "Dough"])), True),
        ("aggregation inside one cluster", mut(lambda d: d["ideas"][0]["trace"].update(inputs=["Yeast", "Oven"])), True),
        ("triangulation with no opposition", mut(lambda d: d["ideas"][1]["trace"].update(poles=["Yeast", "Compost"])), True),
        ("triangulation with no loop", mut(lambda d: d["ideas"][1]["trace"].pop("loop_return")), True),
        ("isomorphism from an edge that does not exist", mut(lambda d: d["ideas"][2]["trace"].update(source_pattern=[["Oven", "fixes", "Ore"]], mapping={"Oven": "NEW: X", "Ore": "Soil"})), True),
        ("isomorphism with no gap", mut(lambda d: d["ideas"][2]["trace"].update(mapping={"Oven": "Furnace", "Dough": "Ore"})), True),
        ("emergent name already in the graph", mut(lambda d: d["ideas"][0]["emergent"].update(name="the Furnace")), True),
        ("idea from the banned baseline", mut(lambda d: d["ideas"][0]["emergent"].update(name="Hot Forge")), True),
        ("q_next points at scratch work", mut(lambda d: d["ideas"][0].update(q_next="Take Hypothesis A and merge it with what Branch C found, as stated above, then answer the open question again please.")), True),
        ("provenance claims a fact", mut(lambda d: d["ideas"][0].update(provenance="explicit")), True),
        ("three branches only", mut(lambda d: d["branches"].pop()), True),
        ("no falsifier", mut(lambda d: d["ideas"][1].update(falsifier="")), True),
        ("an operator is unused", mut(lambda d: d["ideas"].pop()), True),
        ("label outside the closed vocabulary", "facet", True),
        ("branch reference that does not exist", mut(lambda d: d["ideas"][0].update(from_branches=["Z"])), True),
    ]
    ok = 0
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "g.json").write_text(json.dumps(g), encoding="utf-8")
        for name, doc, must_fail in cases:
            f = copy.deepcopy(facets)
            if doc == "facet":
                f["labels"]["yeast"]["pace"] = "glacial"
                doc = good
            (td / "f.json").write_text(json.dumps(f), encoding="utf-8")
            w = World(load_graph(td / "g.json"), td / "f.json", "domain", None, {"facet"})
            failed = any(r["level"] == "fail" for r in check(w, doc))
            good_case = failed == must_fail
            ok += good_case
            print(f"  {'ok  ' if good_case else 'BAD '} {name}: {'rejected' if failed else 'accepted'}")
        (td / "f.json").write_text(json.dumps(facets), encoding="utf-8")
        w = World(load_graph(td / "g.json"), td / "f.json", "domain", None, {"facet"})
        a = audit(w)
        extra = [("audit sees islands", a["islands"] is True),
                 ("audit finds the missing fixing process", any("garden" in h["cluster"] and "fixes" in h["pattern"] for h in a["holes"])),
                 ("audit finds the fast/slow opposition", any({"Yeast", "Flux"} == {p["a"], p["b"]} for p in a["oppositions"]))]
        okv = {"explains": True, "contradiction": None, "equivalent": True, "cliche": False, "testable": True}
        J = lambda v, it=good["ideas"][0], h=None: {it["id"]: {"hash": h or idea_hash(it), "by": "other-model", "verdict": v}}
        fails_on = lambda j, req=False: any(r["level"] == "fail" and r["check"] == "K9" for r in check(w, good, 3, j, req))
        extra += [("a clean verdict passes", not fails_on(J(okv))),
                  ("judge says it does not explain the fact", fails_on(J({**okv, "explains": False}))),
                  ("judge finds a contradiction", fails_on(J({**okv, "contradiction": "step 2 undoes step 1"}))),
                  ("blind solver did not reach the same answer", fails_on(J({**okv, "equivalent": False}))),
                  ("judge calls it a cliche", fails_on(J({**okv, "cliche": True}))),
                  ("verdict is stale after the idea changed", fails_on(J(okv, h="000000000000"), True)),
                  ("missing verdict fails when a judge is required", fails_on({}, True)),
                  ("missing verdict only warns by default", not fails_on({})),
                  ("a second judge's failure replaces a pass on record", fails_on({good["ideas"][0]["id"]: merge_verdict(
                      J(okv)[good["ideas"][0]["id"]], {**J({**okv, "cliche": True})[good["ideas"][0]["id"]], "by": "strict-model"})})),
                  ("a second judge's pass does not erase a failure", fails_on({good["ideas"][0]["id"]: merge_verdict(
                      J({**okv, "explains": False})[good["ideas"][0]["id"]], {**J(okv)[good["ideas"][0]["id"]], "by": "lenient-model"})})),
                  ("the other judge's verdict is kept beside the record", len(merge_verdict(
                      J(okv)[good["ideas"][0]["id"]], {**J(okv)[good["ideas"][0]["id"]], "by": "second-model"}).get("others", [])) == 1)]
        (td / "t.csv").write_text("subject,predicate,object\nA,causes,B\nB,blocks,C\n", encoding="utf-8")
        (td / "t.mmd").write_text("flowchart LR\n  A[Alpha] -->|causes| B[Beta]\n  B -- blocks --> C\n", encoding="utf-8")
        extra.append(("CSV triples load", len(load_graph(td / "t.csv").edges) == 2))
        mg = load_graph(td / "t.mmd")
        extra.append(("Mermaid loads with labels and relations", len(mg.edges) == 2 and mg.nodes["A"]["label"] == "Alpha"
                      and {e[2] for e in mg.edges} == {"causes", "blocks"}))
        for name, cond in extra:
            ok += bool(cond)
            print(f"  {'ok  ' if cond else 'BAD '} {name}")
    total = len(cases) + len(extra)
    print(f"selftest: {ok}/{total} ok")
    return 0 if ok == total else 1


# ----------------------------------------------------------------------------- cli
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, graph_positional):
        if graph_positional:
            p.add_argument("graph")
        else:
            p.add_argument("ideas")
            p.add_argument("--graph")
        p.add_argument("--facets", help="YAML or JSON: facet vocabulary and node labels")
        p.add_argument("--cluster-by", help="node attribute that names the cluster (default: `community`, else Louvain)")
        p.add_argument("--type-attr", help="node attribute that names the node type")
        p.add_argument("--hub-types", default="facet", help="node types that are facet hubs, comma separated")

    p = sub.add_parser("audit")
    common(p, True)
    p.add_argument("--out", default=".")
    p.add_argument("--top", type=int, default=25)
    for name in ("check", "report"):
        p = sub.add_parser(name)
        common(p, False)
        p.add_argument("--min-ideas", type=int, default=3)
        p.add_argument("-v", "--verbose", action="store_true")
        p.add_argument("--require-judge", action="store_true", help="fail any idea with no fresh independent verdict")
        if name == "report":
            p.add_argument("-o", "--output")
    p = sub.add_parser("judge")
    p.add_argument("ideas")
    p.add_argument("--emit-solve", help="write blind-solve packets (JSONL of id, prompt)")
    p.add_argument("--emit-judge", help="write verdict packets; needs --answers")
    p.add_argument("--answers", help="JSONL of the blind solver's answers (id plus content, answer or json)")
    p.add_argument("--ingest", help="JSONL of verdicts (id plus json or content)")
    p.add_argument("--by", help="who judged")
    sub.add_parser("selftest")
    args = ap.parse_args(argv)
    if args.cmd == "selftest":
        return selftest()
    if args.cmd == "judge":
        return run_judge(args)
    if args.cmd == "audit":
        w = make_world(args)
        a = audit(w, args.top)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "topology.json").write_text(json.dumps(a, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        (out / "topology.md").write_text(audit_md(a, args.graph), encoding="utf-8")
        print(f"audit: {a['nodes']} nodes, {a['edges']} edges, {len(a['clusters'])} clusters, "
              f"{a['cross_cluster_edges']} cross-cluster edges, {'ISLANDS' if a['islands'] else 'connected'}; "
              f"pairs {a['pair_counts']}; wrote {out / 'topology.md'}")
        if a["problems"]:
            print(f"STOPPED: {len(a['problems'])} vocabulary problems, first: {a['problems'][0]}")
            return 1
        return 0
    return run_check(args) if args.cmd == "check" else run_report(args)


if __name__ == "__main__":
    sys.exit(main())
