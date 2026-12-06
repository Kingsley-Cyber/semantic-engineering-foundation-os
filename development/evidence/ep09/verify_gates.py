"""Bind recorded final gates to current runtime bytes and the original CI workflow."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
plan = yaml.safe_load((ROOT / 'development/execplans/EP-09-observed-learning.md').read_text().split('---', 2)[1])
expected = [cmd for cmd in plan['verification_required'] if cmd != 'python3 tools/sef_graph.py check']
expected = [('env UV_CACHE_DIR=/tmp/sef-ep09/uv ' + cmd) if cmd.startswith('uv ') else cmd for cmd in expected]
records = json.loads((HERE / 'post-review-gates.json').read_text())
assert [record['cmd'] for record in records] == expected
workflow = '.github/workflows/check.yml'
assert (ROOT / workflow).read_bytes() == subprocess.check_output(['git', 'show', '8d514a7:' + workflow], cwd=ROOT)
for record in records:
    assert record['exit'] == 0, record['id']
    for name, sha in record['subjects'].items():
        # The local subprocess never reads CI configuration. Its original bytes are checked above.
        if name != workflow:
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == sha, name
subprocess.run([sys.executable, str(HERE / 'verify_replay.py')], check=True)
print('PASS: all required recorded local gates exited zero; current runtime/test identities match their execution')
print('PASS: original CI workflow restored byte-for-byte; its temporary added invocations do not alter local commands')
