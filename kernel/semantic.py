"""Dynamic RDF/OWL/SHACL projection of declared plans and live code.

Meanings, temporal states and drift rules live in ontology/*.ttl and Git-native
project files. This module loads those files and compiles a graph at runtime.

sef-implements: C-vocab, C-compiler, C-query
"""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import quote

from kernel.sef import KernelError, git, load_manifest, project_path, role_paths

HOME = Path(__file__).resolve().parents[1]
COMMANDS = ("semantic",)
SUBCOMMANDS = ("compile", "validate", "query", "impact")
NS = "https://semantic-engineering-foundation.dev/ns#"
ID_NS = "https://semantic-engineering-foundation.dev/id/"
PROV = "http://www.w3.org/ns/prov#"
STATUS_TOKENS = {"none", "partial", "prototype"}
ACTIVE_STATUSES = {"active", "stable", "accepted", "implemented"}
PROPOSED_STATUSES = {"proposed", "draft"}
SUPERSEDED_STATUSES = {"superseded", "archived", "archive"}
DEPRECATED_STATUSES = {"deprecated"}
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.S)
IMPLEMENTS_RE = re.compile(r"sef-implements:\s*([^\n\"']+)")
TEST_NAME_RE = re.compile(r"(^test_.*\.py$)|(.*_test\.py$)")
CODE_SUFFIXES = {".py", ".md", ".toml", ".yaml", ".yml", ".json", ".ttl", ".txt"}


def require_packages() -> tuple[Any, Any, Any]:
    try:
        import rdflib
        import owlrl
        import pyshacl
    except ModuleNotFoundError as exc:
        missing = exc.name or "rdflib"
        raise KernelError(
            f"missing dependency {missing}. Semantic commands need rdflib, owlrl and pyshacl. "
            "Run ./sef so uv supplies declared packages, or install those packages."
        ) from exc
    return rdflib, owlrl, pyshacl


def packages_available() -> bool:
    try:
        require_packages()
        return True
    except KernelError:
        return False


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _slug(value: str) -> str:
    return quote(str(value).strip(), safe="-._~")


def _status(raw: Any, default: str = "proposed") -> str:
    text = str(raw or default).strip().casefold()
    if text in ACTIVE_STATUSES:
        return "active"
    if text in SUPERSEDED_STATUSES:
        return "superseded"
    if text in DEPRECATED_STATUSES:
        return "deprecated"
    if text in PROPOSED_STATUSES:
        return "proposed"
    if text in {"active", "superseded", "deprecated", "proposed", "draft"}:
        return text
    return default


def _frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    try:
        import yaml
        data = yaml.safe_load(match.group(1)) or {}
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    return data, text[match.end():]


def _read_yaml(path: Path) -> Any:
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def ontology_dir(root: Path) -> Path:
    local = root / "ontology"
    if (local / "sef.ttl").is_file() and (local / "shapes.ttl").is_file():
        return local
    return HOME / "ontology"


def _bind(graph) -> None:
    from rdflib.namespace import OWL, RDF, RDFS, XSD
    graph.bind("sef", NS)
    graph.bind("prov", PROV)
    graph.bind("owl", OWL)
    graph.bind("rdf", RDF)
    graph.bind("rdfs", RDFS)
    graph.bind("xsd", XSD)


def _uri(kind: str, ident: str):
    from rdflib import URIRef
    return URIRef(f"{ID_NS}{kind}/{_slug(ident)}")


def _sef(name: str):
    from rdflib import URIRef
    return URIRef(NS + name)


def _literal(value: Any, datatype=None):
    from rdflib import Literal
    from rdflib.namespace import XSD
    if datatype is XSD.dateTime:
        return Literal(str(value), datatype=XSD.dateTime)
    return Literal(value, datatype=datatype)


