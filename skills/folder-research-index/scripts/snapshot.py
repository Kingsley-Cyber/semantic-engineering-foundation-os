#!/usr/bin/env python3
"""snapshot.py write  <root> [--include DIR ...]
   snapshot.py verify <root>

write : hashes every file in the snapshot set and records tool versions into <root>/SNAPSHOT.json.
        The snapshot set = the directories given with --include (default: records, graph, research,
        docs, schemas, tools, sources/text, experiments, evidence; missing ones are skipped) plus
        every source and copy named in <root>/COPIES.json.
verify: re-hashes the snapshot set and checks every copy in COPIES.json is byte-identical to its
        source. Exit 1 on any difference; prints what changed.

COPIES.json format: {"copies": [{"source": "rel/path", "copy": "rel-or-abs/path", "why": "..."}]}
Paths may be files or directories; `~` is expanded. Python >= 3.9 stdlib only.
"""
import hashlib, json, os, platform, shutil, subprocess, sys

DEFAULT = ["records", "graph", "research", "docs", "schemas", "tools", "sources/text", "experiments", "evidence"]
SKIP = {".git", "__pycache__", ".DS_Store"}

def hash_path(p):
    p = os.path.expanduser(p)
    if os.path.isfile(p):
        return {"": hashlib.sha256(open(p, "rb").read()).hexdigest()}
    out = {}
    for d, dirs, files in os.walk(p):
        dirs[:] = sorted(x for x in dirs if x not in SKIP)
        for f in sorted(files):
            if f in SKIP:
                continue
            fp = os.path.join(d, f)
            out[os.path.relpath(fp, p)] = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    return out

def tool_versions():
    v = {"python": platform.python_version()}
    for tool, args in (("pdftotext", ["-v"]), ("tesseract", ["--version"]), ("xmllint", ["--version"]), ("git", ["--version"])):
        if shutil.which(tool):
            r = subprocess.run([tool] + args, capture_output=True, text=True)
            first = (r.stdout or r.stderr).strip().splitlines()
            v[tool] = first[0] if first else "present"
    return v

def copies(root):
    p = os.path.join(root, "COPIES.json")
    return json.load(open(p, encoding="utf-8")).get("copies", []) if os.path.exists(p) else []

def collect(root, includes):
    snap = {}
    for inc in includes:
        full = os.path.join(root, inc)
        if os.path.exists(full):
            snap[inc] = hash_path(full)
    for c in copies(root):
        src = os.path.join(root, c["source"])
        if os.path.exists(src):
            snap[c["source"]] = hash_path(src)
    return snap

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("write", "verify"):
        sys.exit(__doc__)
    root = os.path.abspath(a[1])
    path = os.path.join(root, "SNAPSHOT.json")
    if a[0] == "write":
        includes = [a[i + 1] for i, x in enumerate(a) if x == "--include"] or DEFAULT
        data = {"includes": includes, "files": collect(root, includes), "tools": tool_versions(),
                "copies": copies(root)}
        body = json.dumps(data["files"], sort_keys=True)
        data["snapshot_sha256"] = hashlib.sha256(body.encode()).hexdigest()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, sort_keys=True)
            f.write("\n")
        n = sum(len(v) for v in data["files"].values())
        print(f"snapshot: {n} files in {len(data['files'])} areas, sha256 {data['snapshot_sha256'][:16]} -> {path}")
        return
    if not os.path.exists(path):
        sys.exit("no SNAPSHOT.json; run `snapshot.py write` first")
    old = json.load(open(path, encoding="utf-8"))
    now = collect(root, old["includes"])
    problems = []
    for area in sorted(set(old["files"]) | set(now)):
        o, n = old["files"].get(area, {}), now.get(area, {})
        for f in sorted(set(o) | set(n)):
            if o.get(f) != n.get(f):
                state = "added" if f not in o else "removed" if f not in n else "changed"
                problems.append(f"{state}: {area}/{f}".rstrip("/"))
    for c in copies(root):
        src, dst = hash_path(os.path.join(root, c["source"])), hash_path(os.path.join(root, os.path.expanduser(c["copy"])))
        if src != dst:
            diff = sorted(f for f in set(src) | set(dst) if src.get(f) != dst.get(f))
            problems.append(f"copy drift: {c['copy']} != {c['source']} ({len(diff)} files differ, e.g. {diff[:3]})")
    for p in problems:
        print("ERROR " + p)
    tools_now = tool_versions()
    for k in sorted(set(old["tools"]) | set(tools_now)):
        if old["tools"].get(k) != tools_now.get(k):
            print(f"NOTE  tool version changed: {k}: {old['tools'].get(k)} -> {tools_now.get(k)}")
    print(f"verify: {len(problems)} problems")
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
