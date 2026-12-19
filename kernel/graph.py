"""Optional, source-backed graph queries. SQLite is a rebuildable derivative.

sef-implements: C-query, C-adapters, C-compiler
"""
from __future__ import annotations

from collections import Counter, deque
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile

from kernel.sef import KernelError, git, load_manifest, local_dir, project_path
from kernel import knowledge, observed

PROVIDER = "code-review-graph"
PROVIDER_VERSION = "2.4.0"
HOME = Path(__file__).resolve().parents[1]
VOCABULARY = HOME / "architecture/graph/vocabulary.yaml"
COMMANDS = ("index", "overview", "explain", "relationships", "consumers", "impact", "context", "gaps")


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources(root):
    names = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout.decode().split("\0")
    result = {}
    for name in sorted(set(names) - {""}):
        if (name.startswith((".sef/local/", ".sef/observations/", "architecture/views/", "architecture/registries/", ".code-review-graph/", "graft/"))
                or name == "architecture/graph/graph.json"):
            continue
        path = project_path(root, name)
        if path.is_symlink():
            if path.is_dir():
                # Git records the link itself. Canonical files enter separately, without alias traversal.
                result[name] = os.readlink(path).encode()
                continue
            raise KernelError(f"Graph source is a symlink; use an in-repository file: {name}")
        if path.is_file():
            result[name] = path.read_bytes()
    result.update(observed.archive_sources(root))
    return result


def roles(root):
    if not (root / "foundation.toml").exists():
        return {}
    return load_manifest(root)["roles"]


def mapped_files(mapping, names, role):
    paths = mapping.get(role, [])
    paths = [paths] if isinstance(paths, str) else paths
    return {name for name in names for path in paths if name == path or name.startswith(path.rstrip("/") + "/")}


def extract_python(root, content, scratch):
    try:
        installed = version(PROVIDER)
    except PackageNotFoundError as exc:
        raise KernelError("Indexing requires code-review-graph==2.4.0 and PyYAML; see kernel/README.md") from exc
    if installed != PROVIDER_VERSION:
        raise KernelError(f"Indexing requires {PROVIDER}=={PROVIDER_VERSION}; found {installed}")
    from code_review_graph.graph import GraphStore
    from code_review_graph.parser import CodeParser
    from code_review_graph.python_resolver import resolve_python_imports
    from code_review_graph.postprocessing import run_post_processing

    store = GraphStore(scratch / "provider.sqlite")
    try:
        parser = CodeParser(root)
        for name, data in content.items():
            if not name.endswith(".py") or (root / name).is_symlink():
                continue
            # The parser is tolerant. Reject malformed Python rather than silently publishing partial syntax.
            try:
                compile(data, name, "exec", flags=0, dont_inherit=True)
            except SyntaxError as exc:
                raise KernelError(f"Cannot index malformed Python: {name}: {exc}") from exc
            nodes, edges = parser.parse_bytes(root / name, data)
            if not nodes:
                raise KernelError(f"Provider produced no file node: {name}")
            store.store_file_nodes_edges(str(root / name), nodes, edges, digest(data))
        resolve_python_imports(store)
        post = run_post_processing(store)
        if post.get("warnings"):
            raise KernelError("Provider postprocessing failed: " + encode(post["warnings"]))
        return store.get_all_nodes(exclude_files=False), store.get_all_edges()
    finally:
        store.close()


