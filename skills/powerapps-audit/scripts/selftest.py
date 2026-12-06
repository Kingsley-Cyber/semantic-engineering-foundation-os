"""Prove the audit catches what it claims: copy a screens folder to a temp dir, plant one error per check,
run run_audit.sh on the copy, and confirm each plant is reported. Never touches the original folder.
usage: selftest.py <screens_dir>"""
import os, sys, re, shutil, subprocess, tempfile, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fxlib

PLANT = '''- btnPlantedDead:
    Control: Classic/Button@2.2.0
    Properties:
      OnSelect: |-
        =Set(varPlantedType, "text");;Set(varPlantedType, 1);Set(varPlantedRec, First(Filter(colPlanted, true)));Set(varPlantedRepeat, 1);Set(varPlantedRepeat, 1);IfError(ClearCollect(colPlantedIfe, {a: 1}), Notify("x"))
      Text: =lblPlantedMissing.Text & varPlantedNeverSet
      Visible: =false
      Visible: =false
- btnPlantedLoads:
    Control: Classic/Button@2.2.0
    Properties:
      OnSelect: |-
        =IfError(ClearCollect(colPlantedA, Filter(PlantedListA, Title <> "x")), Clear(colPlantedA));ClearCollect(colPlantedB, PlantedListB)
'''
# the same button in the baseline reads a column through the JSON wrapper; the target reads it directly
TOLERANT = '''- btnPlantedTolerant:
    Control: Classic/Button@2.2.0
    Properties:
      OnSelect: |-
        =ForAll(colPlanted As row, {BODY})
'''
BASE_BODY = 'With({j: ParseJSON(JSON(row, JSONFormat.IgnoreUnsupportedTypes))}, Set(varPlantedX, IfError(Text(j.PlantedCol), Blank())))'
TARGET_BODY = 'Set(varPlantedX, row.PlantedCol);Notify(FirstError.Observed)'
EXPECT = [
    ('compiler: syntax error from ;;', r'SYNTAX \S*btnPlantedDead\|OnSelect'),
    ('schema: duplicate YAML key', r'DUPLICATE-KEY .*Visible'),
    ('xref: missing control', r'MISSING-CONTROL .*lblPlantedMissing'),
    ('xref: variable read but never set', r'READ-NEVER-SET varPlantedNeverSet'),
    ('scan: First(Filter()) lead', r'btnPlantedDead\|OnSelect :: First\(Filter\(colPlanted'),
    ('structure: type conflict', r'TYPE-CONFLICT variable varPlantedType'),
    ('structure: dead hidden control', r'DEAD-CONTROL \S*btnPlantedDead'),
    ('repeats: repeated statement', r'REPEAT \S*btnPlantedDead\|OnSelect: Set\(varPlantedRepeat'),
    ('structure: IfError table vs Boolean', r'IFERROR-TYPE \S*btnPlantedDead\|OnSelect'),
    ('baseline: tolerant read made direct', r'TOLERANT-READ-REMOVED \S*btnPlantedTolerant\|OnSelect: row\.PlantedCol'),
    ('triage: planted codes ranked', r'Triage order[\s\S]*\n  SYNTAX\s+\d+\s+0\.\d\d'),
    ('scan: literal predicate', r'btnPlantedDead\|OnSelect :: Filter\(colPlanted, true\)'),
    ('scan: loads in sequence, one inside IfError, lists read once', r'btnPlantedLoads\|OnSelect :: IfError\(ClearCollect\(colPlantedA.*\|\| ClearCollect\(colPlantedB'),
    ('baseline: error-record fields are not new columns', r'!NEW-FIELD Observed:'),
]

def triage_rows(text):
    block = text.split('Triage order', 1)[1] if 'Triage order' in text else ''
    return sorted(re.findall(r'(?m)^  (\S+)\s+(\d+)\s+\d\.\d\d', block))

