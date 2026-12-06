"""Check frozen EP-09 source identities without changing the evidence."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
originals = json.loads((HERE / 'originals.json').read_text())
for name, expected in originals.items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
cases = json.loads((HERE / 'cases.json').read_text())
for name, expected in cases['sha256'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
for name in ('contract.md', 'cases.json', 'recovery-launch.json', 'originals.json'):
    path = 'development/evidence/ep09/' + name
    frozen = subprocess.check_output(['git', 'show', '8d514a7:' + path], cwd=ROOT)
    assert (ROOT / path).read_bytes() == frozen, path
print('PASS:', len(originals), 'original paths and all frozen EP-09 inputs retain their bytes')