def index(root):
    try:
        import yaml
    except ModuleNotFoundError as exc:
        raise KernelError("Indexing requires PyYAML; run ./sef or install pyyaml") from exc

    content = sources(root)
    hashes = {name: digest(data) for name, data in content.items()}
    mapping = roles(root)
    vocab = yaml.safe_load(VOCABULARY.read_text())
    nodes, edges = {}, []

    def add_node(n, path):
        n = dict(n)
        n["source"] = path
        n["source_hash"] = hashes.get(path)
        n.setdefault("reliability", n.get("origin", "declared"))
        n.setdefault("graph_view", vocab["node_kinds"][n["kind"]]["view"])
        nodes[n["id"]] = n

    def add_edge(s, t, kind, path, reliability="extracted", **attrs):
        supports = {path: hashes[path]} if path in hashes else {}
        for endpoint in (s, t):
            n = nodes.get(endpoint, {})
            if n.get("source_hash"):
                supports[n["source"]] = n["source_hash"]
            supports.update(n.get("subjects", {}))
        edges.append(dict(s=s, t=t, type=kind, source=path, source_hash=hashes.get(path),
                          supports=supports, reliability=reliability, **attrs))

    # Reuse the existing authored-record compiler, retaining its vocabulary and authority fields.
    if (root / "architecture/graph/vocabulary.yaml").is_file():
        from tools.sef_graph import load
        graph = load(root, quiet=True)
        if graph.errors:
            raise KernelError("Authored graph invalid: " + "; ".join(graph.errors))
        vocab = graph.vocab
        for n in graph.nodes.values():
            add_node(n, n["_file"].split(" (", 1)[0])
        for e in graph.edges:
            if e["type"] in {"calls", "part_of"} and (e["s"].startswith("PY:") or e["t"].startswith("PY:")):
                continue  # CRG supplies this code view; preserve explicit implementation tags below.
            reliability = e["origin"] if e["origin"] != "generated" else "declared"
            add_edge(e["s"], e["t"], e["type"], e["_file"].split(" (", 1)[0], reliability,
                     status=e["status"])
        nodes = {key: n for key, n in nodes.items() if not key.startswith("PY:")}

    role_views = {"authority": "intent", "decisions": "intent", "plan": "planning", "state": "planning",
                  "evidence": "evidence", "architecture": "architecture", "contracts": "semantic",
                  "knowledge": "knowledge", "knowledge_engineering": "knowledge"}
    has_authored_vocab = (root / "architecture/graph/vocabulary.yaml").is_file()
    okf_edges = []
    for name, data in content.items():
        kind = "Data" if (root / name).is_symlink() else "Code" if name.endswith(".py") else "Doc" if name.endswith(".md") else "Data"
        node = dict(id="F:" + name, kind=kind, title=name, path=name, origin="extracted", status="implemented")
        if node["id"] in nodes:
            node.update(nodes[node["id"]])
        for role, view in role_views.items():
            if name in mapped_files(mapping, content, role):
                node["graph_view"] = view
        if name.endswith(".md") and not (root / name).is_symlink():
            if not has_authored_vocab:
                meta, _, err = knowledge.split_frontmatter(data.decode("utf-8", errors="replace"))
                if not err and isinstance(meta, dict):
                    for tgt in (meta.get("x-documents") or []):
                        if tgt:
                            okf_edges.append(("F:" + name, str(tgt), "documents", name, "declared", {}))
            okf = knowledge.inspect_okf_for_graph(root, name, data, hashes)
            if okf is not None:
                node["graph_view"] = "knowledge"
                node["okf_tier"] = okf["okf_tier"]
                node["okf_status"] = okf["okf_status"]
                node["verified"] = okf["verified"]
                node["status"] = okf["node_status"]
                if okf.get("concept_type"):
                    node["concept_type"] = okf["concept_type"]
                if okf.get("concept_id"):
                    cid = okf["concept_id"]
                    node["concept_id"] = cid
                    if cid not in nodes:
                        existing_aliases = list(node.get("aliases") or [])
                        if cid not in existing_aliases:
                            node["aliases"] = sorted(set(existing_aliases) | {cid})
                if okf.get("typed_data") is not None:
                    node["typed_data"] = okf["typed_data"]
                if okf.get("promoted_by"):
                    node["promoted_by"] = okf["promoted_by"]
                if okf.get("hold"):
                    node["hold"] = okf["hold"]
                if okf.get("recorded_subjects"):
                    node["subjects"] = dict(node.get("subjects", {}), **okf["recorded_subjects"])
                if not okf["hashes_fresh"]:
                    node["reliability"] = "stale"
                for edge_kind, target_id, skos_label in okf.get("relation_edges", []):
                    attrs = {"skos": skos_label} if skos_label else {}
                    okf_edges.append(("F:" + name, target_id, edge_kind, name, "declared", attrs))
                for src_rel, _ in okf["source_edges"]:
                    if src_rel in content and src_rel != name:
                        okf_edges.append(("F:" + name, "F:" + src_rel, "references", name, "extracted", {}))
        add_node(node, name)

    for s, t, edge_kind, path, rel_tier, attrs in okf_edges:
        add_edge(s, t, edge_kind, path, rel_tier, **attrs)

    # Extract declared document links without inferring intent from filenames.
    for name, data in content.items():
        if not name.endswith(".md"):
            continue
        text = data.decode("utf-8")
        for href in re.findall(r"(?<!!)\[[^\]]*\]\(([^)\s#]+)(?:#[^)]*)?\)", text):
            if re.match(r"[a-z]+:", href):
                continue
            target = (root / name).parent.joinpath(href).resolve()
            if target.is_relative_to(root) and target.relative_to(root).as_posix() in content:
                add_edge("F:" + name, "F:" + target.relative_to(root).as_posix(), "references", name)

    observed_nodes, observed_edges = observed.graph_records(root)
    for node in observed_nodes:
        add_node(node, node["source"])
    for s, t, kind, path, reliability, attrs in observed_edges:
        add_edge(s, t, kind, path, reliability, **attrs)

    local = local_dir(root)
    with tempfile.TemporaryDirectory(prefix="graph-build-", dir=local) as temporary:
        scratch = Path(temporary)
        raw_nodes, raw_edges = extract_python(root, content, scratch)
        identities = {}
        for n in raw_nodes:
            name = Path(n.file_path).relative_to(root).as_posix()
            symbol = n.qualified_name.split("::", 1)
            nid = "F:" + name if n.kind == "File" else "PY:" + name + "::" + symbol[-1]
            identities[n.qualified_name] = nid
            add_node(dict(id=nid, kind="Code" if n.kind == "File" else "Function",
                          title=name if n.kind == "File" else n.name, path=name, line=n.line_start,
                          end_line=n.line_end, aliases=[name] if n.kind == "File" else [n.name, name + "::" + symbol[-1]],
                          origin="extracted", status="implemented", provider_kind=n.kind), name)
        kinds = {"CALLS": "calls", "IMPORTS_FROM": "calls", "INHERITS": "extends",
                 "CONTAINS": "part_of", "TESTED_BY": "references", "REFERENCES": "references"}
        for e in raw_edges:
            name = Path(e.file_path).relative_to(root).as_posix()
            s, t = identities.get(e.source_qualified), identities.get(e.target_qualified)
            reliability = "extracted"
            if not s or not t or e.target_resolution == "unresolved":
                reliability = "unresolved"
            elif e.confidence_tier != "EXTRACTED":
                reliability = "inferred"
            s, t = s or e.source_qualified.replace(str(root) + "/", ""), t or e.target_qualified.replace(str(root) + "/", "")
            if e.kind in {"CONTAINS", "TESTED_BY"}:
                s, t = t, s
            add_edge(s, t, kinds.get(e.kind, "references"), name, reliability,
                     provider_kind=e.kind, provider=PROVIDER, provider_version=PROVIDER_VERSION,
                     line=e.line, detail=e.extra)

        # Endpoint/support closure happens after both adapters have registered their records.
        for e in edges:
            for endpoint in (e["s"], e["t"]):
                n = nodes.get(endpoint, {})
                if n.get("source_hash"):
                    e["supports"][n["source"]] = n["source_hash"]
                e["supports"].update(n.get("subjects", {}))
            if e["s"] not in nodes or e["t"] not in nodes or not e["source_hash"]:
                e["reliability"] = "unresolved"
        if {name: digest(data) for name, data in sources(root).items()} != hashes:
            raise KernelError("Sources changed during indexing; previous index retained")
        db = sqlite3.connect(scratch / "graph.sqlite")
        try:
            db.executescript("CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT);"
                             "CREATE TABLE sources(path TEXT PRIMARY KEY,sha256 TEXT);"
                             "CREATE TABLE nodes(id TEXT PRIMARY KEY,data TEXT);"
                             "CREATE TABLE edges(data TEXT);")
            metadata = {"format": 1, "provider": PROVIDER, "provider_version": PROVIDER_VERSION,
                        "roles": mapping, "vocabulary": vocab, "optional": True,
                        "adapter_hash": digest(Path(__file__).read_bytes()),
                        "knowledge_adapter_hash": digest(Path(knowledge.__file__).read_bytes()),
                        "observed_adapter_hash": digest(Path(observed.__file__).read_bytes()),
                        "vocabulary_hash": digest(VOCABULARY.read_bytes())}
            db.executemany("INSERT INTO meta VALUES (?,?)", [(k, encode(v)) for k, v in metadata.items()])
            db.executemany("INSERT INTO sources VALUES (?,?)", sorted(hashes.items()))
            db.executemany("INSERT INTO nodes VALUES (?,?)", [(k, encode(v)) for k, v in sorted(nodes.items())])
            db.executemany("INSERT INTO edges VALUES (?)", [(v,) for v in sorted({encode(e) for e in edges})])
            db.commit()
        finally:
            db.close()
        os.replace(scratch / "graph.sqlite", local / "graph.sqlite")
    return {"sources": len(hashes), "nodes": len(nodes), "edges": len(edges), "optional": True,
            "index": ".sef/local/graph.sqlite", "provider": PROVIDER, "provider_version": PROVIDER_VERSION}


