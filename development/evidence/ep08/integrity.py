"""Check the D-045 exception and all frozen original source/test identities."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
originals = json.loads((Path(__file__).with_name('originals.json')).read_text())
for name, digest in originals.items():
    data = (ROOT / name).read_bytes()
    if name == 'tools/test_baseline.py':
        replacement = ('        self.assertEqual(__import__("yaml").safe_load((self.root / ".copier-answers.yml").read_text())["baseline_version"],\n'
                       '                         (ROOT / "baseline/BASELINE_VERSION").read_text().strip())\n'
                       '        self.assertNotIn("version", doc["foundation"])')
        assert data.decode().count(replacement) == 1
        data = data.decode().replace(replacement, '        self.assertEqual(doc["foundation"]["version"], "1.0.0")').encode()
    assert hashlib.sha256(data).hexdigest() == digest, name
row = next(l for l in (ROOT/'development/DECISIONS.md').read_text().splitlines() if l.startswith('| D-045'))
assert row + '\n' == Path(__file__).with_name('supplied-decision.txt').read_text()
print('PASS: all',len(originals),'frozen paths and supplied D-045; only the exact authorized assertion replacement')
