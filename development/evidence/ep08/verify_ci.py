"""Bind actual CI job results to unchanged delivered implementation/proof files."""
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
subjects=json.loads((HERE/'ci-subjects.json').read_text())
required={'check (3.9)','check (3.11)','kernel','graph'}
for filename in ('ci-push.json','ci-pr.json'):
    result=json.loads((HERE/filename).read_text())
    assert result['headSha']==subjects['commit']
    assert result['status']=='completed'
    jobs={job['name']:job for job in result['jobs']}
    assert required.issubset(jobs)
    assert all(jobs[name]['conclusion']=='success' for name in required)
    expected='failure' if result['event']=='pull_request' else 'skipped'
    assert jobs['owner-acceptance']['conclusion']==expected
for name,expected in subjects['blobs'].items():
    observed=subprocess.check_output(['git','hash-object','--no-filters','--stdin'],input=(ROOT/name).read_bytes(),cwd=ROOT).decode().strip()
    assert observed==expected,name
print('PASS: push and PR implementation jobs; all',len(subjects['blobs']),'delivered subjects retain their tested bytes')
print('OWNER GAP: separate accepted-decision review fails; its actual log is retained')