def _add_temporal(graph, node, ident: str, status: str, valid_at: str | None = None,
                  invalid_at: str | None = None, title: str | None = None, path: str | None = None) -> None:
    from rdflib.namespace import RDF
    graph.add((node, RDF.type, _sef("TemporalEntity")))
    graph.add((node, _sef("identifier"), _literal(ident)))
    graph.add((node, _sef("status"), _literal(status)))
    if title:
        graph.add((node, _sef("title"), _literal(title)))
    if path:
        graph.add((node, _sef("path"), _literal(path)))
    if valid_at:
        from rdflib.namespace import XSD
        graph.add((node, _sef("valid_at"), _literal(valid_at, XSD.dateTime)))
    if invalid_at:
        from rdflib.namespace import XSD
        graph.add((node, _sef("invalid_at"), _literal(invalid_at, XSD.dateTime)))


def _project_files(root: Path) -> list[str]:
    try:
        proc = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", check=False)
        names = [n for n in proc.stdout.decode().split("\0") if n]
    except KernelError:
        names = []
    if not names:
        names = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
    skip_prefixes = (".git/", ".sef/local/", ".sef/provenance/", ".sef/observations/")
    result = []
    for name in sorted(set(names)):
        if name.startswith(skip_prefixes) or "/__pycache__/" in name:
            continue
        result.append(name)
    return result


def _is_test(path: str) -> bool:
    name = Path(path).name
    return bool(TEST_NAME_RE.match(name) or path.startswith("tests/") or "/tests/" in path)


def _load_ontology(graph, root: Path) -> None:
    folder = ontology_dir(root)
    ontology = folder / "sef.ttl"
    if not ontology.is_file():
        raise KernelError(f"Missing ontology: {ontology}")
    graph.parse(ontology, format="turtle")
    prefixes = folder / "prefixes.ttl"
    if prefixes.is_file():
        graph.parse(prefixes, format="turtle")


def _project_foundation(graph, root: Path) -> None:
    from rdflib.namespace import RDF
    path = root / "foundation.toml"
    if not path.is_file():
        return
    node = _uri("code", "foundation.toml")
    graph.add((node, RDF.type, _sef("CodeFile")))
    _add_temporal(graph, node, "foundation.toml", "active", path="foundation.toml", title="Project manifest")
    graph.add((node, _sef("sourceKind"), _literal("foundation.toml")))


