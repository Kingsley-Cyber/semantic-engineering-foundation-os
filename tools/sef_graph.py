#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""sef_graph: compile, check and query the SEF Architecture Intelligence Graph.

sef-implements: C-compiler
Prototype for plan phase P0b. Python 3.9+ with PyYAML; macOS, Linux and Windows.
Run:  python3 tools/sef_graph.py <command>   or   uv run tools/sef_graph.py <command>

Authority: authored records (Markdown tables, YAML files, sources/) are the only truth.
graph.json, architecture/views/ and architecture/registries/ are generated and never edited by hand.
"""
from __future__ import annotations

import argparse
import ast
import datetime as _dt
import hashlib
import json
import platform
import re
import shlex
import subprocess
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

GRAPH = Path("architecture/graph")
AUTHORED_FILES = ["intent.yaml", "architecture.yaml", "operations.yaml", "planning.yaml"]
GENERATED_DIRS = ("architecture/views", "architecture/registries")
SKIP_PARTS = {".git", "__pycache__", ".venv", "node_modules"}
FILE_SUFFIX_KIND = {".md": "Doc", ".yaml": "Data", ".yml": "Data", ".json": "Data", ".toml": "Data", ".py": "Code"}


# ----------------------------------------------------------------------------- helpers
def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def clean(s: str) -> str:
    s = re.sub(r"\*\*|`", "", s)
    s = re.sub(r"\[(S\d+)\]", r"\1", s)  # keep the citation as plain text; deleting it broke sentences
    return norm_ws(s)


def first_sentence(s: str, limit: int = 110) -> str:
    s = clean(s)
    m = re.match(r"(.+?[.!?])(\s|$)", s)
    out = m.group(1) if m else s
    return out if len(out) <= limit else out[: limit - 1] + "…"


def split_frontmatter(text: str) -> Tuple[Optional[dict], str]:
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    try:
        return yaml.safe_load(text[4:end]) or {}, text[end + 5:]
    except yaml.YAMLError:
        return None, text


def md_tables(text: str) -> List[Tuple[List[str], List[List[str]]]]:
    """Return (header, rows) for each pipe table in text."""
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1]):
            head = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows, i = [], i + 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append((head, rows))
        else:
            i += 1
    return out


def md_sections(text: str) -> Dict[str, str]:
    """Map '## N.' section numbers to their text."""
    secs, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^## (\d+)\.", line)
        if m:
            if cur is not None:
                secs[cur] = "\n".join(buf)
            cur, buf = m.group(1), []
        else:
            buf.append(line)
    if cur is not None:
        secs[cur] = "\n".join(buf)
    return secs


def source_ids(text: str) -> List[str]:
    return sorted(set(re.findall(r"\bS(\d+)\b", text)), key=int)


def settled_ids(text: str) -> List[str]:
    """Open decisions a decision row closes, written as 'Settles OD-19' or 'Settles OD-1, OD-2'."""
    m = re.search(r"\bSettles (OD-\d+(?:\s*(?:,|and)\s*OD-\d+)*)", text, re.I)
    return re.findall(r"OD-\d+", m.group(1)) if m else []


# ----------------------------------------------------------------------------- graph
class Graph:
    def __init__(self, root: Path):
        self.root = root
        self.vocab = yaml.safe_load((root / GRAPH / "vocabulary.yaml").read_text(encoding="utf-8"))
        self.nodes: Dict[str, dict] = {}
        self.edges: List[dict] = []
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.inputs: Dict[str, str] = {}
        self.source_bodies: Dict[str, str] = {}

    # -- building
    def add_node(self, node: dict, where: str) -> None:
        nid = node.get("id")
        if not nid:
            self.errors.append(f"{where}: node without id: {node}")
            return
        if nid in self.nodes:
            self.errors.append(f"{where}: duplicate node id {nid} (first in {self.nodes[nid].get('_file')})")
            return
        node.setdefault("origin", "declared")
        node["_file"] = where
        self.nodes[nid] = node

    def add_edge(self, s: str, t: str, etype: str, where: str, status: str = "proposed",
                 origin: str = "declared", **attrs: Any) -> None:
        self.edges.append({"s": s, "t": t, "type": etype, "status": status, "origin": origin,
                           "_file": where, **attrs})

    def track(self, rel: str) -> None:
        p = self.root / rel
        if p.is_file():
            self.inputs[rel] = sha256_file(p)

    def load(self) -> "Graph":
        self._load_plan()
        self._load_ledgers()
        self._load_sources()
        self._load_prompts()
        self._load_register()
        for name in AUTHORED_FILES:
            self._load_authored(GRAPH / name)
        self._load_files()
        self._load_inventories()
        self._load_evidence()
        self._apply_settlements()
        self.track((GRAPH / "vocabulary.yaml").as_posix())
        self._validate()
        self._index()
        self._check_integrations()
        return self

    def _load_plan(self) -> None:
        p = self.root / "PLAN.md"
        if not p.is_file():
            return
        self.track("PLAN.md")
        secs = md_sections(p.read_text(encoding="utf-8"))
        where = "PLAN.md"

        def table(sec: str):
            t = md_tables(secs.get(sec, ""))
            return t[0] if t else ([], [])

        for row in table("2")[1]:
            if re.fullmatch(r"G\d+", row[0]):
                self.add_node({"id": row[0], "kind": "Goal", "title": first_sentence(row[1]), "status": "proposed",
                               "origin": "extracted", "statement": clean(row[1])}, where)
                for s in source_ids(row[2]):
                    self.add_edge(row[0], f"S{s}", "derives_from", where, origin="extracted")
        ng = re.search(r"\*\*Non-goals\*\*\n(.*?)(\n---|\n## )", secs.get("2", ""), re.S)
        if ng:
            items = re.findall(r"^- (.+(?:\n  .+)*)", ng.group(1), re.M)
            for i, item in enumerate(items, 1):
                self.add_node({"id": f"NG-{i}", "kind": "NonGoal", "title": first_sentence(item), "status": "proposed",
                               "origin": "extracted", "statement": clean(item)}, where)
        for row in table("3")[1]:
            pid = "PR-" + slug(clean(row[0]))
            self.add_node({"id": pid, "kind": "Principle", "title": clean(row[0]), "status": "proposed",
                           "origin": "extracted", "statement": clean(row[1])}, where)
        for row in table("9")[1]:
            m = re.match(r"\*\*(P\d+b?)\*\*\s*(.*)", row[0])
            if m:
                self.add_node({"id": m.group(1), "kind": "Phase", "title": clean(m.group(2)) or m.group(1),
                               "status": "proposed", "origin": "extracted", "work": clean(row[1]),
                               "done_when": clean(row[2]) if len(row) > 2 else ""}, where)
        for row in table("10")[1]:
            if re.fullmatch(r"A\d+", row[0]):
                self.add_node({"id": row[0], "kind": "Acceptance", "title": clean(row[1]), "status": "proposed",
                               "origin": "extracted", "proof": clean(row[2])}, where)
        for row in table("11")[1]:
            if re.fullmatch(r"OD-\d+", row[0]):
                self.add_node({"id": row[0], "kind": "OpenDecision", "title": clean(row[1]), "status": "open",
                               "origin": "extracted", "pick": clean(row[2]),
                               "alternatives": clean(row[3]) if len(row) > 3 else ""}, where)

    def _apply_settlements(self) -> None:
        """An accepted decision that supersedes an open decision closes it. The question is kept for history
        (status superseded, decided_by), and the decision inherits its affects and implies edges, so `impact`
        and consequence discovery keep working from the answer."""
        for e in list(self.edges):
            d, od = self.nodes.get(e["s"], {}), self.nodes.get(e["t"], {})
            if e["type"] != "supersedes" or d.get("kind") != "Decision" or od.get("kind") != "OpenDecision":
                continue  # a dangling endpoint is reported by _validate
            if d.get("status") != "accepted":
                continue
            od["status"], od["decided_by"] = "superseded", e["s"]
            for x in [x for x in self.edges if x["s"] == e["t"] and x["type"] in ("affects", "implies")]:
                attrs = {k: v for k, v in x.items() if k not in ("s", "t", "type", "status", "origin", "_file")}
                self.add_edge(e["s"], x["t"], x["type"], f"{x['_file']} (inherited from {e['t']})",
                              status=x["status"], origin="generated", **attrs)

    def _load_ledgers(self) -> None:
        d = self.root / "development/DECISIONS.md"
        if d.is_file():
            self.track("development/DECISIONS.md")
            text, seen = d.read_text(encoding="utf-8"), set()
            for head, rows in md_tables(text):
                for r in rows:
                    if re.fullmatch(r"D-\d+", r[0]):
                        seen.add(r[0])
                        st = "accepted" if r[2] == "accepted" else "proposed"
                        self.add_node({"id": r[0], "kind": "Decision", "title": first_sentence(r[3], 140), "status": st,
                                       "origin": "extracted", "authority": "owner" if st == "accepted" else "assistant",
                                       "statement": clean(r[3])}, "development/DECISIONS.md")
                        for s in source_ids(r[4]):
                            self.add_edge(r[0], f"S{s}", "derives_from", "development/DECISIONS.md", origin="extracted")
                        if st == "accepted":  # only an owner decision closes an open question
                            for od in settled_ids(r[3]):
                                self.add_edge(r[0], od, "supersedes", "development/DECISIONS.md", origin="extracted")
            self._rows_outside_tables("development/DECISIONS.md", text, r"D-\d+", seen)
        i = self.root / "development/IDEAS.md"
        if i.is_file():
            self.track("development/IDEAS.md")
            stmap = {"accepted": "accepted", "rejected": "rejected"}
            text, seen = i.read_text(encoding="utf-8"), set()
            for head, rows in md_tables(text):
                for r in rows:
                    if re.fullmatch(r"I-\d+", r[0]):
                        seen.add(r[0])
                        self.add_node({"id": r[0], "kind": "Idea", "title": first_sentence(r[3], 120),
                                       "status": stmap.get(r[5].split("(")[0].strip(), "proposed"), "origin": "extracted",
                                       "class": r[4], "plan": r[6]}, "development/IDEAS.md")
                        for s in source_ids(r[2]):
                            self.add_edge(r[0], f"S{s}", "derives_from", "development/IDEAS.md", origin="extracted")
            self._rows_outside_tables("development/IDEAS.md", text, r"I-\d+", seen)

    def _rows_outside_tables(self, rel: str, text: str, pattern: str, parsed: set) -> None:
        """A ledger row that the table parser cannot see would vanish from the graph: fail closed."""
        for rid in re.findall(r"^\|\s*(" + pattern + r")\s*\|", text, re.M):
            if rid not in parsed:
                self.errors.append(f"{rel}: row {rid} is outside its table (a blank line or a missing header "
                                   "splits the table), so the graph would drop it")

    def _load_sources(self) -> None:
        m = self.root / "sources/MANIFEST.json"
        if not m.is_file():
            return
        self.track("sources/MANIFEST.json")
        for e in json.loads(m.read_text(encoding="utf-8")):
            f = self.root / "sources" / e["file"]
            self.add_node({"id": e["id"], "kind": "Source", "title": e["file"], "status": "accepted",
                           "origin": "extracted", "authority": "owner" if e["kind"] == "owner-statement" else
                           ("assistant" if e["kind"] == "assistant-analysis" else "owner-forwarded"),
                           "path": f"sources/{e['file']}", "sha256": e["body_sha256"]}, "sources/MANIFEST.json")
            if f.is_file():
                text = f.read_text(encoding="utf-8")
                body = text.split("<!-- BEGIN VERBATIM BODY -->", 1)[-1].split("<!-- END VERBATIM BODY -->", 1)[0]
                body = body.strip("\n")
                self.source_bodies[e["id"]] = body
                if hashlib.sha256(body.encode("utf-8")).hexdigest() != e["body_sha256"]:
                    self.errors.append(f"sources/{e['file']}: body hash does not match MANIFEST.json")
            else:
                self.errors.append(f"sources/MANIFEST.json: missing file {e['file']}")

    def _load_prompts(self) -> None:
        for p in sorted((self.root / "prompts").glob("PROMPT-*.md")):
            meta, _ = split_frontmatter(p.read_text(encoding="utf-8"))
            if not meta:
                continue
            rel = p.relative_to(self.root).as_posix()
            self.add_node({"id": meta.get("x-id"), "kind": "Prompt", "title": meta.get("title", ""),
                           "status": "proposed", "origin": "extracted", "path": rel}, rel)
            src = (meta.get("x-text") or {}).get("source")
            if src:
                self.add_edge(meta.get("x-id"), src, "derives_from", rel, origin="extracted")

    def _load_register(self) -> None:
        p = self.root / "architecture/register/register.yaml"
        if not p.is_file():
            return
        rel = p.relative_to(self.root).as_posix()
        self.track(rel)
        for it in yaml.safe_load(p.read_text(encoding="utf-8"))["items"]:
            node = {"id": it["id"], "kind": "Claim", "title": it["statement"][:110], "statement": it["statement"],
                    "quote": it["quote"], "source": it["source"], "claim_kind": it["kind"],
                    "speaker": it["speaker"], "status": it.get("status", "proposed"), "origin": "inferred",
                    "authority": "model"}
            if it.get("x-reject-reason"):
                node["reject_reason"] = it["x-reject-reason"]
            self.add_node(node, rel)
            self.add_edge(it["id"], it["source"], "derives_from", rel, origin="extracted")
            body = self.source_bodies.get(it["source"])
            if body is not None and norm_ws(it["quote"]) not in norm_ws(body):
                self.errors.append(f"{rel}: {it['id']} quote not found in {it['source']}: {it['quote'][:60]!r}")

    def _load_authored(self, rel: Path) -> None:
        p = self.root / rel
        if not p.is_file():
            return
        r = rel.as_posix()
        self.track(r)
        doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        default_status = doc.get("edge_status", "proposed")
        for n in doc.get("nodes", []):
            self.add_node(dict(n), r)
        for e in doc.get("edges", []):
            if isinstance(e, list) and len(e) >= 3:
                attrs = dict(e[3]) if len(e) > 3 and isinstance(e[3], dict) else {}
                status = attrs.pop("status", default_status)
                origin = attrs.pop("origin", "declared")
                self.add_edge(e[0], e[2], e[1], r, status=status, origin=origin, **attrs)
            else:
                self.errors.append(f"{r}: bad edge {e!r} (expected [from, type, to, {{attrs}}])")

    def _iter_files(self):
        for p in sorted(self.root.rglob("*")):
            if not p.is_file() or p.suffix not in FILE_SUFFIX_KIND:
                continue
            rel = p.relative_to(self.root).as_posix()
            if SKIP_PARTS & set(p.relative_to(self.root).parts) or rel.startswith(GENERATED_DIRS):
                continue
            if rel == (GRAPH / "graph.json").as_posix():
                continue
            yield p, rel

    def _load_files(self) -> None:
        """Doc and Code nodes, Markdown links, x-documents. sef-implements: C-adapters, C-docs"""
        link_re = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s#]+)(?:#[^)]*)?\)")
        files = list(self._iter_files())
        for p, rel in files:
            self.add_node({"id": f"F:{rel}", "kind": FILE_SUFFIX_KIND[p.suffix], "title": rel, "status": "implemented",
                           "origin": "extracted", "path": rel, "sha256": sha256_file(p)}, rel)
        for p, rel in files:
            if p.suffix == ".md":
                text = p.read_text(encoding="utf-8")
                meta, body = split_frontmatter(text)
                for tgt in (meta or {}).get("x-documents", []) or []:
                    self.add_edge(f"F:{rel}", tgt, "documents", rel, origin="declared")
                for href in link_re.findall(text):
                    if re.match(r"[a-z]+:", href):
                        continue
                    target = (p.parent / href).resolve()
                    try:
                        trel = target.relative_to(self.root.resolve()).as_posix()
                    except ValueError:
                        continue
                    if f"F:{trel}" in self.nodes and trel != rel:
                        self.add_edge(f"F:{rel}", f"F:{trel}", "references", rel, status="implemented", origin="extracted")
            elif p.suffix == ".py":
                self._load_python(p, rel)

    def _load_python(self, p: Path, rel: str) -> None:
        """sef-implements: C-adapters"""
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except SyntaxError as exc:
            self.errors.append(f"{rel}: cannot parse: {exc}")
            return
        fid = f"F:{rel}"

        def tags(doc: Optional[str]) -> List[str]:
            m = re.search(r"sef-implements:\s*([^\n]+)", doc or "")
            return [t.strip() for t in m.group(1).split(",")] if m else []

        for t in tags(ast.get_docstring(tree)):
            self.add_edge(fid, t, "implements", rel, status="implemented", origin="extracted")
        # Top-level functions and classes, plus methods of top-level classes as Class.method.
        funcs: Dict[str, Tuple[ast.AST, Optional[str]]] = {}
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                funcs[n.name] = (n, None)
                if isinstance(n, ast.ClassDef):
                    for m in n.body:
                        if isinstance(m, ast.FunctionDef):
                            funcs[f"{n.name}.{m.name}"] = (m, n.name)
        for name, (node, _) in funcs.items():
            nid = f"PY:{rel}::{name}"
            self.add_node({"id": nid, "kind": "Function", "title": f"{name} ({rel}:{node.lineno})",
                           "status": "implemented", "origin": "extracted", "path": rel, "line": node.lineno}, rel)
            self.add_edge(nid, fid, "part_of", rel, status="implemented", origin="extracted")
            for t in tags(ast.get_docstring(node)):
                self.add_edge(nid, t, "implements", rel, status="implemented", origin="extracted")
        methods_by_name: Dict[str, List[str]] = defaultdict(list)
        for name, (_, cls) in funcs.items():
            if cls:
                methods_by_name[name.split(".", 1)[1]].append(name)
        for name, (node, cls) in funcs.items():
            if not isinstance(node, ast.FunctionDef):
                continue  # a class's calls belong to its methods
            called: Dict[str, str] = {}
            for sub in ast.walk(node):
                if not isinstance(sub, ast.Call):
                    continue
                f = sub.func
                if isinstance(f, ast.Name) and f.id in funcs and f.id != name:
                    called[f.id] = "extracted"
                elif isinstance(f, ast.Attribute):
                    owner = f.value.id if isinstance(f.value, ast.Name) else None
                    if cls and owner in ("self", "cls") and f"{cls}.{f.attr}" in funcs:
                        called.setdefault(f"{cls}.{f.attr}", "extracted")
                    elif len(methods_by_name.get(f.attr, [])) == 1:
                        called.setdefault(methods_by_name[f.attr][0], "inferred")  # unique method name; receiver type unknown
            for c in sorted(called):
                if c != name:
                    self.add_edge(f"PY:{rel}::{name}", f"PY:{rel}::{c}", "calls", rel, status="implemented", origin=called[c])
        local = {q.stem: q for q in p.parent.glob("*.py")}
        for sub in ast.walk(tree):
            mods = []
            if isinstance(sub, ast.Import):
                mods = [a.name.split(".")[-1] for a in sub.names]
            elif isinstance(sub, ast.ImportFrom) and sub.module:
                mods = [sub.module.split(".")[-1]]
            for m in mods:
                if m in local and local[m] != p:
                    trel = local[m].relative_to(self.root).as_posix()
                    self.add_edge(fid, f"F:{trel}", "calls", rel, status="implemented", origin="extracted")

    HELP_HDR = re.compile(r"^(Commands|Available Commands|COMMANDS|Subcommands|Sub-commands|[A-Z][\w &-]* Commands)\s*:?\s*$")
    HELP_CMD = re.compile(r"^ {2,4}([a-z][\w-]*)(?:\|[\w-]+)?(?:,\s*[\w-]+)*(?=\s|$)")

    @classmethod
    def parse_help(cls, text: str, tool: str) -> List[str]:
        """Extract subcommand names from a CLI's --help output (the upstream inventory).

        sef-implements: C-adapters
        """
        if tool == "git-worktree":
            return sorted(set(re.findall(r"git worktree (\w+)", text)))
        cmds, on, indent = [], False, None
        for line in text.splitlines():
            if cls.HELP_HDR.match(line.strip()) and not line.startswith(" "):
                on, indent = True, None
                continue
            if on:
                if line.strip() and not line.startswith(" "):
                    on, indent = bool(cls.HELP_HDR.match(line.strip())), None
                    continue
                m = cls.HELP_CMD.match(line)
                if not m:
                    continue
                lead = len(line) - len(line.lstrip(" "))
                if indent is None:
                    indent = lead          # the first command fixes the block's indent
                if lead == indent and m.group(1) not in cmds:
                    cmds.append(m.group(1))
        return cmds

    def _load_inventories(self) -> None:
        """sef-implements: C-adapters, C-opreg"""
        inv = self.root / GRAPH / "inventories"
        self.inventory: Dict[str, Tuple[str, List[str]]] = {}
        for f in sorted(inv.glob("*.help.txt")) if inv.is_dir() else []:
            rel = f.relative_to(self.root).as_posix()
            tool, _, ver = f.name[: -len(".help.txt")].partition("@")
            cmds = self.parse_help(f.read_text(encoding="utf-8", errors="replace"), tool)
            self.inventory[f"T-{tool}"] = (ver, cmds)
            for c in cmds:
                self.add_node({"id": f"OP:{tool}:{c}", "kind": "Operation", "title": f"{tool} {c}", "status": "implemented",
                               "origin": "extracted", "set": "upstream-inventory", "mutates": "unknown",
                               "purpose": f"Listed in {tool} {ver} --help", "tool": f"T-{tool}", "version": ver}, rel)
                self.add_edge(f"OP:{tool}:{c}", f"T-{tool}", "part_of", rel, status="implemented", origin="extracted")

    def _check_integrations(self) -> None:
        """Integrated operations must exist in the pinned tool's extracted inventory (S7 Scenario H).

        sef-implements: C-opreg
        """
        self.integration_gaps: List[str] = []
        for nid, n in self.nodes.items():
            if n.get("kind") != "Operation" or n.get("set") != "integrated":
                continue
            tool, cmd, ver = n.get("tool"), n.get("upstream_command"), str(n.get("version", ""))
            if not cmd or cmd == "unverified":
                self.integration_gaps.append(f"{nid}: upstream command unverified ({tool} not installed or not inventoried)")
                continue
            have = self.inventory.get(tool)
            if not have:
                self.integration_gaps.append(f"{nid}: no inventory for {tool}")
            elif have[0] != ver:
                self.integration_gaps.append(f"{nid}: pinned {tool} {ver} but inventory is {have[0]}")
            elif cmd.split()[0] not in have[1]:
                self.integration_gaps.append(f"{nid}: '{cmd}' not in {tool} {ver} inventory")

    def _load_evidence(self) -> None:
        p = self.root / GRAPH / "evidence.yaml"
        if not p.is_file():
            return
        rel = p.relative_to(self.root).as_posix()
        for ev in (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("evidence", []):
            stale = []
            for path, h in (ev.get("subjects") or {}).items():
                f = self.root / path
                if not f.is_file() or sha256_file(f) != h:
                    stale.append(path)
            node = {"id": ev["id"], "kind": "Evidence", "title": ev.get("title", ev["cmd"][:80]), "status": "recorded",
                    "origin": "observed", "cmd": ev["cmd"], "exit": ev["exit"], "subjects": ev.get("subjects", {}),
                    "ran_at": ev.get("ran_at"), "fresh": not stale, "stale_subjects": stale,
                    "evidence_kind": ev.get("kind", "test")}
            self.add_node(node, rel)
            for t in ev.get("validates", []):
                self.add_edge(ev["id"], t, "validates", rel, status="recorded", origin="observed")
            for path in ev.get("subjects", {}):
                if f"F:{path}" in self.nodes:
                    self.add_edge(ev["id"], f"F:{path}", "observes", rel, status="recorded", origin="observed")

    # -- validation (closed world: anything not declared valid is an error)
    def _validate(self) -> None:
        V = self.vocab
        kinds, etypes = V["node_kinds"], V["edge_types"]
        statuses, origins = set(V["statuses"]), set(V["origins"])
        for nid, n in self.nodes.items():
            k = n.get("kind")
            if k not in kinds:
                self.errors.append(f"{n['_file']}: {nid} has unknown kind {k!r}")
                continue
            if n.get("status") not in statuses:
                self.errors.append(f"{n['_file']}: {nid} has unknown status {n.get('status')!r}")
            if n.get("origin") not in origins:
                self.errors.append(f"{n['_file']}: {nid} has unknown origin {n.get('origin')!r}")
            if not n.get("title"):
                self.errors.append(f"{n['_file']}: {nid} has no title")
            for f in kinds[k].get("required", []):
                if n.get(f) in (None, "", []):
                    self.errors.append(f"{n['_file']}: {nid} ({k}) is missing required field {f!r}")
            if k == "Operation" and n.get("set") not in V["operation_sets"]:
                self.errors.append(f"{n['_file']}: {nid} has unknown operation set {n.get('set')!r}")
            if k == "Tool" and n.get("verdict") not in V["tool_verdicts"]:
                self.errors.append(f"{n['_file']}: {nid} has unknown tool verdict {n.get('verdict')!r}")
            if k == "Consequence" and n.get("class") not in V["consequence_classes"]:
                self.errors.append(f"{n['_file']}: {nid} has unknown consequence class {n.get('class')!r}")
            if n.get("covered_by") and n["covered_by"] not in self.nodes:
                self.errors.append(f"{n['_file']}: {nid} covered_by {n['covered_by']!r} does not exist")
            # Only the owner accepts. An authored node marked accepted must name an accepted decision.
            if n.get("status") == "accepted" and n.get("origin") == "declared":
                d = self.nodes.get(n.get("accepted_by", ""))
                if not d or d.get("kind") != "Decision" or d.get("status") != "accepted":
                    self.errors.append(f"{n['_file']}: {nid} is marked accepted without accepted_by naming an accepted D-### decision")
        for e in self.edges:
            where = f"{e['_file']}: edge {e['s']} --{e['type']}--> {e['t']}"
            spec = etypes.get(e["type"])
            if spec is None:
                self.errors.append(f"{where}: unknown relationship type")
                continue
            if e["status"] not in statuses:
                self.errors.append(f"{where}: unknown status {e['status']!r}")
            if e["origin"] not in origins:
                self.errors.append(f"{where}: unknown origin {e['origin']!r}")
            s, t = self.nodes.get(e["s"]), self.nodes.get(e["t"])
            if s is None or t is None:
                self.errors.append(f"{where}: endpoint does not exist ({e['s'] if s is None else e['t']})")
                continue
            if "*" not in spec["from"] and s["kind"] not in spec["from"]:
                self.errors.append(f"{where}: {s['kind']} may not be the source of {e['type']}")
            if "*" not in spec["to"] and t["kind"] not in spec["to"]:
                self.errors.append(f"{where}: {t['kind']} may not be the target of {e['type']}")
            if e.get("resolved_by") and e["resolved_by"] not in self.nodes:
                self.errors.append(f"{where}: resolved_by {e['resolved_by']!r} does not exist")
            if e["type"] == "implies" and "class" not in e and t["kind"] != "Consequence":
                self.warnings.append(f"{where}: implies edge to a non-Consequence should carry a class")

    def _index(self) -> None:
        self.out: Dict[str, List[dict]] = defaultdict(list)
        self.inn: Dict[str, List[dict]] = defaultdict(list)
        for e in self.edges:
            if e["s"] in self.nodes and e["t"] in self.nodes:
                self.out[e["s"]].append(e)
                self.inn[e["t"]].append(e)

    # -- serialisation
    def to_json(self) -> dict:
        nodes = [{k: v for k, v in n.items() if not k.startswith("_")} for _, n in sorted(self.nodes.items())]
        edges = sorted(({k: v for k, v in e.items() if not k.startswith("_")} for e in self.edges),
                       key=lambda e: (e["s"], e["type"], e["t"]))
        return {"meta": {"vocabulary": self.vocab.get("version"), "inputs": dict(sorted(self.inputs.items())),
                         "counts": {"nodes": len(nodes), "edges": len(edges)}},
                "nodes": nodes, "edges": edges}

    # ------------------------------------------------------------------ queries
    def label(self, nid: str) -> str:
        n = self.nodes.get(nid, {})
        return f"{nid} — {n.get('title', '?')} [{n.get('kind', '?')}, {n.get('status', '?')}]"

    def why(self, nid: str, depth: int = 6) -> List[Tuple[int, str, str]]:
        """Explain why nid exists: follow edges whose 'why' direction points to a reason."""
        spec = self.vocab["edge_types"]
        seen, out, q = {nid}, [], deque([(nid, 0)])
        while q:
            cur, d = q.popleft()
            if d >= depth:
                continue
            steps = [(e, e["t"]) for e in self.out[cur] if spec[e["type"]]["why"] in ("forward", "forward_leaf")]
            steps += [(e, e["s"]) for e in self.inn[cur] if spec[e["type"]]["why"] in ("reverse", "reverse_leaf")]
            claims = 0
            for e, nxt in sorted(steps, key=lambda x: x[1]):
                if nxt in seen:
                    continue
                kind = self.nodes[nxt]["kind"]
                if kind in ("Code", "Function", "Doc", "Data") and self.nodes[cur]["kind"] not in ("Code", "Function"):
                    continue  # files explain nothing about intent
                if kind == "Claim":
                    claims += 1
                    if claims > 3:
                        continue
                seen.add(nxt)
                out.append((d + 1, f"{cur} --{e['type']}--> {nxt}" if e["s"] == cur else f"{nxt} --{e['type']}--> {cur}", nxt))
                if kind not in ("Source", "Claim") and not spec[e["type"]]["why"].endswith("_leaf"):
                    q.append((nxt, d + 1))
        return out

    IMPACT_REASON = {"documents": "doc may be stale", "validates": "evidence must be re-run",
                     "consumes": "consumer affected", "requires": "dependent affected", "implements": "implementation affected",
                     "derives_from": "derived item to review", "refines": "refinement to review", "extends": "extension to review",
                     "owns": "owner notified", "part_of": "container changed", "constrains": "constrained item to recheck",
                     "affects": "affected", "implies": "implied responsibility to recheck", "contradicts": "conflict to resolve",
                     "calls": "caller affected", "observes": "observation stale", "fulfills": "fulfiller to recheck",
                     "produces": "product must be regenerated", "references": "reference may be stale", "enables": "enabled item to recheck"}

    def impact(self, nid: str, depth: int = 3) -> List[Tuple[int, str, str, str]]:
        """What is affected if nid changes, following each relation's impact rule."""
        spec = self.vocab["edge_types"]
        seen, out, q = {nid}, [], deque([(nid, 0)])
        while q:
            cur, d = q.popleft()
            if d >= depth:
                continue
            nxts = []
            for e in self.inn[cur]:
                rule = spec[e["type"]]["impact"]
                if rule in ("target_to_source", "flag") or (rule == "weak" and d == 0):
                    nxts.append((e, e["s"]))
            for e in self.out[cur]:
                rule = spec[e["type"]]["impact"]
                if rule in ("source_to_target", "flag") or (rule == "origin_only" and d == 0):
                    nxts.append((e, e["t"]))
            for e, nxt in nxts:
                if nxt in seen or self.nodes[nxt]["kind"] in ("Source", "Claim"):
                    continue
                seen.add(nxt)
                out.append((d + 1, nxt, self.IMPACT_REASON.get(e["type"], e["type"]),
                            f"{e['s']} --{e['type']}--> {e['t']}"))
                if spec[e["type"]]["impact"] not in ("weak", "origin_only"):
                    q.append((nxt, d + 1))
        return out

    def context(self, nid: str, budget: int = 30) -> List[Tuple[str, str, str]]:
        """Bounded context package: direct relations first (by priority), then what direct dependencies need."""
        spec = self.vocab["edge_types"]
        cands: Dict[str, Tuple[int, int, str]] = {}

        def consider(other: str, e: dict, dist: int, via: str = ""):
            if other == nid or self.nodes[other]["kind"] in ("Claim", "Function", "Source"):
                return
            pri = spec[e["type"]]["context"]
            if pri == 0:
                return
            rel = e["type"] if e["s"] in (nid, via) else f"{e['type']} (inverse)"
            if via:
                rel = f"via {via}: {rel}"
            key = (dist, -pri)
            if other not in cands or key < cands[other][:2]:
                cands[other] = (dist, -pri, rel)

        for e in self.out[nid]:
            consider(e["t"], e, 1)
        for e in self.inn[nid]:
            consider(e["s"], e, 1)
        deps = [e["t"] for e in self.out[nid] if e["type"] in ("requires", "consumes", "implements")]
        for d in deps:  # second hop only through dependencies: the contracts and components they need
            for e in self.out[d]:
                if e["type"] in ("requires", "consumes") and spec[e["type"]]["context"] == 3:
                    consider(e["t"], e, 2, via=d)
        ranked = sorted(cands.items(), key=lambda kv: (kv[1][0], kv[1][1], kv[0]))[:budget]
        return [(k, v[2], self.nodes[k]["kind"]) for k, v in ranked]

    def ladder(self, nid: str) -> Tuple[str, Dict[str, bool]]:
        n = self.nodes[nid]
        inn = self.inn[nid]
        ok = {
            "authored": any(e["type"] == "documents" for e in inn),
            "implemented": any(e["type"] == "implements" and self.nodes[e["s"]]["kind"] in ("Code", "Function") for e in inn),
            "integrated": any(self.nodes[o]["kind"] == "Operation" and self.nodes[o]["status"] == "implemented"
                              for o in [e["s"] for e in inn if e["type"] == "implements"] +
                              [e["t"] for e in self.out[nid] if e["type"] == "owns"]),
            "verified": any(e["type"] == "validates" and self.nodes[e["s"]]["kind"] == "Evidence"
                            and self.nodes[e["s"]]["exit"] == 0 and self.nodes[e["s"]]["fresh"] for e in inn),
            "compatible": any(e["type"] == "validates" and self.nodes[e["s"]].get("evidence_kind") == "compatibility"
                              and self.nodes[e["s"]]["exit"] == 0 and self.nodes[e["s"]]["fresh"] for e in inn),
            "accepted": bool(n.get("accepted_by")) and self.nodes.get(n["accepted_by"], {}).get("status") == "accepted",
        }
        level = "none"
        for step in self.vocab["completion_ladder"]:  # non-compensatory: stop at the first missing rung
            if not ok[step]:
                break
            level = step
        return level, ok

    def gaps(self) -> Dict[str, List[str]]:
        g: Dict[str, List[str]] = defaultdict(list)
        N = self.nodes
        for nid, n in sorted(N.items()):
            k = n["kind"]
            inn, out = self.inn[nid], self.out[nid]
            if k == "Requirement":
                if n.get("cross_cutting"):
                    if not any(e["type"] == "constrains" for e in out):
                        g["cross-cutting requirement that constrains nothing"].append(nid)
                elif not any(e["type"] == "fulfills" for e in inn):
                    g["requirement nothing fulfills"].append(nid)
                if not any(e["type"] == "refines" and N[e["t"]]["kind"] == "Goal" for e in out) and not n.get("cross_cutting"):
                    g["requirement not tied to a goal"].append(nid)
            elif k == "Goal" and not any(e["type"] == "refines" for e in inn):
                g["goal with no requirement"].append(nid)
            elif k == "Component":
                if not any(e["type"] == "fulfills" for e in out):
                    g["component with no requirement (why does it exist?)"].append(nid)
                if not any(e["type"] == "documents" for e in inn):
                    g["component not documented"].append(nid)
            elif k == "Contract":
                if not any(e["type"] in ("consumes", "implements") for e in inn):
                    g["contract nobody consumes or implements"].append(nid)
                if not any(e["type"] == "validates" for e in inn):
                    g["contract with no validation"].append(nid)
            elif k == "Operation":
                if not any(e["type"] == "owns" for e in inn) and n.get("set") != "upstream-inventory":
                    g["operation with no owning component"].append(nid)
                if n["status"] == "implemented" and n.get("set") != "upstream-inventory" and not any(e["type"] == "documents" for e in inn):
                    g["implemented operation not documented"].append(nid)
            elif k == "Evidence":
                if not n["fresh"]:
                    g["stale evidence (subject changed since it ran)"].append(f"{nid}: {', '.join(n['stale_subjects'])}")
                if n["exit"] != 0:
                    g["failing evidence"].append(nid)
            elif k == "Claim" and n["claim_kind"] == "requirement" and n["status"] != "rejected":
                if not any(e["type"] == "derives_from" and N[e["s"]]["kind"] == "Requirement" for e in inn):
                    g["source requirement claim not consolidated into a requirement"].append(nid)
            elif k == "OpenDecision" and n["status"] == "open":
                blocked = [e["t"] for e in out if e["type"] == "affects"]
                if blocked:
                    g["open decision affecting design"].append(f"{nid} → {', '.join(blocked)}")
            elif k == "Risk" and n["status"] != "rejected":
                g["open risk"].append(f"{nid} ({n['severity']})")
            elif k == "Consequence" and n["class"] == "necessary" and not any(e["type"] in ("fulfills", "implements") for e in inn):
                if not n.get("covered_by"):
                    g["necessary consequence with no owner yet"].append(nid)
            if n.get("status") in ("accepted",):
                for e in out:
                    if e["type"] == "requires" and N[e["t"]]["status"] in ("proposed", "open"):
                        g["accepted item requires an unaccepted one"].append(f"{nid} → {e['t']}")
        for e in self.edges:
            if e["type"] != "contradicts":
                continue
            r = N.get(e.get("resolved_by", ""), {})
            if r.get("kind") == "Decision" and r.get("status") == "accepted":
                continue  # settled by the owner
            if r:
                g["contradiction with a proposed settlement, awaiting owner decision"].append(f"{e['s']} ↔ {e['t']} (→ {e['resolved_by']}, {r['status']})")
            else:
                g["unresolved contradiction"].append(f"{e['s']} ↔ {e['t']}")
        g["integrated operation not verified against its tool inventory"] = list(self.integration_gaps)
        return {k: v for k, v in g.items() if v}