class Index:
    def __init__(self, root):
        self.root = root
        path = root / ".sef/local/graph.sqlite"
        if not path.resolve().is_relative_to(root) or not path.is_file():
            raise KernelError("No local graph index; run sef index")
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            self.meta = {k: json.loads(v) for k, v in db.execute("SELECT key,value FROM meta")}
            self.hashes = dict(db.execute("SELECT path,sha256 FROM sources"))
            self.nodes = {k: json.loads(v) for k, v in db.execute("SELECT id,data FROM nodes")}
            self.edges = [json.loads(v) for v, in db.execute("SELECT data FROM edges")]
        finally:
            db.close()
        current = {name: digest(data) for name, data in sources(root).items()}
        self.changed = sorted(name for name in set(current) | set(self.hashes)
                              if current.get(name) != self.hashes.get(name))
        self.adapter_changed = (self.meta["adapter_hash"] != digest(Path(__file__).read_bytes())
                                or self.meta.get("knowledge_adapter_hash") != digest(Path(knowledge.__file__).read_bytes())
                                or self.meta.get("observed_adapter_hash") != digest(Path(observed.__file__).read_bytes())
                                or self.meta["vocabulary_hash"] != digest(VOCABULARY.read_bytes()))
        for n in self.nodes.values():
            if (self.adapter_changed or current.get(n["source"]) != n.get("source_hash")
                    or any(current.get(p) != h for p, h in n.get("subjects", {}).items())):
                n["reliability"] = "stale"
        for e in self.edges:
            e["base_reliability"] = e["reliability"]
            if self.adapter_changed or any(current.get(p) != h for p, h in e["supports"].items()):
                e["reliability"] = "stale"

    def status(self):
        return {"fresh": not self.changed and not self.adapter_changed, "changed_sources": self.changed,
                "adapter_changed": self.adapter_changed, "optional": True}

    def missing_roles(self):
        missing = {}
        for role, paths in self.meta["roles"].items():
            paths = [paths] if isinstance(paths, str) else paths
            absent = [p for p in paths if not mapped_files({role: [p]}, self.hashes, role)]
            if absent:
                missing[role] = absent
        return missing

    def resolve(self, query):
        if query in self.nodes:
            return query
        if "F:" + query in self.nodes:
            return "F:" + query
        matches = sorted(k for k, n in self.nodes.items() if query in n.get("aliases", []))
        if not matches:
            words = set(re.findall(r"\w+", query.casefold()))
            scores = {k: len(words & set(re.findall(r"\w+", n.get("title", "").casefold())))
                      for k, n in self.nodes.items()}
            best = max(scores.values(), default=0)
            matches = sorted(k for k, score in scores.items() if best and score == best)
        if len(matches) != 1:
            raise KernelError("Reference is missing or ambiguous: " + encode({"query": query, "candidates": matches}))
        return matches[0]

    def related(self, nid):
        return [e for e in self.edges if nid in (e["s"], e["t"])]

    def impact(self, nid):
        rules = self.meta["vocabulary"]["edge_types"]
        found, queue, visited = {}, deque([nid]), set()
        while queue:
            current = queue.popleft()
            if current in visited:
                continue
            visited.add(current)
            for e in self.related(current):
                rule = rules[e["type"]]
                mode = rule["impact"]
                target = None
                if mode in {"target_to_source", "weak", "flag"} and e["t"] == current:
                    target = e["s"]
                if mode in {"source_to_target", "flag"} and e["s"] == current:
                    target = e["t"]
                if mode == "origin_only" and current == nid and e["s"] == current:
                    target = e["t"]
                if target and target != nid and target in self.nodes:
                    found.setdefault(target, []).append(e)
                    if rule.get("transitive") and e["reliability"] not in {"stale", "unresolved"}:
                        queue.append(target)
        return [{"node": self.nodes[k], "via": v} for k, v in sorted(found.items())]

    def context(self, nid, task, budget):
        if not self.status()["fresh"]:
            raise KernelError("Graph is stale; rebuild before context: " + encode(self.status()))
        required = {nid}
        mapping = self.meta["roles"]
        missing = {k: v for k, v in self.missing_roles().items() if k in {"authority", "contracts"}}
        if missing:
            raise KernelError("Required role sources are missing: " + encode(missing))
        paths = mapped_files(mapping, self.hashes, "authority") | mapped_files(mapping, self.hashes, "contracts")
        paths |= {p for p in ("AGENTS.md", "foundation.toml") if p in self.hashes}
        target_path = self.nodes[nid].get("path", self.nodes[nid]["source"])
        for parent in Path(target_path).parents:
            name = (parent / "AGENTS.md").as_posix()
            if name in self.hashes:
                paths.add(name)
        required |= {"F:" + p for p in paths}
        queue = deque(sorted(required))
        while queue:
            current = queue.popleft()
            for e in self.related(current):
                target = e["t"]
                if e["s"] == current and (e["type"] == "requires" or
                        (e["type"] in {"implements", "consumes"} and self.nodes.get(target, {}).get("kind") == "Contract")):
                    if target not in self.nodes or e["reliability"] in {"unresolved", "stale"}:
                        raise KernelError("Required context dependency unresolved: " + encode(e))
                    if target not in required:
                        required.add(target)
                        queue.append(target)
        selected = set(required)
        impact = self.impact(nid)
        candidates = {r["node"]["id"] for r in impact}
        candidates |= {e[side] for e in self.related(nid) for side in ("s", "t") if e[side] in self.nodes}
        # A symbol's module imports provide file-level consumers, explicitly labelled as such.
        if nid.startswith("PY:"):
            impact += self.impact("F:" + target_path)
            candidates |= {r["node"]["id"] for r in impact}
        priority = {k: max((self.meta["vocabulary"]["edge_types"][e["type"]]["context"]
                           for e in self.related(k)), default=0) for k in candidates}
        omitted = candidates - selected

        def package():
            output = {key: [] for key in ("AUTHORITY", "SEMANTICS", "ARCHITECTURE", "CODE", "IMPACT", "OPEN")}
            output["TASK"] = {"text": task, "target": nid, "budget_bytes": budget, "optional": True}
            included_paths = set()
            for key in sorted(selected):
                n = self.nodes[key]
                path = n["source"]
                if path not in self.hashes:
                    raise KernelError(f"Context source is unavailable: {path}")
                group = {"intent": "AUTHORITY", "semantic": "SEMANTICS", "knowledge": "SEMANTICS",
                         "architecture": "ARCHITECTURE", "planning": "OPEN", "evidence": "OPEN"}.get(n["graph_view"], "CODE")
                if path in paths:
                    group = "AUTHORITY"
                entry = {"id": key, "source": path, "sha256": self.hashes[path], "required": key in required}
                if path not in included_paths:
                    entry["text"] = (self.root / path).read_text(encoding="utf-8")
                    included_paths.add(path)
                output[group].append(entry)
            output["IMPACT"] = [{"id": r["node"]["id"], "via": r["via"]} for r in impact
                                if r["node"]["id"] in selected]
            output["OPEN"].append({"omitted": sorted(omitted), "source_files_read": sorted(included_paths),
                                   "unresolved": [e for e in self.related(nid) if e["reliability"] == "unresolved"]})
            return output

        result = package()
        required_bytes = len((encode(result) + "\n").encode())
        if required_bytes > budget:
            raise KernelError(f"Budget cannot fit required context: budget_bytes={budget}, required_bytes={required_bytes}")
        for candidate in sorted(omitted, key=lambda k: (-priority[k], k)):
            selected.add(candidate)
            omitted.remove(candidate)
            attempt = package()
            if len((encode(attempt) + "\n").encode()) <= budget:
                result = attempt
            else:
                selected.remove(candidate)
                omitted.add(candidate)
        if {name: digest(data) for name, data in sources(self.root).items()} != self.hashes:
            raise KernelError("Sources changed while assembling context")
        return result