def _project_okf(graph, root: Path) -> None:
    from rdflib.namespace import RDF
    canon = root / "knowledge/_canon"
    if not canon.is_dir():
        return
    for path in sorted(canon.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        meta, _ = _frontmatter(text)
        ident = str(meta.get("id") or path.stem)
        kind = str(meta.get("type") or "Policy")
        rel = path.relative_to(root).as_posix()
        status = _status(meta.get("status"), "active")
        if kind in {"PRD", "ProductRequirements"}:
            node = _uri("prd", ident)
            graph.add((node, RDF.type, _sef("PRD")))
        elif kind in {"Goal"}:
            node = _uri("goal", ident)
            graph.add((node, RDF.type, _sef("Goal")))
        else:
            node = _uri("policy", ident)
            graph.add((node, RDF.type, _sef("Policy")))
        _add_temporal(graph, node, ident, status, meta.get("valid_at"), meta.get("invalid_at"),
                      str(meta.get("title") or ident), rel)
        graph.add((node, _sef("sourceKind"), _literal("okf")))
        for superseded in _as_list(meta.get("supersedes")):
            target = _resolve_plan(graph, superseded)
            if target is not None:
                graph.add((node, _sef("supersedes"), target))
        for symbol in _as_list((meta.get("data") or {}).get("governed_symbols") if isinstance(meta.get("data"), dict) else None):
            code = _uri("symbol", str(symbol))
            graph.add((code, RDF.type, _sef("CodeSymbol")))
            _add_temporal(graph, code, str(symbol), "active", title=str(symbol))
            graph.add((node, _sef("governs"), code))
            graph.add((code, _sef("governedBy"), node))


def _as_list(value: Any) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _resolve_plan(graph, ident: str):
    ident = str(ident).strip()
    for kind in ("proposal", "goal", "prd", "requirement", "policy"):
        node = _uri(kind, ident)
        if (node, None, None) in graph:
            return node
    return _uri("proposal", ident)


def _project_architecture(graph, root: Path) -> dict[str, Any]:
    from rdflib.namespace import RDF
    path = root / "architecture/graph/architecture.yaml"
    if not path.is_file():
        return {}
    doc = _read_yaml(path) or {}
    nodes = doc.get("nodes") or []
    by_id = {}
    for row in nodes:
        if not isinstance(row, dict) or "id" not in row:
            continue
        ident = str(row["id"])
        by_id[ident] = row
        kind = str(row.get("kind") or "")
        status = _status(row.get("status"), "proposed")
        title = str(row.get("title") or ident)
        if kind == "Component":
            node = _uri("component", ident)
            graph.add((node, RDF.type, _sef("ArchitectureComponent")))
            declared = str(row.get("impl") if row.get("impl") is not None else "none")
            graph.add((node, _sef("declaredImpl"), _literal(declared)))
            _add_temporal(graph, node, ident, status, row.get("valid_at"), row.get("invalid_at"), title,
                          "architecture/graph/architecture.yaml")
            if declared not in STATUS_TOKENS:
                impl_path = root / declared
                if impl_path.exists():
                    code = _ensure_code(graph, root, declared if impl_path.is_file() else declared.rstrip("/") + "/")
                    graph.add((code, _sef("implements"), node))
        elif kind == "Requirement":
            node = _uri("requirement", ident)
            graph.add((node, RDF.type, _sef("Requirement")))
            _add_temporal(graph, node, ident, status, row.get("valid_at"), row.get("invalid_at"), title)
        elif kind in {"Goal"}:
            node = _uri("goal", ident)
            graph.add((node, RDF.type, _sef("Goal")))
            _add_temporal(graph, node, ident, status, title=title)
    intent = root / "architecture/graph/intent.yaml"
    if intent.is_file():
        intent_doc = _read_yaml(intent) or {}
        for row in intent_doc.get("nodes") or []:
            if not isinstance(row, dict) or row.get("kind") != "Requirement":
                continue
            ident = str(row["id"])
            node = _uri("requirement", ident)
            graph.add((node, RDF.type, _sef("Requirement")))
            _add_temporal(graph, node, ident, _status(row.get("status"), "proposed"),
                          row.get("valid_at"), row.get("invalid_at"), str(row.get("title") or ident))
            by_id[ident] = row
    for edge in doc.get("edges") or []:
        if not (isinstance(edge, list) and len(edge) >= 3):
            continue
        source, rel, target = str(edge[0]), str(edge[1]), str(edge[2])
        if rel == "fulfills" and source in by_id and target in by_id:
            component = _uri("component", source)
            requirement = _uri("requirement", target)
            graph.add((component, _sef("derivedFrom"), requirement))
    return by_id


def _ensure_code(graph, root: Path, rel: str):
    from rdflib.namespace import RDF
    rel = rel.rstrip("/")
    node = _uri("code", rel)
    if (node, RDF.type, _sef("CodeFile")) not in graph and (node, RDF.type, _sef("VerificationTest")) not in graph:
        cls = "VerificationTest" if _is_test(rel) else "CodeFile"
        graph.add((node, RDF.type, _sef(cls)))
        _add_temporal(graph, node, rel, "active", path=rel, title=rel)
    return node


def _project_code(graph, root: Path) -> None:
    from rdflib.namespace import RDF
    files = _project_files(root)
    sqlite = root / ".sef/local/graph.sqlite"
    indexed_symbols = _sqlite_symbols(sqlite) if sqlite.is_file() else {}
    for rel in files:
        path = root / rel
        if not path.is_file() or path.suffix.lower() not in CODE_SUFFIXES:
            continue
        node = _ensure_code(graph, root, rel)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for match in IMPLEMENTS_RE.finditer(text):
            for token in re.split(r"[,\s]+", match.group(1).strip()):
                token = token.strip().strip("\"'`")
                if not token:
                    continue
                target = _implementation_target(token)
                graph.add((node, _sef("implements"), target))
        meta, _ = _frontmatter(text)
        for key, prop in (("implements", "implements"), ("verifies", "verifies"),
                          ("governedBy", "governedBy"), ("derivedFrom", "derivedFrom"),
                          ("supersedes", "supersedes"), ("refines", "refines")):
            for item in _as_list(meta.get(key)):
                graph.add((node, _sef(prop), _resolve_any(item)))
        if path.suffix == ".py":
            _project_python_symbols(graph, rel, text, node)
        for symbol in indexed_symbols.get(rel, []):
            _add_symbol(graph, node, rel, symbol)
        if _is_test(rel):
            graph.add((node, RDF.type, _sef("VerificationTest")))
            for item in _as_list(meta.get("verifies")):
                graph.add((node, _sef("verifies"), _resolve_any(item)))
                graph.add((_resolve_any(item), _sef("verifiedBy"), node))


def _implementation_target(token: str):
    token = token.strip()
    if token.startswith("C-"):
        return _uri("component", token)
    if token.startswith("REQ-"):
        return _uri("requirement", token)
    if token.startswith("POL-"):
        return _uri("policy", token)
    if token.startswith("OP-"):
        return _uri("component", token)
    return _uri("proposal", token)


def _resolve_any(ident: Any):
    text = str(ident).strip()
    if text.startswith("C-"):
        return _uri("component", text)
    if text.startswith("REQ-"):
        return _uri("requirement", text)
    if text.startswith("POL-"):
        return _uri("policy", text)
    if "/" in text or text.endswith(".py") or text.endswith(".md"):
        return _uri("code", text)
    return _uri("proposal", text)


def _add_symbol(graph, file_node, rel: str, name: str) -> None:
    from rdflib.namespace import RDF
    ident = f"{rel}::{name}"
    node = _uri("symbol", ident)
    graph.add((node, RDF.type, _sef("CodeSymbol")))
    _add_temporal(graph, node, ident, "active", path=rel, title=name)
    graph.add((file_node, _sef("hasSymbol"), node))


def _project_python_symbols(graph, rel: str, text: str, file_node) -> None:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return
    for item in tree.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            _add_symbol(graph, file_node, rel, item.name)


def _sqlite_symbols(path: Path) -> dict[str, list[str]]:
    import sqlite3
    result: dict[str, list[str]] = {}
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    except sqlite3.Error:
        return result
    try:
        tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "nodes" not in tables:
            return result
        columns = {row[1] for row in conn.execute("PRAGMA table_info(nodes)")}
        name_col = "name" if "name" in columns else None
        path_col = "path" if "path" in columns else ("file" if "file" in columns else None)
        if not name_col or not path_col:
            return result
        for name, file_path in conn.execute(f"SELECT {name_col}, {path_col} FROM nodes"):
            if name and file_path:
                result.setdefault(str(file_path), []).append(str(name))
    except sqlite3.Error:
        return result
    finally:
        conn.close()
    return result


def _project_goals(graph, root: Path) -> None:
    from rdflib.namespace import RDF
    candidates = [root / "GOALS.md"]
    try:
        doc = load_manifest(root)
        for name in role_paths(doc, "plan") + role_paths(doc, "authority"):
            mapped = project_path(root, name)
            if mapped.is_file():
                candidates.append(mapped)
            elif mapped.is_dir():
                candidates.extend(sorted(mapped.rglob("*.md")))
    except KernelError:
        pass
    seen = set()
    for path in candidates:
        if not path.is_file() or path in seen:
            continue
        seen.add(path)
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body = _frontmatter(text)
        ident = str(meta.get("id") or rel)
        status = _status(meta.get("status"), "active")
        node = _uri("goal", ident)
        graph.add((node, RDF.type, _sef("Goal")))
        _add_temporal(graph, node, ident, status, meta.get("valid_at"), meta.get("invalid_at"),
                      str(meta.get("title") or path.stem), rel)
        graph.add((node, _sef("sourceKind"), _literal("goal-file")))
        for superseded in _as_list(meta.get("supersedes")):
            graph.add((node, _sef("supersedes"), _resolve_plan(graph, str(superseded))))


def _openspec_dirs(root: Path) -> list[tuple[Path, bool]]:
    base = root / "openspec/changes"
    if not base.is_dir():
        return []
    found = []
    for path in sorted(base.iterdir()):
        if not path.is_dir():
            continue
        if path.name == "archive":
            for archived in sorted(path.iterdir()):
                if archived.is_dir():
                    found.append((archived, True))
            continue
        found.append((path, False))
    return found


def _project_openspec(graph, root: Path) -> None:
    from rdflib.namespace import RDF
    pending_supersedes = []
    for folder, archived in _openspec_dirs(root):
        proposal = folder / "proposal.md"
        meta_file = folder / ".openspec.yaml"
        impact_file = folder / "impact.json"
        text = proposal.read_text(encoding="utf-8") if proposal.is_file() else ""
        meta, _ = _frontmatter(text)
        if meta_file.is_file():
            loaded = _read_yaml(meta_file) or {}
            if isinstance(loaded, dict):
                meta = {**loaded, **meta}
        ident = str(meta.get("id") or folder.name)
        status = "superseded" if archived else _status(meta.get("status"), "proposed")
        node = _uri("proposal", ident)
        graph.add((node, RDF.type, _sef("ChangeProposal")))
        rel = folder.relative_to(root).as_posix()
        valid_at = meta.get("valid_at") or meta.get("created")
        invalid_at = meta.get("invalid_at")
        _add_temporal(graph, node, ident, status, valid_at, invalid_at, str(meta.get("title") or ident), rel)
        graph.add((node, _sef("sourceKind"), _literal("openspec")))
        for item in _as_list(meta.get("implements") or meta.get("targets")):
            token = str(item)
            if token.endswith((".py", ".md", ".toml")) or "/" in token:
                code = _ensure_code(graph, root, token) if (root / token).exists() else _uri("code", token)
                graph.add((code, _sef("implements"), node))
            else:
                graph.add((node, _sef("derivedFrom"), _resolve_any(item)))
        for item in _as_list(meta.get("verifiedBy") or meta.get("verifies")):
            test = _ensure_code(graph, root, str(item)) if (root / str(item)).exists() else _uri("code", str(item))
            graph.add((node, _sef("verifiedBy"), test))
            graph.add((test, _sef("verifies"), node))
        if impact_file.is_file():
            try:
                receipt = json.loads(impact_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                receipt = {}
            for target in receipt.get("targets") or []:
                code = _uri("code", str(target))
                if (root / str(target)).exists():
                    code = _ensure_code(graph, root, str(target))
                graph.add((code, _sef("implements"), node))
        for superseded in _as_list(meta.get("supersedes")):
            pending_supersedes.append((node, str(superseded), ident, valid_at or _now()))
        if archived and not invalid_at:
            from rdflib.namespace import XSD
            graph.set((node, _sef("invalid_at"), _literal(_now(), XSD.dateTime)))
    for newer, old_id, _ident, stamp in pending_supersedes:
        older = _resolve_plan(graph, old_id)
        graph.add((newer, _sef("supersedes"), older))
        graph.set((older, _sef("status"), _literal("superseded")))
        from rdflib.namespace import XSD
        graph.set((older, _sef("invalid_at"), _literal(stamp, XSD.dateTime)))


def _project_provenance(graph, root: Path) -> None:
    folder = root / ".sef/local/provenance"
    if not folder.is_dir():
        return
    for path in sorted(folder.glob("*.ttl")):
        graph.parse(path, format="turtle")


def compile_graph(root: Path, include_ontology: bool = True):
    rdflib, _, _ = require_packages()
    graph = rdflib.Graph()
    _bind(graph)
    if include_ontology:
        _load_ontology(graph, root)
    _project_foundation(graph, root)
    _project_architecture(graph, root)
    _project_okf(graph, root)
    _project_goals(graph, root)
    _project_openspec(graph, root)
    _project_code(graph, root)
    _project_provenance(graph, root)
    return graph


def reason(graph):
    _, owlrl, _ = require_packages()
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(graph)
    return graph


def load_shapes(root: Path):
    rdflib, _, _ = require_packages()
    shapes = rdflib.Graph()
    path = ontology_dir(root) / "shapes.ttl"
    if not path.is_file():
        raise KernelError(f"Missing SHACL shapes: {path}")
    shapes.parse(path, format="turtle")
    return shapes


def validate(graph, shapes) -> dict:
    _, _, pyshacl = require_packages()
    conforms, report_graph, report_text = pyshacl.validate(
        graph,
        shacl_graph=shapes,
        inference="none",
        abort_on_first=False,
        meta_shacl=False,
        advanced=True,
        inplace=False,
    )
    violations = _violations(report_graph)
    return {
        "conforms": bool(conforms),
        "violations": violations,
        "text": report_text,
        "stage": "shacl-after-reasoning",
    }


def _violations(report_graph) -> list[dict]:
    from rdflib.namespace import RDF, SH
    rows = []
    for result in report_graph.subjects(RDF.type, SH.ValidationResult):
        focus = report_graph.value(result, SH.focusNode)
        path = report_graph.value(result, SH.resultPath)
        value = report_graph.value(result, SH.value)
        source = report_graph.value(result, SH.sourceShape) or report_graph.value(result, SH.sourceConstraintComponent)
        message = report_graph.value(result, SH.resultMessage)
        rows.append({
            "focus": str(focus) if focus else None,
            "path": str(path) if path else None,
            "value": str(value) if value else None,
            "shape": str(source) if source else None,
            "message": str(message) if message else None,
        })
    return rows


def pipeline(root: Path, reasoned: bool = True):
    asserted = compile_graph(root)
    graph = asserted
    if reasoned:
        graph = reason(asserted)
    report = validate(graph, load_shapes(root))
    return asserted, graph, report


def drift_errors(root: Path) -> list[str]:
    if not packages_available():
        return []
    if not (ontology_dir(root) / "shapes.ttl").is_file():
        return []
    _, _, report = pipeline(root, reasoned=True)
    errors = []
    for row in report["violations"]:
        focus = row.get("focus") or "unknown"
        message = row.get("message") or "SHACL violation"
        shape = row.get("shape") or "shape"
        errors.append(f"semantic drift: {focus}: {message} [{shape}]")
    return errors


def query_graph(graph, sparql: str) -> list[dict]:
    rows = []
    for result in graph.query(sparql):
        if hasattr(result, "asdict"):
            rows.append({str(k): str(v) for k, v in result.asdict().items()})
        else:
            rows.append({"value": str(result)})
    return rows


ACTIVE_QUERY = """
PREFIX sef: <https://semantic-engineering-foundation.dev/ns#>
SELECT ?id ?type ?title ?path WHERE {
  ?node a ?type ;
        sef:identifier ?id ;
        sef:status "active" .
  OPTIONAL { ?node sef:title ?title }
  OPTIONAL { ?node sef:path ?path }
  FILTER (?type IN (sef:Goal, sef:ChangeProposal, sef:Policy, sef:Requirement, sef:PRD))
}
ORDER BY ?type ?id
"""

SUPERSEDED_QUERY = """
PREFIX sef: <https://semantic-engineering-foundation.dev/ns#>
SELECT ?id ?artifact WHERE {
  ?plan sef:identifier ?id ;
        sef:status "superseded" .
  OPTIONAL { ?artifact sef:dependsOn ?plan }
}
ORDER BY ?id
"""

PROVENANCE_QUERY = """
PREFIX sef: <https://semantic-engineering-foundation.dev/ns#>
PREFIX prov: <http://www.w3.org/ns/prov#>
SELECT ?event ?id ?receipt ?ended WHERE {
  ?event a sef:SessionEvent ;
         sef:identifier ?id .
  OPTIONAL { ?event prov:endedAtTime ?ended }
  OPTIONAL { ?receipt a sef:ProvenanceReceipt ; prov:wasGeneratedBy ?event }
}
ORDER BY ?ended
"""


def resume_report(root: Path) -> str:
    if not packages_available():
        return ""
    try:
        _, graph, report = pipeline(root, reasoned=True)
    except (KernelError, OSError, ValueError):
        return ""
    lines = ["Semantic resume (reasoned graph):"]
    active = query_graph(graph, ACTIVE_QUERY)
    if active:
        lines.append("Active goals, proposals, requirements and policies:")
        for row in active:
            ident = row.get("id", "")
            kind = row.get("type", "").rsplit("#", 1)[-1]
            title = row.get("title") or ident
            lines.append(f"- {kind} {ident}: {title}")
    else:
        lines.append("Active goals, proposals, requirements and policies: none")
    warnings = query_graph(graph, SUPERSEDED_QUERY)
    warned = [row for row in warnings if row.get("artifact")]
    if warned:
        lines.append("Superseded-plan warnings:")
        for row in warned:
            lines.append(f"- {row.get('artifact')} still depends on superseded {row.get('id')}")
    elif any(row.get("id") for row in warnings):
        lines.append("Superseded plans:")
        for ident in sorted({row["id"] for row in warnings if row.get("id")}):
            lines.append(f"- {ident}")
    receipts = query_graph(graph, PROVENANCE_QUERY)
    if receipts:
        lines.append("Provenance receipts:")
        for row in receipts:
            lines.append(f"- {row.get('id')}: {row.get('receipt') or 'missing receipt'}")
    if not report["conforms"]:
        lines.append("Semantic drift:")
        for row in report["violations"]:
            lines.append(f"- {row.get('focus')}: {row.get('message')}")
    return "\n".join(lines)


def impact_of(graph, ident: str) -> list[dict]:
    sparql = f"""
PREFIX sef: <https://semantic-engineering-foundation.dev/ns#>
SELECT ?node ?id ?type WHERE {{
  ?plan sef:identifier "{ident}" .
  ?node sef:dependsOn ?plan ;
        sef:identifier ?id ;
        a ?type .
}}
ORDER BY ?id
"""
    # Transitive impacts: also follow sef:impacts from the plan.
    sparql_impacts = f"""
PREFIX sef: <https://semantic-engineering-foundation.dev/ns#>
SELECT ?node ?id ?type WHERE {{
  ?plan sef:identifier "{ident}" .
  ?plan sef:impacts ?node .
  ?node sef:identifier ?id ;
        a ?type .
}}
ORDER BY ?id
"""
    rows = query_graph(graph, sparql) + query_graph(graph, sparql_impacts)
    unique = []
    seen = set()
    for row in rows:
        key = (row.get("id"), row.get("type"))
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique


def emit_lifecycle(root: Path, kind: str, payload: dict | None = None) -> Path | None:
    if not packages_available():
        return None
    rdflib, _, _ = require_packages()
    from rdflib.namespace import RDF, XSD
    folder = root / ".sef/local/provenance"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    ident = f"{kind}-{stamp}"
    graph = rdflib.Graph()
    _bind(graph)
    event = _uri("event", ident)
    receipt = _uri("receipt", ident)
    ended = _now()
    graph.add((event, RDF.type, _sef("SessionEvent")))
    _add_temporal(graph, event, ident, "active", valid_at=ended, title=kind)
    graph.add((event, rdflib.URIRef(PROV + "endedAtTime"), _literal(ended, XSD.dateTime)))
    graph.add((event, rdflib.URIRef(PROV + "startedAtTime"), _literal(ended, XSD.dateTime)))
    graph.add((receipt, RDF.type, _sef("ProvenanceReceipt")))
    graph.add((receipt, RDF.type, rdflib.URIRef(PROV + "Entity")))
    graph.add((receipt, rdflib.URIRef(PROV + "wasGeneratedBy"), event))
    graph.add((receipt, rdflib.URIRef(PROV + "generatedAtTime"), _literal(ended, XSD.dateTime)))
    graph.add((event, rdflib.URIRef(PROV + "generated"), receipt))
    if payload:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
        graph.add((receipt, _sef("path"), _literal(digest)))
        capture = payload.get("capture") or payload.get("path")
        if capture:
            entity = _uri("artifact", str(capture))
            graph.add((entity, RDF.type, rdflib.URIRef(PROV + "Entity")))
            graph.add((entity, rdflib.URIRef(PROV + "wasGeneratedBy"), event))
            graph.add((receipt, rdflib.URIRef(PROV + "wasDerivedFrom"), entity))
    path = folder / f"{ident}.ttl"
    path.write_text(graph.serialize(format="turtle"), encoding="utf-8")
    return path


def compile_to_turtle(root: Path, reasoned: bool = True) -> str:
    graph = compile_graph(root)
    if reasoned:
        reason(graph)
    return graph.serialize(format="turtle")


def register(subs) -> None:
    parser = subs.add_parser("semantic", help="Compile, validate, query or trace the live semantic graph")
    commands = parser.add_subparsers(dest="semantic_command", required=True)
    for name, text in (
        ("compile", "Project live repository artifacts into Turtle"),
        ("validate", "Run OWL reasoning, then SHACL validation"),
        ("query", "Run a SPARQL query on the reasoned graph"),
        ("impact", "Trace downstream impact of a plan or requirement identifier"),
    ):
        sub = commands.add_parser(name, help=text, description=text + ".")
        sub.add_argument("--repo", default=".", help="Project root (default: the current folder)")
        if name == "compile":
            sub.add_argument("--asserted", action="store_true", help="Emit asserted triples without OWL reasoning")
            sub.add_argument("--output", help="Write Turtle to this path")
        if name == "validate":
            sub.add_argument("--json", action="store_true", help="Print the structured validation report")
        if name == "query":
            sub.add_argument("--sparql", help="SPARQL query text")
            sub.add_argument("--preset", choices=("active", "superseded", "provenance"),
                             help="Named SPARQL preset")
        if name == "impact":
            sub.add_argument("identifier", help="Plan, requirement, policy or proposal identifier")


def dispatch(args, root: Path) -> tuple[Any, int]:
    require_packages()
    command = args.semantic_command
    if command == "compile":
        turtle = compile_to_turtle(root, reasoned=not args.asserted)
        if args.output:
            Path(args.output).write_text(turtle, encoding="utf-8")
            return {"wrote": args.output, "reasoned": not args.asserted}, 0
        return turtle, 0
    asserted, graph, report = pipeline(root, reasoned=True)
    if command == "validate":
        return report, int(not report["conforms"])
    if command == "query":
        sparql = args.sparql
        if args.preset == "active":
            sparql = ACTIVE_QUERY
        elif args.preset == "superseded":
            sparql = SUPERSEDED_QUERY
        elif args.preset == "provenance":
            sparql = PROVENANCE_QUERY
        if not sparql:
            raise KernelError("semantic query needs --sparql or --preset")
        return {"results": query_graph(graph, sparql)}, 0
    if command == "impact":
        return {"identifier": args.identifier, "impact": impact_of(graph, args.identifier)}, 0
    raise KernelError(f"Unknown semantic command: {command}")