# ----------------------------------------------------------------------------- generation
def mermaid(g: Graph, ids: List[str], types: Optional[set] = None, direction: str = "LR") -> str:
    idset = set(ids)
    def mid(x: str) -> str:
        return re.sub(r"[^A-Za-z0-9_]", "_", x)
    lines = [f"```mermaid", f"flowchart {direction}"]
    for i in ids:
        t = g.nodes[i]["title"].replace('"', "'")
        t = t if len(t) <= 38 else t[:37] + "…"
        lines.append(f'  {mid(i)}["{i}<br/>{t}"]')
    for e in sorted(g.edges, key=lambda e: (e["s"], e["type"], e["t"])):
        if e["s"] in idset and e["t"] in idset and (types is None or e["type"] in types):
            arrow = "-.->" if e["status"] in ("proposed", "open") else "-->"
            lines.append(f"  {mid(e['s'])} {arrow}|{e['type']}| {mid(e['t'])}")
    lines.append("```")
    return "\n".join(lines)


class FrontmatterDumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def frontmatter(title: str, desc: str, documents: Optional[List[str]] = None, typ: str = "View") -> str:
    fm = {"type": typ, "title": title, "description": desc, "tags": ["sef", "generated"], "status": "draft",
          "generated": True, "verified": False}
    if documents:
        fm["x-documents"] = documents
    return "---\n" + yaml.dump(fm, Dumper=FrontmatterDumper, sort_keys=False, allow_unicode=True) + "---\n\n"