def dispatch(args, root):
    if args.command == "index":
        return index(root), 0
    graph = Index(root)
    status = graph.status()
    if args.command == "overview":
        result = {"views": dict(Counter(n["graph_view"] for n in graph.nodes.values())),
                  "roles": graph.meta["roles"], "provider": graph.meta["provider"],
                  "provider_version": graph.meta["provider_version"]}
    elif args.command == "gaps":
        gap_edges = [e for e in graph.edges if e["reliability"] in {"unresolved", "stale", "inferred"}]
        open_nodes = [n for n in graph.nodes.values() if n.get("status") == "open"]
        full = bool(getattr(args, "full", False))
        limit = getattr(args, "limit", None)
        if limit is not None and (not isinstance(limit, int) or isinstance(limit, bool) or limit < 1):
            raise KernelError("gaps --limit must be a positive integer")
        if not full and limit is None:
            limit = 10
            if (root / "foundation.toml").is_file():
                configured = load_manifest(root).get("graph", {}).get("gaps_example_limit")
                if configured is not None:
                    if not isinstance(configured, int) or isinstance(configured, bool) or configured < 1:
                        raise KernelError("graph.gaps_example_limit must be a positive integer")
                    limit = configured
        counts = dict(Counter(e["reliability"] for e in gap_edges))
        counts["total"] = len(gap_edges)
        edges_out = gap_edges if full or limit is None else gap_edges[:limit]
        open_out = open_nodes if full or limit is None else open_nodes[:limit]
        result = {"missing_roles": graph.missing_roles(),
                  "edge_counts": counts,
                  "edges": edges_out,
                  "edges_truncated": (not full) and len(gap_edges) > len(edges_out),
                  "open_count": len(open_nodes),
                  "open": open_out,
                  "knowledge_tiers": knowledge.tier_summary(root)}
    else:
        nid = graph.resolve(args.reference)
        if args.command == "context":
            return graph.context(nid, args.task, args.budget_bytes), 0
        if args.command == "explain":
            result = {"node": graph.nodes[nid], "relationships": graph.related(nid)}
        elif args.command == "relationships":
            result = {"relationships": graph.related(nid)}
        elif args.command == "consumers":
            result = {"consumers": [e for e in graph.related(nid) if e["t"] == nid and
                       e["type"] in {"calls", "consumes", "requires", "implements"}]}
        else:
            result = {"impact": graph.impact(nid)}
        result["target"] = nid
    return dict(result, **status), int(not status["fresh"])


def register(subs):
    for command in COMMANDS:
        sub = subs.add_parser(command, help="Optional source-backed graph " + command)
        sub.add_argument("--repo", default=".")
        if command not in {"index", "overview", "gaps"}:
            sub.add_argument("reference")
        if command == "context":
            sub.add_argument("--task", required=True)
            sub.add_argument("--budget-bytes", type=int, required=True)
        if command == "gaps":
            sub.add_argument("--full", action="store_true", help="Print every gap edge instead of a summary")
            sub.add_argument("--limit", type=int, help="Cap example edges and open nodes in the default summary")
            sub.add_argument("--output", help="Write the JSON report to this path")
