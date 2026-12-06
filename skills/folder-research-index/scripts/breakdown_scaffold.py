#!/usr/bin/env python3
"""breakdown_scaffold.py <source> <out.md> [--textlayer FILE] [--printed-offset N] [--lens "question"]

Builds the skeleton of a document breakdown (references/document-breakdown.md) for ANY document:
  - L0 front matter filled: sha256, size, pages (PDF), text layer, printed offset, lens
  - L1 structure map: heading candidates detected in the text layer, each with its line range
  - L2 one section stub per heading, each with its `Source:` line (printed page from the page map)
  - L3 candidate lists: figure/table/equation captions, definition sentences, quantities with
    units, the reference-list span (hints for the agent to confirm, never content)
  - empty L3–L6 tables with the required columns, marked TODO(agent)

<source> may be .pdf (needs --textlayer from extract_text.py, or pdftotext on PATH), .txt, .md
or .html (a text layer copy `<stem>.txt` is written next to <out.md> with stable line numbers).
Never modifies the source. Python >= 3.9 stdlib only.
"""
import hashlib, html, json, os, re, shutil, subprocess, sys

FW = str.maketrans("０１２３４５６７８９．、：", "0123456789.,:")
SECTION_WORDS = r"(?:Abstract|Introduction|Background|Related [Ww]ork|Methods?|Materials and [Mm]ethods|Results|Discussion|Evaluation|Experiments?|Conclusions?|Summary|Future [Ww]ork|References|Bibliography|Acknowledg(?:e)?ments?|Annex.{0,40}|Appendix.{0,40}|Chapter.{0,60}|参考文献|はじめに|おわりに|まとめ)"
HEAD_PATTERNS = [
    (re.compile(r"^(?:CHAPTER|Chapter)\s+(\d+|[IVXLC]+)\b.{0,70}$"), lambda m: 1),
    (re.compile(r"^(?:APPENDIX|Appendix|ANNEX|Annex)\b.{0,60}$"), lambda m: 1),
    (re.compile(r"^(\d+(?:\.\d+){0,3})(?:\.\s*|\s+)[A-Z][^.]{2,80}$"), lambda m: m.group(1).count(".") + 1),
    (re.compile(r"^(\d+(?:\.\d+){0,3})\s*[.,]\s*[^\x00-\x7f].{0,30}$"), lambda m: m.group(1).count(".") + 1),
    (re.compile(r"^第?[0-9一二三四五六七八九十]+[章節]\s*.{0,40}$"), lambda m: 1),
    (re.compile(r"^" + SECTION_WORDS + r"\s*$", re.I), lambda m: 1),
]
MD_HEAD = re.compile(r"^(#{1,4})\s+(\S.*)$")
CAPTION = re.compile(r"^\s*(Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?|Listing|Program|Algorithm|図|表)\s*[0-9A-Z][0-9A-Z.\-]*[:.\s]", re.I)
DEFN = re.compile(r"\b(is defined as|we define|is called|are called|denotes|refers to|is the term for|means that|stands for)\b|と定義|とは", re.I)
QTY = re.compile(r"(?<![\w.])[-+]?\d+(?:[.,]\d+)?\s?(?:%|°|deg|rad|ms|s|sec|min|h|Hz|kHz|mm|cm|m|km|g|kg|N|J|W|V|px|fps|bpm|dB|MB|GB)\b")
EQN = re.compile(r"(?:=|≈|≤|≥|∑|∫|√|\^\d|\bsin\(|\bcos\()")

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def text_layer(src, out_dir, given):
    if given:
        return given
    ext = os.path.splitext(src)[1].lower()
    stem = os.path.splitext(os.path.basename(src))[0]
    dst = os.path.join(out_dir, stem + ".txt")
    if ext == ".pdf":
        if not shutil.which("pdftotext"):
            sys.exit("pdf needs --textlayer (run extract_text.py) or pdftotext on PATH")
        subprocess.run(["pdftotext", "-layout", src, dst], check=True)
    else:
        raw = open(src, encoding="utf-8", errors="replace").read()
        if ext in (".html", ".htm"):
            raw = re.sub(r"(?is)<(script|style).*?</\1>", "", raw)
            raw = re.sub(r"(?i)<br\s*/?>|</(p|div|h[1-6]|li|tr)>", "\n", raw)
            raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
        open(dst, "w", encoding="utf-8").write(raw)
    return dst