def ledger_checks(tmp):
    """the counting rules in references/bayes.md, and saves that leave an unchanged ledger byte-identical"""
    import beliefs, calibrate
    soft = {'id': 't1', 'scope': 'studio', 'evidence': [
        {'type': t, 'date': '2026-01-01', 'note': f'{t} {k}'} for t in ('third_party_ai', 'reasoning') for k in range(3)]}
    look = {'id': 't2', 'scope': 'studio', 'evidence': [
        {'type': 'studio_indirect', 'against': True, 'date': '2026-01-01', 'note': 'ran fine', 'fact': 'f1'},
        {'type': 'studio_observed', 'against': True, 'date': '2026-01-02', 'note': 'checked in Studio', 'fact': 'f1'}]}
    stable = True
    for m in (beliefs, calibrate):
        orig = m.LEDGER; m.LEDGER = os.path.join(tmp, os.path.basename(orig)); shutil.copy(orig, m.LEDGER)
        try:
            before = open(m.LEDGER, encoding='utf-8').read(); m.save(m.load())
            stable = stable and open(m.LEDGER, encoding='utf-8').read() == before
        finally:
            m.LEDGER = orig
    return [('ledger: repeated AI and reasoning entries stay plausible (0.75)', abs(beliefs.posterior(soft) - 0.75) < 1e-9),
            ('ledger: a second look at one observation counts once', abs(beliefs.posterior(look) - 1 / 11) < 1e-9),
            ('ledgers: saving an unchanged ledger leaves it byte-identical', stable)]

def plant(path, block):
    lines = open(path, encoding='utf-8').read().split('\n')
    i = next(k for k, l in enumerate(lines) if l.strip() == 'Children:')
    j = next(k for k in range(i + 1, len(lines)) if lines[k].strip().startswith('- '))
    ind = len(lines[j]) - len(lines[j].lstrip())
    lines[j:j] = [' ' * ind + l if l else l for l in block.rstrip('\n').split('\n')]
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))

def main(src):
    tmp = tempfile.mkdtemp(prefix='powerapps-audit-selftest-')
    try:
        dst = os.path.join(tmp, 'screens'); base = os.path.join(tmp, 'baseline')
        for d_ in (dst, base):
            shutil.copytree(src, d_, ignore=shutil.ignore_patterns('.work'))
        files = [p for p, d, _, err in fxlib.discover(dst) if d and d.get('Screens')]
        assert files, 'no screen files found'
        path = files[0]
        plant(path, PLANT + TOLERANT.replace('{BODY}', TARGET_BODY))
        plant(os.path.join(base, os.path.relpath(path, dst)), TOLERANT.replace('{BODY}', BASE_BODY))
        env = dict(os.environ, POWERAPPS_AUDIT_WORK=os.path.join(tmp, 'work'))
        res = subprocess.run([os.path.join(HERE, '..', 'run_audit.sh'), dst, '--baseline', base, '--limit', '400'],
                             capture_output=True, text=True, env=env)
        out = res.stdout + res.stderr
        compiler_ran = 'stage2 compiler:' in out
        fails = total = 0
        for label, pat in EXPECT:
            if label.startswith('compiler') and not compiler_ran:
                print(f'  SKIP  {label} (no dotnet SDK or Docker)'); continue
            neg = pat.startswith('!')
            ok = (re.search(pat[1:] if neg else pat, out) is None) == neg
            fails += not ok; total += 1
            print(f"  {'PASS' if ok else 'FAIL'}  {label}")
        full = os.path.join(tmp, 'full-output.txt'); open(full, 'w', encoding='utf-8').write(out)
        again = subprocess.run([sys.executable, os.path.join(HERE, 'calibrate.py'), 'triage', full], capture_output=True, text=True).stdout
        checks = [('triage: rereading the full output counts each code once', bool(triage_rows(out)) and triage_rows(out) == triage_rows(again))]
        for label, ok in checks + ledger_checks(tmp):
            fails += not ok; total += 1
            print(f"  {'PASS' if ok else 'FAIL'}  {label}")
        print(f'selftest: {total - fails}/{total} checks passed' + ('' if compiler_ran else ' (compiler skipped)'))
        if fails:
            print(out[-3000:])
        return fails
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1]) else 0)
