"""Retain public-command replay of frozen real receipts; do not launch a provider."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[2]
CONTRACT = 'development/evidence/ep09/recovery-launch.json'


def capture(output):
    output.mkdir(parents=True, exist_ok=False)
    cases = json.loads((HERE / 'cases.json').read_text())['cases']
    contract = json.loads((HOME / CONTRACT).read_text())
    names = {CONTRACT, *cases.values(), *contract['authority']}
    names.update(p for step in contract['steps'] for p in step['implementation'])
    records = []
    with tempfile.TemporaryDirectory(prefix='sef-observed-') as temporary:
        root = Path(temporary).resolve()
        subprocess.run(['git', 'init', '-q', str(root)], check=True)
        for name in sorted(names):
            for directory in (root, output / 'inputs'):
                target = directory / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((HOME / name).read_bytes())
        (root / 'foundation.toml').write_text('version = 1\n[roles]\nstate = "state.md"\ntraceability = ["trace.md"]\n[check]\nrequired_sections = ["Next action"]\n')
        (root / 'state.md').write_text('## Next action\nInspect the source-backed launch comparison.\n')
        def cli(command, *args):
            argv = [sys.executable, str(HOME / 'sef'), command, '--repo', str(root), *args]
            proc = subprocess.run(argv, capture_output=True, text=True)
            records.append({'argv': argv, 'exit': proc.returncode, 'stdout': proc.stdout, 'stderr': proc.stderr})
            (output / 'commands.json').write_text(json.dumps(records, indent=2) + '\n')
            return proc
        comparisons = {}
        for run, receipt in cases.items():
            imported = cli('observe', run, '--contract', CONTRACT, '--receipt', receipt)
            assert imported.returncode == 0, imported.stderr
            inspected = cli('flow', run)
            assert inspected.returncode == 0, inspected.stderr
            comparisons[run] = json.loads(inspected.stdout)
            drift = cli('drift', run)
            expected = 0 if run == 'corrected-launch' else 1
            assert drift.returncode == expected, drift.stdout + drift.stderr
            trace = ('| Requirement | Status | Implemented by (paths) | Evidence | Observed runs |\n'
                     '|---|---|---|---|---|\n'
                     f'| launch | VERIFIED | `development/evidence/ep06/recover.py` | `{receipt}` | {run} |\n')
            (root / 'trace.md').write_text(trace)
            (output / (run + '-trace.md')).write_text(trace)
            checked = cli('check')
            assert checked.returncode == expected, checked.stdout + checked.stderr
        (output / 'comparisons.json').write_text(json.dumps(comparisons, indent=2) + '\n')
        for name in ('foundation.toml', 'state.md'):
            shutil.copyfile(root / name, output / 'inputs' / name)
        shutil.copytree(root / '.sef/observations', output / 'observations')
    print('PASS: both historical failures rejected; permitted launch matches the mechanical contract')
    print('LIMIT: replay of original receipts; no new provider execution or later natural recurrence')


if __name__ == '__main__':
    capture(Path(sys.argv[1]).resolve())
