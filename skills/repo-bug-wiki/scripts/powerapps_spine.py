#!/usr/bin/env python3
"""powerapps_spine.py — Layer-0 spine extractor for Power Apps canvas YAML + SharePoint.

Text-based (no PyYAML): tolerant of both the old `Foo As screen:` dialect and the new
`Control:`/`Properties:` dialect, and of raw screen YAML pasted from Studio. Extracts the
structure the bug wiki needs and cannot invent:

  - global writes  : Set(gblX, ...)
  - collection writes: ClearCollect(colX,...) / Collect(colX,...)
  - context vars   : UpdateContext({ ctxX: ... })   (screen-scoped)
  - def-vs-use     : globals/collections read but never written in-repo (undefined),
                     and written but never read (dead)
  - delegation     : non-delegable predicates over a known SharePoint list (silent 500-row cap)
  - improper scalar: Choice/Lookup/Person column compared as a scalar (needs the schema file)

Everything heuristic is tagged INFERRED in the emitted pages — a hypothesis, not a fact.

Usage:
  powerapps_spine.py <screens_dir> [--app App.yaml] [--datasources DIR] [--out .bugwiki]
                     [--json] [--strict]
Exit: 0 normally; 1 with --strict if any undefined global or scalar suspect is found.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SET_RE = re.compile(r"\bSet\s*\(\s*([A-Za-z_]\w*)")
COLLECT_RE = re.compile(r"\b(?:Clear)?Collect\s*\(\s*([A-Za-z_]\w*)")
UPDATECTX_RE = re.compile(r"\bUpdateContext\s*\(\s*\{([^}]*)\}", re.DOTALL)
CTXKEY_RE = re.compile(r"([A-Za-z_]\w*)\s*:")
GLOBAL_CONV_RE = re.compile(r"\bgbl[A-Za-z0-9_]*")   # naming convention for undefined-global detection
NONDELEG = ["Search(", " in ", "Len(", "Lower(", "Upper(", "Trim(", "IsBlank(", "CountRows("]


def _yaml_files(root: Path):
    return sorted(p for p in root.rglob("*")
                  if p.suffix.lower() in (".yaml", ".yml") or p.name.endswith((".fx.yaml", ".pa.yaml")))


def _load_schemas(ds_dir: Path):
    """Parse datasources/*.yaml (list: NAME / columns: {Name: Type}) with a tiny indent parser."""
    schemas = {}
    for f in _yaml_files(ds_dir):
        name, cols, in_cols = f.stem, {}, False
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s.startswith("list:"):
                name = s.split(":", 1)[1].strip() or name
            elif s.startswith("columns:"):
                in_cols = True
            elif in_cols and ":" in s and not s.startswith("#"):
                k, v = s.split(":", 1)
                cols[k.strip()] = v.strip().split("#")[0].strip()
        schemas[name] = cols
    return schemas


def _is_write_line(line: str, name: str) -> bool:
    return bool(re.search(r"\b(?:Set|Clear|)Collect?\s*\(\s*" + re.escape(name) + r"\b", line) or
                re.search(r"\bSet\s*\(\s*" + re.escape(name) + r"\b", line))


def main() -> int:
    ap = argparse.ArgumentParser(description="Power Apps YAML Layer-0 spine extractor.")
    ap.add_argument("screens_dir")
    ap.add_argument("--app", default=None, help="App.yaml with OnStart/Formulas (avoids false undefined-globals)")
    ap.add_argument("--datasources", default=None, help="Dir of SharePoint list schema files")
    ap.add_argument("--out", default=".bugwiki")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    screens = Path(args.screens_dir).expanduser()
    files = _yaml_files(screens)
    if args.app:
        ap_path = Path(args.app).expanduser()
        if ap_path.is_file():
            files.append(ap_path)
    schemas = _load_schemas(Path(args.datasources).expanduser()) if args.datasources else {}

    texts = {f: f.read_text(encoding="utf-8", errors="replace") for f in files}

    global_writes: dict[str, set[str]] = {}
    coll_writes: dict[str, set[str]] = {}
    ctx_writes: dict[str, set[str]] = {}   # screen -> vars
    for f, txt in texts.items():
        screen = f.stem
        for m in SET_RE.finditer(txt):
            global_writes.setdefault(m.group(1), set()).add(screen)
        for m in COLLECT_RE.finditer(txt):
            coll_writes.setdefault(m.group(1), set()).add(screen)
        for block in UPDATECTX_RE.finditer(txt):
            for k in CTXKEY_RE.finditer(block.group(1)):
                ctx_writes.setdefault(screen, set()).add(k.group(1))

    def reads_of(name: str) -> set[str]:
        hits = set()
        for f, txt in texts.items():
            for line in txt.splitlines():
                if re.search(r"\b" + re.escape(name) + r"\b", line) and not _is_write_line(line, name):
                    hits.add(f.stem)
        return hits

    # undefined globals: gbl* convention, read somewhere, never Set in-repo
    all_gbl_tokens = set()
    for txt in texts.values():
        all_gbl_tokens.update(GLOBAL_CONV_RE.findall(txt))
    undefined = sorted(t for t in all_gbl_tokens if t not in global_writes)
    dead = sorted(n for n in list(global_writes) + list(coll_writes) if not reads_of(n))

    # delegation suspects (needs list names)
    deleg = []
    for lst in schemas:
        for f, txt in texts.items():
            for i, line in enumerate(txt.splitlines(), 1):
                if re.search(r"\b(Filter|LookUp|Search|CountRows|Sort|SortByColumns)\s*\(\s*" + re.escape(lst) + r"\b", line) \
                        and any(tok in line for tok in NONDELEG):
                    deleg.append({"list": lst, "screen": f.stem, "line": i, "code": line.strip()[:160]})

    # improper-scalar suspects: Choice/Lookup/Person/MultiChoice column compared as scalar
    RECORD_TYPES = {"choice", "lookup", "person", "multichoice"}
    scalar = []
    for lst, cols in schemas.items():
        for col, typ in cols.items():
            if typ.lower() in RECORD_TYPES:
                pat = re.compile(r"\." + re.escape(col) + r"\s*(=|<>|<|>)\s*\"")
                for f, txt in texts.items():
                    for i, line in enumerate(txt.splitlines(), 1):
                        if pat.search(line):
                            scalar.append({"list": lst, "column": col, "type": typ,
                                           "screen": f.stem, "line": i, "code": line.strip()[:160]})

    summary = {
        "files": len(files), "globals_defined": sorted(global_writes),
        "collections_defined": sorted(coll_writes),
        "undefined_globals": undefined, "dead_defs": dead,
        "delegation_suspects": len(deleg), "scalar_suspects": len(scalar),
    }

    # emit seed wiki pages
    out = Path(args.out).expanduser()
    (out / "vocab").mkdir(parents=True, exist_ok=True)
    (out / "runtime").mkdir(parents=True, exist_ok=True)
    g_lines = [f"- `{n}` — Set in: {', '.join(sorted(global_writes[n]))} | read in: {', '.join(sorted(reads_of(n))) or '(none — DEAD)'}"
               for n in sorted(global_writes)]
    (out / "vocab" / "globals.md").write_text(
        "# VOCAB: globals\nAUTHORITY: Set() sites in-repo  [DERIVED]\n\n" + "\n".join(g_lines) +
        ("\n\n## undefined (gbl* read, never Set in-repo)  [INFERRED — include App.yaml or fix typo]\n" +
         "\n".join(f"- `{u}`" for u in undefined) if undefined else "") + "\n", encoding="utf-8")
    inv = ["# Invariant Ledger (seed — from powerapps_spine.py)\n"]
    for u in undefined:
        inv.append(f"INVARIANT: `{u}` is Set() somewhere in-repo — undefined as of now  [INFERRED conf: med]\n"
                   f"  fails-if: read with no Set → blank global (silent) OR OnStart-only (add App.yaml)\n"
                   f"```verify\ngrep -Rnq \"Set({u}\" .\n```\n")
    for s in scalar:
        inv.append(f"INVARIANT: {s['list']}.{s['column']} ({s['type']}) used as record, not scalar — {s['screen']}:{s['line']}  [DERIVED conf: high]\n"
                   f"  fails-if: compared to a string literal without .Value/.DisplayName → always-false, silent empty result\n"
                   f"```verify\n! grep -REn \"\\.{s['column']} *(=|<>) *\\\"\" .\n```\n")
    (out / "invariants.md").write_text("\n".join(inv) + "\n", encoding="utf-8")
    dlines = [f"- {d['list']} @ {d['screen']}:{d['line']} — `{d['code']}`" for d in deleg]
    (out / "runtime" / "delegation.md").write_text(
        "# Delegation suspects (SharePoint 500-row silent cap)  [INFERRED — confirm in Studio App Checker]\n\n"
        + ("\n".join(dlines) if dlines else "(none flagged)") + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"files: {summary['files']}  globals: {len(global_writes)}  collections: {len(coll_writes)}")
        print(f"undefined globals: {undefined or '(none)'}")
        print(f"dead defs: {dead or '(none)'}")
        print(f"delegation suspects: {len(deleg)}   scalar suspects: {len(scalar)}")
        print(f"→ seed pages written under {out}/")

    return 1 if (args.strict and (undefined or scalar)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
