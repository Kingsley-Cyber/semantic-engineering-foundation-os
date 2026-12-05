#!/usr/bin/env python3
"""figures.py <pdf> <pdf_page> <out.png> [--dpi 200] [--crop x y w h]

Renders one PDF page (or a region of it, in pixels at the chosen dpi) to PNG for a figure
record, and prints the SHA-256 of the PNG. Never modifies the PDF. Needs `pdftoppm` (poppler).
Measure the crop box by rendering the whole page first, then re-run with --crop.
Python >= 3.9 stdlib only.
"""
import hashlib, os, shutil, subprocess, sys, tempfile

def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    pdf, page, out = a[0], int(a[1]), a[2]
    dpi = a[a.index("--dpi") + 1] if "--dpi" in a else "200"
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm not found (install poppler)")
    cmd = ["pdftoppm", "-png", "-r", dpi, "-f", str(page), "-l", str(page), "-singlefile"]
    if "--crop" in a:
        i = a.index("--crop")
        x, y, w, h = a[i + 1:i + 5]
        cmd += ["-x", x, "-y", y, "-W", w, "-H", h]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(cmd + [pdf, os.path.join(td, "fig")], check=True)
        shutil.move(os.path.join(td, "fig.png"), out)
    print(f"{out} sha256 {hashlib.sha256(open(out, 'rb').read()).hexdigest()}")

if __name__ == "__main__":
    main()