def printed_of(line, pages, offset):
    if pages and line > pages[-1]["last_line"]:
        line = pages[-1]["last_line"]
    for p in pages:
        if p["first_line"] <= line <= p["last_line"]:
            return p.get("printed_page") if p.get("printed_page") is not None else (p["pdf_page"] - offset if offset is not None else f"pdf {p['pdf_page']}")
    return "?"

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    src, out = a[0], a[1]
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    offset = int(opt("--printed-offset")) if opt("--printed-offset") is not None else None
    lens = opt("--lens") or "none"
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    tl = text_layer(src, os.path.dirname(os.path.abspath(out)), opt("--textlayer"))
    raw_text = open(tl, encoding="utf-8", errors="replace").read()
    lines = raw_text.split("\n")
    while lines and lines[-1].replace("\f", "").strip() == "":
        lines = lines[:-1]   # trailing newline / page-break lines carry no content
    pmap = os.path.splitext(tl)[0] + ".pages.json"
    pm = json.load(open(pmap)) if os.path.exists(pmap) else {}
    pages = pm.get("pages", [])
    if offset is None and pm.get("printed_offset") is not None:
        offset = pm["printed_offset"]   # read from the page map written by extract_text.py
    n_pages = len(pages) or None
    tlname = os.path.basename(tl)

    heads = []
    for i, l in enumerate(lines, 1):
        raw = l.replace("\f", "")
        md = MD_HEAD.match(raw)
        if md:
            heads.append((i, len(md.group(1)), md.group(2).strip()))
            continue
        # two-column layouts: a heading may be the left or the right segment of a line
        for seg in re.split(r"\s{3,}", raw.strip()):
            seg_n = seg.translate(FW).strip()
            if not (3 <= len(seg_n) <= 90):
                continue
            hit = next(((pat, lv) for pat, lv in HEAD_PATTERNS if pat.match(seg_n)), None)
            if hit:
                num = re.match(r"^(\d+)", seg_n)
                if num and int(num.group(1)) >= 1000:   # a year or a page number, not a section number
                    continue
                heads.append((i, hit[1](hit[0].match(seg_n)), seg.strip()))
                break
    # drop table-of-contents repeats: keep the LAST occurrence of an identical heading text
    seen, uniq = {}, []
    for h in heads:
        seen[re.sub(r"[\s.·…]+\d+$", "", h[2])] = h
    uniq = sorted(seen.values())
    ranges = []
    for k, (ln, lv, title) in enumerate(uniq):
        end = (uniq[k + 1][0] - 1) if k + 1 < len(uniq) else len(lines)
        ranges.append((ln, end, lv, title))

    caps = [(i, seg.strip()[:110]) for i, l in enumerate(lines, 1) for seg in re.split(r"\s{3,}", l.strip()) if CAPTION.match(seg)]
    defs = [(i, l.strip()[:110]) for i, l in enumerate(lines, 1) if DEFN.search(l)][:60]
    qtys = [(i, ", ".join(sorted(set(QTY.findall(l)))[:6]) or QTY.search(l).group(0)) for i, l in enumerate(lines, 1) if QTY.search(l)][:60]
    eqns = [(i, l.strip()[:110]) for i, l in enumerate(lines, 1) if EQN.search(l) and len(l.strip()) < 120][:40]
    refs = next((r for r in ranges if re.match(r"(?i)^(references|bibliography|参考文献)", r[3])), None)

    P = lambda ln: printed_of(ln, pages, offset)
    o = ["---",
         "title: TODO(agent)", "title_en: TODO(agent) (or same as title)", "authors: TODO(agent)", "year: TODO(agent)",
         "version_or_edition: TODO(agent)", "venue_or_publisher: TODO(agent)",
         "doc_type: TODO(agent) (paper | thesis | report | standard | specification | patent | manual | chapter | slides | web | dataset card | transcript)",
         "languages: TODO(agent)",
         f"pages: {n_pages if n_pages else 'n/a'}", f"printed_offset: {offset if offset is not None else 'unknown'}",
         f"source_path: {src}", f"sha256: {sha(src)}", f"bytes: {os.path.getsize(src)}", f"text_layer: {tlname} ({len(lines)} lines)",
         "usage: TODO(agent)", f"lens: {lens}", "breakdown_date: TODO(agent)", 'breakdown_by: "TODO(agent) (not peer reviewed)"',
         "coverage: TODO(agent)", "notes: scaffold by breakdown_scaffold.py; headings and L3 lists are candidates to confirm against the page", "---", "",
         "# TODO(agent) title", "", "## Read this first", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
         "TODO(agent): 6–10 plain lines: what it is, what it claims, what it does not do.", "",
         "## Structure map", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
         "| heading (candidate) | level | lines | printed p. |", "|---|---:|---|---|"]
    o += [f"| {t} | {lv} | `{tlname}:{s}-{e}` | {P(s)}–{P(e)} |" for s, e, lv, t in ranges]
    o += ["", "TODO(agent): correct this map to the document's real structure (merge false headings, add missed ones).", ""]
    for s, e, lv, t in ranges:
        o += [f"{'#' * min(lv + 1, 4)} {t}", "", f"Source: {tlname}:{s}-{e} · printed p. {P(s)}-{P(e)}", "", "TODO(agent): faithful summary / translation; verbatim tables, schemas, code, equations.", ""]
    def table(title, cols, cands, label):
        r = [f"## {title}", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
             "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols), "| TODO(agent) |" + " |" * (len(cols) - 1), ""]
        if cands:
            r += [f"<!-- candidates ({label}); confirm each against the page, then delete this block -->"]
            r += [f"<!-- {tlname}:{i} p.{P(i)}: {html.escape(txt)} -->" for i, txt in cands]
            r += [""]
        return r
    o += table("Definitions and vocabulary", ["term", "definition", "locator"], defs, "definition sentences")
    o += table("Claims", ["id", "claim", "kind", "evidence given", "locator"], [], "")
    o += table("Quantities, parameters, units", ["name", "value", "unit", "conditions", "locator"], qtys, "numbers with units")
    o += table("Methods and algorithms", ["name", "inputs", "steps", "outputs", "assumptions", "locator"], eqns, "equation-like lines")
    o += table("Figures, tables, equations", ["id", "what it shows (after reading the page)", "locator", "transcription"], caps, "captions")
    ref_note = [(refs[0], f"reference list at {tlname}:{refs[0]}-{refs[1]}")] if refs else []
    o += table("References that matter", ["work", "why the argument rests on it", "locator"], ref_note, "reference list span")
    o += ["## Verification", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
          "| check | command or method | result | locator |", "|---|---|---|---|", "| TODO(agent) | | | |", "",
          "## What this document does not cover", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
          "| absent topic | grep used | hits |", "|---|---|---|", "| TODO(agent) | | |", "",
          "## Insight", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
          "- [insight] TODO(agent)", "- [limit] TODO(agent)", f"- [implication for {lens}] TODO(agent)", "- [open question] TODO(agent)", "- [next read] TODO(agent)", "",
          "## Executable takeaways", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "",
          "| takeaway | artifact path | kind | proof command | built? |", "|---|---|---|---|---|", "| TODO(agent) | | | | |", "",
          "## Index of terms", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "", "TODO(agent)", "",
          "## Breakdown notes", "", f"Source: {tlname}:1-{len(lines)} · printed p. {P(1)}-{P(len(lines))}", "", "TODO(agent)", ""]
    open(out, "w", encoding="utf-8").write("\n".join(o))
    print(f"scaffold: {out} · {len(ranges)} heading candidates · {len(caps)} captions · {len(defs)} definition lines · "
          f"{len(qtys)} quantity lines · {len(eqns)} equation-like lines · references {'found' if refs else 'not found'} · text layer {tl}")

if __name__ == "__main__":
    main()
