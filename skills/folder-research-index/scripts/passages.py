#!/usr/bin/env python3
"""passages.py <digest_dir> <text_dir> [out.json]

Harvests passage markers from digests:
  Source: <file>.txt:<a>-<b> · printed p. <x>      (the line under a heading; labels the section)
  Passage: <file>.txt:<a>-<b> <free label>          (finer passages anywhere in a section)
<file> may be a bare name or a path relative to <text_dir>.

Passage ids are STABLE and content-addressed by line range: `<file-stem>:L<a>-<b>`. Because the
text layer is byte-reproducible (extract_text.py), the id survives any edit to the digest's
headings. The heading slug is kept as an alias (`<file-stem>:<slug>`), so older references keep
resolving. Verifies every range lies inside its text layer; exit 1 if any does not.
Writes passages.json (derived; sorted; no timestamps). Python >= 3.9 stdlib only.
"""
import json, os, re, sys

MARK = re.compile(r"^(Source|Passage):\s*([A-Za-z0-9._/-]+\.txt):(\d+)(?:\s*[-–]\s*(\d+))?(.*)$")
PRINTED = re.compile(r"printed\s+pp?\.\s*([^\s·]+(?:\s*[-–]\s*[^\s·]+)?)")
HEAD = re.compile(r"^(#{1,6})\s+(.*)$")

def slug(s):
    s = re.sub(r"\(.*?\)", "", s).strip().lower()
    s = re.sub(r"[^a-z0-9.]+", "-", s).strip("-")
    return s[:60] or "section"

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ddir, tdir = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ddir, "passages.json")
    lengths, passages, aliases, errors = {}, {}, {}, []
    for name in sorted(os.listdir(ddir)):
        if not name.endswith(".md") or name.upper() == "README.MD":
            continue
        heading = None
        in_fence = False
        with open(os.path.join(ddir, name), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if line.lstrip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                h = HEAD.match(line)
                if h:
                    heading = h.group(2).strip()
                    continue
                m = MARK.match(line.strip())
                if not m:
                    continue
                kind, tfile, a = m.group(1), m.group(2), int(m.group(3))
                b = int(m.group(4) or m.group(3))
                rest = m.group(5).strip(" ·")
                pm = PRINTED.search(rest)
                tpath = os.path.join(tdir, tfile)
                if tfile not in lengths:
                    lengths[tfile] = sum(1 for _ in open(tpath, encoding="utf-8")) if os.path.exists(tpath) else None
                total = lengths[tfile]
                stem = os.path.splitext(os.path.basename(tfile))[0]
                pid = f"{stem}:L{a}-{b}"
                label = heading if kind == "Source" else (PRINTED.sub("", rest).strip(" ·") or heading)
                ok = total is not None and 1 <= a <= b <= total
                if not ok:
                    errors.append(f"{name}:{n}: {tfile}:{a}-{b} does not resolve (text layer has {total} lines)")
                entry = passages.setdefault(pid, {"textlayer": tfile, "lines": [a, b], "resolves": ok,
                                                  "printed_page": pm.group(1) if pm else None, "cited_in": []})
                entry["cited_in"].append({"digest": name, "line": n, "kind": kind.lower(), "label": label})
                if kind == "Source" and heading:
                    al, i = f"{stem}:{slug(heading)}", 2
                    base = al
                    while al in aliases and aliases[al] != pid:
                        al, i = f"{base}~{i}", i + 1
                    aliases[al] = pid
    data = {"passages": passages, "aliases": aliases}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    print(f"passages: {len(passages)} stable ids, {len(aliases)} heading aliases -> {out}; unresolved: {len(errors)}")
    for e in errors:
        print("  " + e)
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
