#!/usr/bin/env python3
"""extract_text.py <pdf> <out_dir> [--printed-offset N]

Writes, for one PDF:
  <stem>.txt              whole text layer (pdftotext -layout), the file cited as <stem>.txt:<line>
  <stem>.pages.json       per PDF page: first/last line in <stem>.txt, char count, printed page,
                          method (text_layer | ocr | empty), and an OCR file when used
  <stem>.ocr.p<N>.txt     OCR sidecar for page N when its text layer is empty or nearly empty (tesseract);
                          the main .txt is never altered, so existing line citations stay valid

Printed page = PDF page - offset (pass --printed-offset; default 0 = unknown, recorded as null).
Needs `pdftotext` (poppler). `pdftoppm` + `tesseract` are optional and used only for the OCR fallback.
Never modifies the PDF.
"""
import json, os, shutil, subprocess, sys, tempfile

MIN_CHARS = 40  # a page with fewer non-space characters is treated as having no usable text layer

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout

def page_count(pdf):
    out = run(["pdfinfo", pdf]) if shutil.which("pdfinfo") else ""
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return int(line.split()[1])
    return None

def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    pdf, out = args[0], args[1]
    offset = int(args[args.index("--printed-offset") + 1]) if "--printed-offset" in args else None
    if not shutil.which("pdftotext"):
        sys.exit("pdftotext not found (install poppler)")
    os.makedirs(out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(pdf))[0]
    n = page_count(pdf)
    # one whole-document pass, byte-identical to `pdftotext -layout <pdf>`; pages split on form feeds
    whole = run(["pdftotext", "-layout", pdf, "-"])
    chunks = whole.split("\f")
    if chunks and chunks[-1].strip() == "":
        chunks = chunks[:-1]
    pages, line_no = [], 1
    for p, txt in enumerate(chunks, 1):
        nlines = txt.count("\n") + (0 if txt.endswith("\n") or txt == "" else 1)
        first, last = line_no, line_no + max(nlines, 1) - 1
        line_no = last + 1
        method, ocr_file = "text_layer", None
        if len(txt.replace(" ", "").replace("\n", "")) < MIN_CHARS:
            method = "empty"
            if shutil.which("pdftoppm") and shutil.which("tesseract"):
                with tempfile.TemporaryDirectory() as td:
                    run(["pdftoppm", "-r", "300", "-f", str(p), "-l", str(p), "-png", pdf, os.path.join(td, "pg")])
                    img = os.path.join(td, sorted(os.listdir(td))[0])
                    langs = run(["tesseract", "--list-langs"])
                    ocr = run(["tesseract", img, "-"] + (["-l", "eng+jpn"] if "jpn" in langs else []))
                ocr_file = f"{stem}.ocr.p{p}.txt"
                with open(os.path.join(out, ocr_file), "w", encoding="utf-8") as f:
                    f.write(ocr)
                method = "ocr_sidecar"
        pages.append({"pdf_page": p, "printed_page": (p - offset) if offset is not None else None,
                      "first_line": first, "last_line": last, "chars": len(txt), "method": method, "ocr_file": ocr_file})
    all_lines = None
    with open(os.path.join(out, stem + ".txt"), "w", encoding="utf-8") as f:
        f.write(whole)
    with open(os.path.join(out, stem + ".pages.json"), "w", encoding="utf-8") as f:
        json.dump({"pdf": os.path.basename(pdf), "pages": pages, "printed_offset": offset}, f, indent=1, sort_keys=True)
        f.write("\n")
    weak = [p["pdf_page"] for p in pages if p["method"] != "text_layer"]
    print(f"{stem}: {len(pages)} pages (pdfinfo: {n}), {whole.count(chr(10))} lines; pages without a text layer: {weak or 'none'}")

if __name__ == "__main__":
    main()