GEN_NOTE = "> Generated by `tools/sef_graph.py compile` from the authored records. Do not edit; edit the records.\n\n"


def table(rows: List[List[str]], head: List[str]) -> str:
    esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def of_kind(g: Graph, *kinds: str) -> List[str]:
    return sorted(i for i, n in g.nodes.items() if n["kind"] in kinds)


def generate(g: Graph) -> Dict[str, str]:
    """Return {relative path: content} for every generated view and registry."""
    V, N, files = g.vocab, g.nodes, {}
    outs = lambda i, t: [e["t"] for e in g.out[i] if e["type"] == t]
    ins = lambda i, t: [e["s"] for e in g.inn[i] if e["type"] == t]

    # Semantic view: the vocabulary in human form (deliverable 4)
    rows = [[k, v["view"], ", ".join(v.get("required", [])) or "—", v["about"]] for k, v in V["node_kinds"].items()]
    erows = [[k, v["domain"], ", ".join(v["from"]), ", ".join(v["to"]), v["impact"], v["why"], v["context"],
              "yes" if v.get("transitive") else "no", v["about"]] for k, v in V["edge_types"].items()]
    files["architecture/views/vocabulary.md"] = (
        frontmatter("Graph vocabulary (generated)", "Node kinds and relationship types of the SEF graph.",
                    ["F:architecture/graph/vocabulary.yaml"]) + "# Graph vocabulary\n\n" + GEN_NOTE +
        f"Vocabulary version {V['version']}. Source: `architecture/graph/vocabulary.yaml`.\n\n## Node kinds\n\n" +
        table(rows, ["Kind", "View", "Required fields", "Meaning"]) + "\n## Relationship types\n\n"
        "Read each row as `<from> <type> <to>`. *Impact*: which way a change travels. *Why*: which way answers "
        "\"why does this exist?\". *Context*: priority when assembling an agent's context (3 high).\n\n" +
        table(erows, ["Type", "Domain", "From", "To", "Impact", "Why", "Context", "Transitive", "Meaning"]) +
        "\n## Origins and authority (highest first)\n\n" +
        table([[k, v["rank"], v["about"]] for k, v in V["origins"].items()], ["Origin", "Rank", "Meaning"]))

    # Intent view
    reqs, goals = of_kind(g, "Requirement"), of_kind(g, "Goal")
    files["architecture/views/intent.md"] = (
        frontmatter("Intent view (generated)", "Goals and the requirements that refine them.") + "# Intent view\n\n" + GEN_NOTE +
        mermaid(g, goals + [r for r in reqs if not N[r].get("cross_cutting")], {"refines"}) +
        "\n\nCross-cutting requirements (they constrain components instead of being fulfilled by one): " +
        ", ".join(f"`{r}`" for r in reqs if N[r].get("cross_cutting")) + ".\n")

    # Architecture view
    comps, ks = of_kind(g, "Component"), of_kind(g, "Contract")
    files["architecture/views/architecture.md"] = (
        frontmatter("Architecture view (generated)", "Components, contracts and how they connect.") + "# Architecture view\n\n" + GEN_NOTE +
        "## Components and dependencies\n\n" + mermaid(g, comps, {"requires", "consumes", "produces"}) +
        "\n\n## Components and contracts\n\n" + mermaid(g, comps + ks, {"owns", "consumes", "produces", "implements"}) + "\n")

    # Tool and operation view
    ops = of_kind(g, "Operation")
    pub = [o for o in ops if N[o]["set"] in ("public", "internal")]
    files["architecture/views/operations.md"] = (
        frontmatter("Tool and operation view (generated)", "Which component owns which operation.") + "# Tool and operation view\n\n" + GEN_NOTE +
        mermaid(g, comps + pub, {"owns"}) + "\n\nUpstream tools and the operations SEF integrates are listed in "
        "[the tool registry](../registries/tools.md) and [the operation registry](../registries/operations.md).\n")

    # Planning view
    phases = of_kind(g, "Phase")
    files["architecture/views/planning.md"] = (
        frontmatter("Planning view (generated)", "Phases, their prerequisites and what each proves.") + "# Planning view\n\n" + GEN_NOTE +
        "## Phase order\n\n" + mermaid(g, phases, {"requires"}, "TB") + "\n\n## What each phase proves\n\n" +
        table([[p, N[p]["title"], ", ".join(outs(p, "fulfills")) or "—", ", ".join(outs(p, "requires")) or "—",
                ", ".join(ins(p, "affects")) or "—"] for p in phases],
              ["Phase", "Title", "Proves (acceptance)", "Requires", "Open decisions affecting it"]))

    # Evidence view + ladder
    evs = of_kind(g, "Evidence")
    lrows = []
    for c in comps:
        level, ok = g.ladder(c)
        lrows.append([c, N[c]["title"], level] + ["yes" if ok[s] else "no" for s in V["completion_ladder"]])
    files["architecture/views/evidence.md"] = (
        frontmatter("Evidence view (generated)", "Evidence records and each component's completion ladder.") + "# Evidence view\n\n" + GEN_NOTE +
        "## Evidence records\n\n" + table([[e, N[e]["cmd"], N[e]["exit"], "fresh" if N[e]["fresh"] else "STALE: " + ", ".join(N[e]["stale_subjects"]),
                                            ", ".join(outs(e, "validates")), N[e].get("ran_at", "")] for e in evs],
                                          ["ID", "Command", "Exit", "Freshness", "Validates", "Ran at"]) +
        "\n## Completion ladder (non-compensatory: the level is the last rung before the first missing one)\n\n" +
        table(lrows, ["Component", "Title", "Level"] + V["completion_ladder"]))

    # Documentation view
    docs = [d for d in of_kind(g, "Doc") if g.out[d] and any(e["type"] == "documents" for e in g.out[d])]
    files["architecture/views/documentation.md"] = (
        frontmatter("Documentation view (generated)", "Which document explains which node.") + "# Documentation view\n\n" + GEN_NOTE +
        table([[d.replace("F:", ""), ", ".join(outs(d, "documents"))] for d in docs], ["Document", "Documents"]) +
        "\nAn impact query on any node lists these documents as possibly stale when the node changes.\n")

    # Code view
    code = [c for c in of_kind(g, "Code") if c.startswith("F:tools/")]
    fns = [f for f in of_kind(g, "Function") if f.startswith("PY:tools/")]
    impl = [[e["s"].replace("PY:", "").replace("F:", ""), e["t"]] for e in g.edges if e["type"] == "implements" and N[e["s"]]["kind"] in ("Code", "Function")]
    files["architecture/views/code.md"] = (
        frontmatter("Code view (generated)", "Code extracted from tools/ with ast, and what it implements.") + "# Code view\n\n" + GEN_NOTE +
        f"Extracted: {len(code)} modules, {len(fns)} functions, "
        f"{sum(1 for e in g.edges if e['type'] == 'calls')} call edges. Origin `extracted` (deterministic).\n\n"
        "## Declared implementation links (from `sef-implements:` docstring tags)\n\n" + table(impl, ["Code", "Implements"]))

    # Knowledge view
    claims = of_kind(g, "Claim")
    by = defaultdict(lambda: defaultdict(int))
    for c in claims:
        by[N[c]["source"]][N[c]["claim_kind"]] += 1
    ck = sorted({N[c]["claim_kind"] for c in claims})
    concepts = of_kind(g, "Concept")
    files["architecture/views/knowledge.md"] = (
        frontmatter("Knowledge view (generated)", "Register claims by source and kind; concepts.") + "# Knowledge view\n\n" + GEN_NOTE +
        "## Register claims by source\n\n" + table([[s] + [by[s][k] for k in ck] + [sum(by[s].values())] for s in sorted(by, key=lambda x: int(x[1:]))],
                                                   ["Source"] + ck + ["Total"]) +
        "\n## Concepts\n\n" + (mermaid(g, concepts, {"complements", "refines", "enables", "contradicts"}) if concepts else "None yet.") +
        "\n\n## Cross-source tensions\n\n" +
        table([[e["s"], e["type"], e["t"], e.get("note", "")] for e in g.edges if e["type"] in ("contradicts", "supersedes", "refines")
               and N[e["s"]]["kind"] == "Claim"], ["From", "Relation", "To", "Note"]))

    # Registries (deliverable 8 generated side)
    rrows = []
    for r in reqs:
        claims_r = [e["t"] for e in g.out[r] if e["type"] == "derives_from" and N[e["t"]]["kind"] == "Claim"]
        owner = any(N[c]["speaker"] == "owner" for c in claims_r)
        rrows.append([r, N[r]["statement"], ", ".join(outs(r, "refines")) or ("cross-cutting" if N[r].get("cross_cutting") else "—"),
                      ", ".join(ins(r, "fulfills")) or ", ".join(ins(r, "constrains")) or "—", len(claims_r), "yes" if owner else "no"])
    files["architecture/registries/requirements.md"] = (
        frontmatter("Requirement registry (generated)", "Canonical requirements, what fulfills them, and their evidence base.", typ="Registry") +
        "# Requirement registry\n\n" + GEN_NOTE + table(rrows, ["ID", "Statement", "Goal", "Fulfilled by", "Claims", "Owner words"]))
    files["architecture/registries/components.md"] = (
        frontmatter("Component registry (generated)", "Components, responsibilities, contracts, operations.", typ="Registry") +
        "# Component registry\n\n" + GEN_NOTE + table(
            [[c, N[c]["title"], N[c]["responsibility"], ", ".join(outs(c, "fulfills")), ", ".join(x for x in outs(c, "owns") if N[x]["kind"] == "Contract"),
              ", ".join(outs(c, "requires")) or "—", g.ladder(c)[0]] for c in comps],
            ["ID", "Name", "Responsibility", "Fulfills", "Owns contracts", "Requires", "Ladder"]) +
        "\n## Contracts\n\n" + table([[k, N[k]["title"], N[k]["governs"], ", ".join(ins(k, "owns")) or "—",
                                       ", ".join(ins(k, "consumes")) or "—", ", ".join(ins(k, "produces")) or "—"] for k in ks],
                                     ["ID", "Name", "Governs", "Owner", "Consumers", "Producers"]))
    orows = [[o, N[o].get("command", "—"), N[o]["set"], N[o]["status"], "yes" if N[o]["mutates"] else "no", N[o]["purpose"],
              ", ".join(ins(o, "owns")) or "—", N[o].get("tool", "—"), N[o].get("version", "—")] for o in ops]
    files["architecture/registries/operations.md"] = (
        frontmatter("Operation registry (generated)", "SEF and integrated operations in the five sets of S7 section 9.", typ="Registry") +
        "# Operation registry\n\n" + GEN_NOTE + "Sets: " + "; ".join(f"**{k}**: {v}" for k, v in V["operation_sets"].items()) + "\n\n" +
        table(orows, ["ID", "Command", "Set", "Status", "Mutates", "Purpose", "Owner", "Tool", "Version"]))
    tools = of_kind(g, "Tool")
    files["architecture/registries/tools.md"] = (
        frontmatter("Tool registry (generated)", "Upstream and local tools with SEF's verdict.", typ="Registry") +
        "# Tool registry\n\n" + GEN_NOTE + table(
            [[t, N[t]["title"], N[t]["role"], N[t]["verdict"], N[t].get("installed", "—"), N[t].get("upstream", "—"),
              N[t].get("checked", "—"), N[t].get("note", "")] for t in tools],
            ["ID", "Tool", "Role", "Verdict", "Installed here", "Upstream (gh api)", "Checked", "Note"]))
    regs = of_kind(g, "Registry")
    files["architecture/registries/registries.md"] = (
        frontmatter("Registry of registries (generated)", "Each S7 registry and where its truth lives.", typ="Registry") +
        "# Registry of registries\n\n" + GEN_NOTE + table(
            [[r, N[r]["title"], N[r]["source_of_truth"], N[r].get("form", "—"), N[r].get("view", "—"), N[r]["status"]] for r in regs],
            ["ID", "Registry", "Source of truth", "Form", "Generated view", "Status"]))
    files["architecture/registries/register.md"] = (
        frontmatter("Consolidated register (generated)", "Every register claim with its verified quote.", typ="Registry") +
        "# Consolidated register\n\n" + GEN_NOTE +
        "Claims extracted per source by a local model; every quote was located in its source by code. "
        "`statement` is the model's summary (inferred); `quote` is the source's own words (explicit).\n\n" +
        table([[c, N[c]["speaker"], N[c]["claim_kind"], N[c]["statement"], N[c]["quote"][:140],
                ", ".join(ins(c, "derives_from")) or "—", N[c]["status"]] for c in claims],
              ["ID", "Speaker", "Kind", "Statement (inferred)", "Quote (explicit)", "Consolidated into", "Status"]))
    files["architecture/views/queries.md"] = query_view(g)
    return files


