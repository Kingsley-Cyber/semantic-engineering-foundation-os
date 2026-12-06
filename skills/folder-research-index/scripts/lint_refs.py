#!/usr/bin/env python3
"""lint_refs.py <root> [--strict]

Checks every Markdown file under <root> (skipping .git):
  - relative links [text](path) resolve to an existing file or folder
  - every `name.txt:N[-M]` or `rel/path/name.txt:N[-M]` citation resolves to a text layer under
    <root> with at least M lines; a bare name shared by two files with different content is
    reported as ambiguous (qualify the path)
Paths listed in <root>/.lintignore (one glob per line, relative to <root>; # comments) are skipped,
for frozen evidence whose links must not be edited. Only flags references whose target file is
present somewhere under <root>, unless --strict,
which also flags citations of text layers that do not exist. Python >= 3.9 stdlib only.
"""
import fnmatch, hashlib, os, re, sys

LINK = re.compile(r"\[[^\]]*\]\(([^)\s#]+)(?:#[^)]*)?\)")
CITE = re.compile(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_./-]*?[A-Za-z0-9_.-]+\.txt):(\d+)(?:\s*[-–]\s*(\d+))?")

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root, strict = os.path.abspath(sys.argv[1]), "--strict" in sys.argv
    lengths, mds = {}, []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in files:
            p = os.path.join(d, f)
            if f.endswith(".txt"):
                data = open(p, "rb").read()
                lengths.setdefault(f, {})[os.path.relpath(p, root)] = (data.count(b"\n") + (0 if data.endswith(b"\n") or not data else 1), hashlib.sha256(data).hexdigest())
            if f.endswith(".md"):
                mds.append(p)
    ign = []
    ip = os.path.join(root, ".lintignore")
    if os.path.exists(ip):
        ign = [l.strip() for l in open(ip, encoding="utf-8") if l.strip() and not l.startswith("#")]
    errs, nlinks, ncites, skipped = [], 0, 0, 0
    for p in sorted(mds):
        rel = os.path.relpath(p, root)
        if any(fnmatch.fnmatch(rel, g) for g in ign):
            skipped += 1
            continue
        in_fence = False
        for n, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in LINK.finditer(line):
                t = m.group(1)
                if re.match(r"^[a-z]+:", t):
                    continue
                nlinks += 1
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(p), t))):
                    errs.append(f"{rel}:{n}: broken link {t}")
            for m in CITE.finditer(line):
                ref, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
                cands = lengths.get(os.path.basename(ref), {})
                if "/" in ref:
                    cands = {k: v for k, v in cands.items() if k == ref or k.endswith("/" + ref)}
                if not cands:
                    if strict:
                        errs.append(f"{rel}:{n}: cites {ref}, which is not under the root")
                    continue
                ncites += 1
                if len({h for _, h in cands.values()}) > 1:
                    errs.append(f"{rel}:{n}: {ref} is ambiguous ({len(cands)} different files share the name; qualify the path)")
                    continue
                total = list(cands.values())[0][0]
                if not (1 <= a <= b <= total):
                    errs.append(f"{rel}:{n}: {ref}:{a}-{b} out of range ({total} lines)")
    for e in errs:
        print("ERROR " + e)
    print(f"lint_refs: {len(mds) - skipped} markdown files ({skipped} ignored via .lintignore), {nlinks} links, {ncites} citations checked, {len(errs)} errors")
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
