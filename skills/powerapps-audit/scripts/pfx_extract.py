"""Stage 2 input: write every formula as JSON for the Power Fx compiler.
usage: pfx_extract.py <screens_dir_or_file> <out.json>
Formulas holding Studio's own template placeholders (MaxLength: =DataSourceInfo(%DATACARD_DATASOURCE_NAME.ID%, ...))
are skipped: Studio writes them when it copies form cards and resolves them on paste, but they are not Power Fx."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fxlib
PLACEHOLDER = re.compile(r"%[A-Za-z_]+(?:\.[A-Za-z_]+)*%")
rows, _ = fxlib.rows(sys.argv[1])
keep = [r for r in rows if not PLACEHOLDER.search(fxlib.mask(r['f']))]
with open(sys.argv[2], 'w', encoding='utf-8') as fh:
    json.dump([{'id': f"{r['file']}|{r['name']}|{r['prop']}", 'f': r['f']} for r in keep], fh)
skipped = len(rows) - len(keep)
print(f'{len(keep)} formulas extracted' + (f', {skipped} Studio template placeholders skipped' if skipped else ''))