def clip(text: str, n: int = 40) -> str:
    lines = text.splitlines()
    return "\n".join(lines[:n] + ([f"… {len(lines) - n} more lines (run the command for all)"] if len(lines) > n else []))


def query_view(g: Graph) -> str:
    """The eleven questions of S7 section 24, answered from the compiled graph (deliverable 5, demonstration)."""
    N = g.nodes
    ins = lambda i, t: [e["s"] for e in g.inn[i] if e["type"] == t]
    outs = lambda i, t: [e["t"] for e in g.out[i] if e["type"] == t]
    code_kinds = ("Code", "Function")
    sec = []

    def q(num: int, question: str, cmd: str, body: str, note: str = "") -> None:
        sec.append(f"## Q{num}. {question}\n\n`python3 tools/sef_graph.py {cmd}`\n\n```text\n{body}\n```\n" + (f"\n{note}\n" if note else ""))

    q(1, "Why does this component exist?", "why C-compiler", clip(render_why(g, "C-compiler"), 30),
      "Read top-down: the component fulfills requirements; each requirement refines a goal and derives from source claims "
      "whose quotes were found in the source by code. `needed by` lines are dependents, shown but not used as reasons.")
    req_lines = [f"{r}: {N[r]['statement']}  (goal: {', '.join(outs(r, 'refines')) or 'cross-cutting'})" for r in outs("C-kernel", "fulfills")]
    req_lines += [f"constrained by {c}: {N[c]['title']}" for c in ins("C-kernel", "constrains")]
    q(2, "Which requirement does it fulfill?", "show C-kernel", "\n".join(req_lines))
    k = N["K-graph"]
    q(3, "What does this schema actually mean?", "show K-graph",
      "\n".join([g.label("K-graph"), f"governs: {k['governs']}", f"owner: {', '.join(ins('K-graph', 'owns'))}",
                 f"producers: {', '.join(ins('K-graph', 'produces')) or '—'}", f"consumers: {', '.join(ins('K-graph', 'consumes')) or '—'}",
                 f"meaning of its terms: architecture/graph/vocabulary.yaml (version {g.vocab['version']}, "
                 f"{len(g.vocab['node_kinds'])} node kinds, {len(g.vocab['edge_types'])} relationship types)"]),
      "The schema's meaning is the vocabulary: every relationship type states its direction, what a change propagates "
      "(impact), what answers 'why' and its context priority. See [the vocabulary view](vocabulary.md).")
    cons = ins("K-vocabulary", "consumes")
    rows = []
    for c in cons:
        impl = sorted(x for x in ins(c, "implements") if N[x]["kind"] in code_kinds)
        rows.append(f"{c} ({N[c]['kind']}) consumes K-vocabulary; code implementing it: " + (", ".join(i.replace('PY:', '') for i in impl) or "none yet (proposed)"))
    q(4, "Which code consumes it?", "show K-vocabulary", "\n".join(rows),
      "Code links come from `sef-implements:` tags in docstrings, extracted with `ast` (origin `extracted`).")
    rows = []
    for o in sorted(x for x in outs("C-adapters", "owns") if N[x]["kind"] == "Operation"):
        n = N[o]
        verified = "no inventory check (not integrated)" if n["set"] != "integrated" else (
            "NOT verified against inventory" if any(o in x for x in g.integration_gaps) else "found in pinned inventory")
        rows.append(f"{o}: set={n['set']} tool={n.get('tool', '—')} version={n.get('version', '—')} "
                    f"upstream={n.get('upstream_command', '—')}  [{verified}]")
    q(5, "Which tools provide its operations?", "show C-adapters", "\n".join(rows))
    q(6, "What changes if this contract changes?", "impact K-vocabulary", clip(render_impact(g, "K-vocabulary"), 45))
    docs = sorted({x for _, x, _, _ in g.impact("K-vocabulary") if N[x]["kind"] == "Doc"} |
                  {x for c in ["K-vocabulary"] + cons for x in ins(c, "documents")})
    q(7, "Which documentation becomes stale?", "impact K-vocabulary", "\n".join(d.replace("F:", "") for d in docs) or "none recorded",
      "Documents declare what they explain with `x-documents` frontmatter; when a documented node or anything it "
      "depends on changes, the document is listed for review. Generated views are rewritten by `compile` instead.")
    q(8, "What does an agent need to understand before editing it?", "context C-intake --budget 16",
      render_context(g, "C-intake", 16))
    level, ok = g.ladder("C-compiler")
    evs = ins("C-compiler", "validates")
    body = [f"C-compiler ladder level: {level}", "  " + " ".join(f"{s}={'Y' if ok[s] else 'n'}" for s in g.vocab["completion_ladder"])]
    body += [f"  {e}: exit={N[e]['exit']} {'fresh' if N[e]['fresh'] else 'STALE'}  cmd: {N[e]['cmd']}" for e in evs] or ["  no evidence records"]
    q(9, "Which evidence supports its completion?", "ladder C-compiler", "\n".join(body),
      "The ladder is non-compensatory: fresh passing tests do not lift a component past a missing lower rung, and "
      "evidence turns stale when a hashed subject file changes.")
    q(10, "How can new knowledge extend its capabilities?", "show W-knowledge-integration",
      render_show(g, "W-knowledge-integration") + "\n\n" + render_show(g, "K-skill"),
      "New knowledge enters as records under a contract (skills under `K-skill`, concepts as `Concept` nodes), owned "
      "by `C-skills`; the workflow requires only `C-records`. No runtime component changes.")
    gaps = g.gaps()
    q(11, "What remains unresolved?", "gaps", "\n".join(f"{k}: {len(v)}" + (f"  e.g. {v[0]}" if v else "") for k, v in sorted(gaps.items())))
    head = (frontmatter("S7 section 24 queries (generated)", "The eleven architecture questions answered from the compiled graph.") +
            "# The graph answers the eleven questions\n\n" + GEN_NOTE +
            "Each answer below is the real output of the named command at compile time. Long outputs are cut; run the command for all of it.\n\n")
    return head + "\n".join(sec)


