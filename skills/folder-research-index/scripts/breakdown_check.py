#!/usr/bin/env python3
"""breakdown_check.py <breakdown.md> --textdir DIR [--level digest|full]

Checks a document breakdown (references/document-breakdown.md):
  digest level (L0–L4): front matter has the identity keys; "Read this first"; every heading below
    the title carries a `Source: <file>.txt:<a>-<b>` line that resolves inside a text layer in
    DIR; "What this document does not cover" names a grep; no `TODO(agent)` left.
  full level (adds L3, L5, L6): the L3 tables exist and every data row has a locator
    (`file.txt:N`); every line in "Insight" is typed ([insight] [limit] [implication for …]
    [open question] [next read]); "Executable takeaways" rows each name a proof command or say
    `not built`.
  --rerun-greps: every backticked `grep ...` command in "does not cover" is re-run from DIR and its
    output compared with the hit count in the same table row (rule B12).
  --run-proofs WORKDIR: every backticked command in an "Executable takeaways" row (python3, bash,
    make, xmllint) is run from WORKDIR (30 s limit); it must exit 0 unless the row says
    "exits 1 by design" (rules B7, R15).
Exit 1 on any failure. Python >= 3.9 stdlib only.
"""
import os, re, subprocess, sys

FRONT_KEYS = ["title", "authors", "year", "sha256"]
L3 = ["Definitions and vocabulary", "Claims", "Quantities, parameters, units", "Methods and algorithms", "Figures, tables, equations"]
FULL = L3 + ["Verification", "Insight", "Executable takeaways"]
SRC = re.compile(r"^Source:\s*([A-Za-z0-9._/-]+\.txt):(\d+)(?:\s*[-–]\s*(\d+))?")
LOC = re.compile(r"[A-Za-z0-9._/-]+\.txt:\d+")
TYPED = re.compile(r"^\s*[-*]\s*\[(insight|limit|implication for [^\]]+|open question|next read)\]")

def main():
    a = sys.argv[1:]
    if not a or "--textdir" not in a:
        sys.exit(__doc__)
    doc, tdir = a[0], a[a.index("--textdir") + 1]
    level = a[a.index("--level") + 1] if "--level" in a else "full"
    text = open(doc, encoding="utf-8").read()
    lines = text.split("\n")
    errs = []
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    front = m.group(1) if m else ""
    for k in FRONT_KEYS:
        if not re.search(rf"^{k}\s*:", front, re.M):
            errs.append(f"front matter: missing `{k}:`")
    if "TODO(agent)" in text:
        errs.append(f"{text.count('TODO(agent)')} TODO(agent) markers left")
    sections, cur, in_fence = {}, None, False
    lengths = {}
    for i, l in enumerate(lines, 1):
        if l.lstrip().startswith("```"):
            in_fence = not in_fence
        if in_fence:
            if cur:
                sections[cur]["body"].append((i, l))
            continue
        h = re.match(r"^(#{2,6})\s+(.*)$", l)
        if h:
            cur = h.group(2).strip()
            sections[cur] = {"line": i, "src": None, "body": []}
            continue
        if cur is None:
            continue
        sm = SRC.match(l)
        if sm and sections[cur]["src"] is None:
            f, x, y = sm.group(1), int(sm.group(2)), int(sm.group(3) or sm.group(2))
            p = os.path.join(tdir, os.path.basename(f))
            if f not in lengths:
                lengths[f] = sum(1 for _ in open(p, encoding="utf-8", errors="replace")) if os.path.exists(p) else None
            ok = lengths[f] is not None and 1 <= x <= y <= lengths[f]
            sections[cur]["src"] = ok
            if not ok:
                errs.append(f"{doc}:{i}: Source {f}:{x}-{y} does not resolve in {tdir}")
        else:
            sections[cur]["body"].append((i, l))
    if not any(k.lower().startswith("read this first") for k in sections):
        errs.append("missing ## Read this first")
    for name, s in sections.items():
        if s["src"] is None:
            errs.append(f"{doc}:{s['line']}: heading '{name}' has no Source: line")
    nc = next((s for k, s in sections.items() if k.lower().startswith("what this document does not cover")), None)
    if nc is None:
        errs.append("missing ## What this document does not cover")
    elif not re.search(r"grep|search|keyword", "\n".join(l for _, l in nc["body"]), re.I):
        errs.append("'does not cover' names no grep/search")
    if level == "full":
        for want in FULL:
            s = next((v for k, v in sections.items() if k.lower().startswith(want.lower())), None)
            if s is None:
                errs.append(f"missing ## {want}")
                continue
            body = [(i, l) for i, l in s["body"] if l.strip() and not l.startswith("<!--")]
            if want in L3:
                rows = [(i, l) for i, l in body if l.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", l)][1:]
                for i, l in rows:
                    if not LOC.search(l) and "n/a" not in l.lower():
                        errs.append(f"{doc}:{i}: {want} row has no locator (file.txt:N) or n/a")
            if want == "Insight":
                for i, l in body:
                    if l.lstrip().startswith(("-", "*")) and not TYPED.match(l):
                        errs.append(f"{doc}:{i}: Insight line is not typed")
            if want == "Executable takeaways":
                rows = [(i, l) for i, l in body if l.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", l)][1:]
                for i, l in rows:
                    if not re.search(r"python3|bash|make|xmllint|\.py|\.sh|not built", l):
                        errs.append(f"{doc}:{i}: takeaway has no proof command and is not marked 'not built'")
    if "--rerun-greps" in a and nc is not None:
        for i, l in nc["body"]:
            for cmd in re.findall(r"`(grep [^`]+)`", l):
                cells = [c.strip() for c in l.strip().strip("|").split("|")]
                want = next((re.match(r"^(\d+)", c).group(1) for c in reversed(cells) if re.match(r"^\d+\b", c)), None)
                try:
                    r = subprocess.run(cmd.replace("\\|", "|"), shell=True, cwd=tdir, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
                except subprocess.TimeoutExpired:
                    errs.append(f"{doc}:{i}: grep timed out (does it name a file?): {cmd}"); continue
                got = r.stdout.strip().split("\n")[-1].split(":")[-1].strip() if r.stdout.strip() else "0"
                if want is None:
                    errs.append(f"{doc}:{i}: grep row has no hit count to compare: {cmd}")
                elif got != want:
                    errs.append(f"{doc}:{i}: grep re-run gives {got}, row says {want}: {cmd}")
    if "--run-proofs" in a:
        wd = a[a.index("--run-proofs") + 1]
        tk = next((v for k, v in sections.items() if k.lower().startswith("executable takeaways")), None)
        for i, l in (tk["body"] if tk else []):
            if not l.startswith("|"):
                continue
            by_design = "exits 1 by design" in l
            for cmd in re.findall(r"`((?:python3|bash|make|xmllint)\b[^`]*)`", l):
                try:
                    r = subprocess.run(cmd, shell=True, cwd=wd, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
                    code = r.returncode
                except subprocess.TimeoutExpired:
                    code = "timeout"
                if not ((code == 0) or (by_design and code == 1)):
                    errs.append(f"{doc}:{i}: proof `{cmd}` exited {code}" + (" (row says exits 1 by design)" if by_design else ""))
    for e in errs:
        print("ERROR " + e)
    print(f"breakdown_check ({level}): {doc}: {len(sections)} sections, {len(errs)} errors")
    sys.exit(1 if errs else 0)

if __name__ == "__main__":
    main()
