"""Bind real implementation CI results to unchanged delivered runtime and proof paths."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
subjects = json.loads((HERE / 'ci-subjects.json').read_text())
required = {'check (3.9)', 'check (3.11)', 'kernel', 'graph'}
for name in ('ci-push.json', 'ci-pr.json'):
    result = json.loads((HERE / name).read_text())
    assert result['headSha'] == subjects['commit']
    assert result['status'] == 'completed'
    jobs = {job['name']: job for job in result['jobs']}
    assert required.issubset(jobs)
    assert all(jobs[job]['conclusion'] == 'success' for job in required)
    expected = 'failure' if result['event'] == 'pull_request' else 'skipped'
    assert jobs['owner-acceptance']['conclusion'] == expected
for name, expected in subjects['sha256'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
print('PASS: push and PR implementation CI; delivered runtime and proof paths retain tested bytes')
print('OPEN: separate owner-acceptance job flags inherited accepted decisions; its actual log is retained')
print('LIMIT: new observation tests ran locally; the original CI workflow remains unchanged')
