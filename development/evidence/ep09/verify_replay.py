"""Verify retained receipt provenance and public replay results, not later real use."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
subprocess.run([sys.executable, str(HERE / 'integrity.py')], check=True)
replay = HERE / 'replay'
cases = json.loads((HERE / 'cases.json').read_text())
comparisons = json.loads((replay / 'comparisons.json').read_text())
commands = json.loads((replay / 'commands.json').read_text())
assert set(comparisons) == set(cases['cases'])
assert len(commands) == len(cases['cases']) * len(('observe', 'flow', 'drift', 'check'))
for index, (run, source) in enumerate(cases['cases'].items()):
    record = json.loads((replay / 'observations' / run / 'manifest.json').read_text())
    for ref in [record['contract'], *record['receipts']]:
        data = (replay / 'observations' / run / (ref['sha256'] + '.json')).read_bytes()
        assert hashlib.sha256(data).hexdigest() == ref['sha256']
        assert data == (replay / 'inputs' / ref['path']).read_bytes()
    for name, sha in record['static_at_ingestion'].items():
        assert hashlib.sha256((replay / 'inputs' / name).read_bytes()).hexdigest() == sha
    receipt = json.loads((ROOT / source).read_text())
    assert record['receipts'] == [{'path': source, 'sha256': cases['sha256'][source]}]
    result = comparisons[run]
    expected = 'match' if run == 'corrected-launch' else 'mismatch'
    assert result['comparison'] == expected
    assert result['events'][0]['receipt'] == receipt
    assert result['steps'][0]['implemented'][0]['present']
    assert result['historical_execution_identity'] == 'unknown'
    assert result['semantic_acceptance'] == 'not evaluated'
    batch = commands[index * 4:(index + 1) * 4]
    assert [row['argv'][2] for row in batch] == ['observe', 'flow', 'drift', 'check']
    assert [row['exit'] for row in batch] == [0, 0, int(expected != 'match'), int(expected != 'match')]
    assert json.loads(batch[1]['stdout']) == result == json.loads(batch[2]['stdout'])
    if expected != 'match':
        assert f'Observed run {run}: mismatch' in batch[3]['stdout']
print('PASS: original receipts, immutable archives, three-view comparisons and VERIFIED rejection agree')
print('OPEN: later natural recurrence and live deployment remain unobserved; replay is detector proof only')
