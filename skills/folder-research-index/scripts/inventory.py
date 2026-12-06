#!/usr/bin/env python3
"""inventory.py <root> [out_dir]  -> INVENTORY.md + inventory.json (derived, deterministic).

Walks <root>, skips .git and OS junk, hashes every file (SHA-256), classifies it, and
notes which git repository (if any) contains it. Python >= 3.9 stdlib only.
"""
import hashlib, json, os, subprocess, sys

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}
KINDS = {
    ".pdf": "pdf", ".md": "markdown", ".txt": "text", ".json": "json", ".jsonl": "json",
    ".xml": "xml", ".dtd": "schema", ".xsd": "schema", ".py": "code", ".sh": "code",
    ".mp4": "video", ".mov": "video", ".png": "image", ".jpg": "image", ".jpeg": "image",
    ".zip": "archive", ".skill": "archive", ".log": "log", ".html": "html", ".yaml": "yaml",
    ".yml": "yaml", ".toml": "toml", ".csv": "table",
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def git_root(path):
    d = os.path.dirname(path)
    while True:
        if os.path.isdir(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = os.path.abspath(sys.argv[1])
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else root
    rows = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for name in sorted(files):
            if name in SKIP_FILES:
                continue
            p = os.path.join(d, name)
            if os.path.islink(p):
                continue
            rel = os.path.relpath(p, root)
            if rel in ("INVENTORY.md", "inventory.json"):
                continue
            g = git_root(p)
            rows.append({
                "path": rel,
                "bytes": os.path.getsize(p),
                "sha256": sha256(p),
                "kind": KINDS.get(os.path.splitext(name)[1].lower(), "other"),
                "repo": os.path.relpath(g, root) if g and g.startswith(root) else ("outside" if g else None),
            })
    data = {"root": os.path.basename(root), "files": rows, "count": len(rows),
            "bytes": sum(r["bytes"] for r in rows)}
    with open(os.path.join(out, "inventory.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    lines = [f"# Inventory: {data['root']}", "",
             "Derived by `inventory.py`; rebuild, never edit.", "",
             f"Files: {data['count']} · bytes: {data['bytes']:,}", "",
             "| kind | files |", "|---|---:|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(kinds.items())]
    lines += ["", "| path | kind | bytes | repo | sha256 (first 16) |", "|---|---|---:|---|---|"]
    lines += [f"| `{r['path']}` | {r['kind']} | {r['bytes']:,} | {r['repo'] or '-'} | `{r['sha256'][:16]}` |" for r in rows]
    with open(os.path.join(out, "INVENTORY.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"inventory: {data['count']} files -> {out}/INVENTORY.md")

if __name__ == "__main__":
    main()