# ----------------------------------------------------------------------------- commands
def load(root: Path, quiet: bool = False) -> Graph:
    g = Graph(root).load()
    if not quiet:
        for w in g.warnings:
            print("WARN ", w)
        for e in g.errors:
            print("ERROR", e)
    return g


def graph_text(g: Graph) -> str:
    """The exact text compile writes to graph.json; check compares against the same text."""
    return json.dumps(g.to_json(), indent=1, ensure_ascii=False) + "\n"


def stale_graph_json(root: Path, g: Graph) -> Optional[str]:
    """Why graph.json differs from what compile would write, or None when it matches.
    meta.inputs hashes only the record files, but documents and evidence subjects also shape the graph,
    so the whole text is compared (closed world)."""
    text = (root / GRAPH / "graph.json").read_text(encoding="utf-8")
    if json.loads(text).get("meta", {}).get("inputs") != g.to_json()["meta"]["inputs"]:
        return "graph.json is older than its inputs: run compile"
    if text != graph_text(g):
        return "graph.json is not what compile would write (a document or evidence subject changed): run compile"
    return None


def cmd_compile(args) -> int:
    """sef-implements: C-compiler, C-docs, OP-graph-compile"""
    root = Path(args.root)
    g = load(root)
    if g.errors:
        print(f"FAIL: {len(g.errors)} errors; nothing written.")
        return 1
    out = root / GRAPH / "graph.json"
    out.write_text(graph_text(g), encoding="utf-8")
    files = generate(g)
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    c = g.to_json()["meta"]["counts"]
    print(f"OK: {c['nodes']} nodes, {c['edges']} edges, {len(g.warnings)} warnings; wrote graph.json and {len(files)} views.")
    return 0


def replay_evidence(root: Path) -> List[str]:
    """Replay the explicitly registered sample; no implicit sampling quota (D-019)."""
    path = root / GRAPH / "evidence.yaml"
    doc = yaml.safe_load(path.read_text()) if path.is_file() else {}
    errors = []
    for record in (doc or {}).get("evidence", []):
        if not record.get("replay"):
            continue
        argv = shlex.split(record["cmd"], posix=(platform.system() != "Windows"))
        # Registration admits read-only test commands; never replay an arbitrary historical mutation.
        if not replay_command(argv):
            errors.append(f"{record['id']}: replay command must run Python unittest modules")
            continue
        try:
            proc = subprocess.run(argv, cwd=str(root), capture_output=True, text=True)
        except OSError as exc:
            errors.append(f"{record['id']}: replay failed: {exc}")
            continue
        print(f"REPLAY {record['id']}: recorded={record['exit']} observed={proc.returncode}")
        if proc.returncode != record["exit"]:
            errors.append(f"{record['id']}: evidence exit changed ({record['exit']} -> {proc.returncode})")
    return errors


def replay_command(argv: List[str]) -> bool:
    return (len(argv) > 3 and Path(argv[0]).name.startswith("python")
            and argv[1:3] == ["-m", "unittest"]
            and all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", arg) for arg in argv[3:]))


def cmd_check(args) -> int:
    """sef-implements: C-compiler, OP-graph-check"""
    root = Path(args.root)
    g = load(root)
    stale = []
    gj = root / GRAPH / "graph.json"
    if gj.is_file():
        reason = stale_graph_json(root, g)
        if reason:
            stale.append(reason)
        for rel, content in generate(g).items():
            p = root / rel
            if not p.is_file() or p.read_text(encoding="utf-8") != content:
                stale.append(f"{rel} is not what compile would write")
    for s in stale:
        print("STALE", s)
    replay_errors = replay_evidence(root)
    for error in replay_errors:
        print("ERROR", error)
    n = sum(1 for x in g.nodes.values() if x["kind"] == "Evidence" and not x["fresh"])
    print(f"{'FAIL' if g.errors or replay_errors or stale else 'OK'}: {len(g.errors) + len(replay_errors)} errors, {len(g.warnings)} warnings, "
          f"{len(stale)} stale generated files, {n} stale evidence records.")
    return 1 if g.errors or stale or replay_errors else 0


def need(g: Graph, nid: str) -> bool:
    if nid not in g.nodes:
        close = [k for k in g.nodes if nid.lower() in k.lower()][:8]
        print(f"unknown node {nid}" + (f"; did you mean: {', '.join(close)}" if close else ""))
        return False
    return True


def render_show(g: Graph, nid: str) -> str:
    n = g.nodes[nid]
    lines = [g.label(nid)]
    lines += [f"  {k}: {v}" for k, v in n.items() if k not in ("id", "kind", "title", "status") and not k.startswith("_")]
    lines.append(f"  defined in: {n['_file']}")
    lines += [f"  --{e['type']}--> {g.label(e['t'])}" for e in g.out[nid]]
    lines += [f"  <--{e['type']}-- {g.label(e['s'])}" for e in g.inn[nid]]
    return "\n".join(lines)


def render_why(g: Graph, nid: str) -> str:
    lines = [f"Why does {g.label(nid)} exist?"]
    chain = g.why(nid)
    if not chain:
        lines.append("  No reason recorded: no fulfills / implements / derives_from / requires path. This is a gap.")
    for d, edge, nxt in chain:
        n = g.nodes[nxt]
        extra = f'  "{n["quote"][:100]}"' if n["kind"] == "Claim" else ""
        lines.append(f"  {'  ' * (d - 1)}{edge}  ({n['title'][:70]}){extra}")
    return "\n".join(lines)


def render_impact(g: Graph, nid: str, depth: int = 3) -> str:
    res = g.impact(nid, depth)
    lines = [f"If {g.label(nid)} changes, {len(res)} nodes are affected (depth {depth}):"]
    by = defaultdict(list)
    for d, x, why, via in res:
        by[why].append((d, x, via))
    for why in sorted(by):
        lines.append(f"  {why}:")
        lines += [f"    [{d}] {g.label(x)}   via {via}" for d, x, via in sorted(by[why])]
    return "\n".join(lines)


def render_context(g: Graph, nid: str, budget: int = 30) -> str:
    n = g.nodes[nid]
    items = g.context(nid, budget)
    lines = [f"# Context package: {nid}", "", f"{g.label(nid)}"]
    lines += [f"{f}: {n[f]}" for f in ("statement", "responsibility", "governs", "purpose", "role") if n.get(f)]
    lines += ["", f"## Related (budget {budget}, ranked by distance then relation priority)"]
    paths = []
    for x, rel, kind in items:
        m = g.nodes[x]
        tag = f" exit={m['exit']} {'fresh' if m['fresh'] else 'STALE'}" if kind == "Evidence" else ""
        lines.append(f"- {rel}: {x} — {m['title'][:90]} [{kind}, {m['status']}]{tag}")
        paths.append(m.get("path") or m.get("_file", ""))
    why = g.why(nid, depth=3)
    if why:
        lines += ["", "## Why it exists (top of chain)"] + [f"- {e}" for _, e, _ in why[:6]]
    docs = [e["s"].replace("F:", "") for e in g.inn[nid] if e["type"] == "documents"]
    lines += ["", "## Deeper authoritative sources"] + [f"- {p}" for p in sorted(set(p for p in paths + docs + [n.get("_file", "")] if p))]
    text = "\n".join(lines)
    return text + f"\n\n[{len(items)} items, ~{len(text) // 4} tokens]"


def cmd_show(args) -> int:
    """sef-implements: C-query, OP-graph-show"""
    g = load(Path(args.root), quiet=True)
    if not need(g, args.id):
        return 1
    print(render_show(g, args.id))
    return 0


def cmd_why(args) -> int:
    """sef-implements: C-query, OP-graph-why"""
    g = load(Path(args.root), quiet=True)
    if not need(g, args.id):
        return 1
    print(render_why(g, args.id))
    return 0


def cmd_impact(args) -> int:
    """sef-implements: C-query, OP-graph-impact"""
    g = load(Path(args.root), quiet=True)
    if not need(g, args.id):
        return 1
    print(render_impact(g, args.id, args.depth))
    return 0


def cmd_context(args) -> int:
    """sef-implements: C-query, OP-graph-context"""
    g = load(Path(args.root), quiet=True)
    if not need(g, args.id):
        return 1
    print(render_context(g, args.id, args.budget))
    return 0


def cmd_gaps(args) -> int:
    """sef-implements: C-query, OP-graph-gaps"""
    g = load(Path(args.root), quiet=True)
    gaps = g.gaps()
    for k in sorted(gaps):
        v = gaps[k]
        print(f"{k}: {len(v)}")
        for x in v[: args.limit]:
            print(f"   {x}")
        if len(v) > args.limit:
            print(f"   … {len(v) - args.limit} more")
    return 0


def cmd_ladder(args) -> int:
    """sef-implements: C-query, C-evidence, OP-graph-ladder"""
    g = load(Path(args.root), quiet=True)
    ids = [args.id] if args.id else of_kind(g, "Component")
    for c in ids:
        if not need(g, c):
            return 1
        level, ok = g.ladder(c)
        marks = " ".join(f"{s}={'Y' if ok[s] else 'n'}" for s in g.vocab["completion_ladder"])
        print(f"{c:<14} level={level:<12} {marks}")
    return 0


def cmd_evidence_run(args) -> int:
    """sef-implements: C-evidence, OP-evidence-run"""
    root = Path(args.root)
    subjects = {}
    for s in args.subject:
        p = root / s
        if not p.is_file():
            print(f"subject not found: {s}")
            return 2
        subjects[Path(s).as_posix()] = sha256_file(p)
    argv = shlex.split(args.cmd, posix=(platform.system() != "Windows"))
    if getattr(args, "replay", False) and not replay_command(argv):
        print("Replay registration requires a Python unittest module command")
        return 2
    proc = subprocess.run(argv, cwd=str(root), capture_output=True, text=True)
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-12:]
    rec = {"id": args.id, "title": args.title or args.cmd[:80], "validates": args.validates, "cmd": args.cmd,
           "exit": proc.returncode, "kind": args.kind,
           "ran_at": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(),
           "host": f"{platform.system()} {platform.release()}, Python {platform.python_version()}",
           "subjects": subjects, "output_tail": "\n".join(tail)[-1500:]}
    if getattr(args, "replay", False):
        rec["replay"] = True
    p = root / GRAPH / "evidence.yaml"
    doc = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else None
    doc = doc or {"x-about": "Observed evidence. Written only by tools/sef_graph.py evidence run, never by hand.", "evidence": []}
    doc["evidence"] = [e for e in doc["evidence"] if e["id"] != args.id] + [rec]
    p.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120), encoding="utf-8")
    print(f"{args.id}: exit {proc.returncode}; {len(subjects)} subjects hashed; recorded in {p.relative_to(root)}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="sef_graph", description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".", help="repository root (default: current directory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("compile", help="validate records and write graph.json + generated views").set_defaults(fn=cmd_compile)
    sub.add_parser("check", help="validate without writing; fail if generated files are stale").set_defaults(fn=cmd_check)
    for name, fn, hlp in (("show", cmd_show, "a node and its edges"), ("why", cmd_why, "why a node exists")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("id")
        p.set_defaults(fn=fn)
    p = sub.add_parser("impact", help="what is affected if a node changes")
    p.add_argument("id")
    p.add_argument("--depth", type=int, default=3)
    p.set_defaults(fn=cmd_impact)
    p = sub.add_parser("context", help="bounded context package for a node")
    p.add_argument("id")
    p.add_argument("--budget", type=int, default=30)
    p.set_defaults(fn=cmd_context)
    p = sub.add_parser("gaps", help="structural gaps in the graph")
    p.add_argument("--limit", type=int, default=12)
    p.set_defaults(fn=cmd_gaps)
    p = sub.add_parser("ladder", help="completion ladder per component")
    p.add_argument("id", nargs="?")
    p.set_defaults(fn=cmd_ladder)
    ev = sub.add_parser("evidence", help="evidence records").add_subparsers(dest="evcmd", required=True)
    p = ev.add_parser("run", help="run a command and record its result against hashed subjects")
    p.add_argument("--id", required=True)
    p.add_argument("--cmd", required=True)
    p.add_argument("--subject", nargs="+", required=True)
    p.add_argument("--validates", nargs="+", required=True)
    p.add_argument("--title")
    p.add_argument("--replay", action="store_true", help="include this unittest command in the D-019 replay sample")
    p.add_argument("--kind", default="test", choices=["test", "check", "compatibility", "run"])
    p.set_defaults(fn=cmd_evidence_run)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
