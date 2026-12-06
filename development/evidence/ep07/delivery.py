#!/usr/bin/env python3
"""Bind observed CI jobs to tested bytes and check the next-run handoff."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from development.codex_build import active_plan, plan_state


def main():
    subjects = json.loads((HERE / 'ci-subjects.json').read_text())
    for filename in ('ci-push.json', 'ci-pr.json'):
        run = json.loads((HERE / filename).read_text())
        assert run['status'] == 'completed' and run['headSha'] == subjects['commit'], filename
        assert run['conclusion'] == ('success' if run['event'] == 'push' else 'failure'), filename
        jobs = run['jobs']
        assert jobs, filename
        for job in jobs:
            assert job['status'] == 'completed'
            if job['name'] == 'owner-acceptance':
                expected = 'failure' if run['event'] == 'pull_request' else 'skipped'
                assert job['conclusion'] == expected
            else:
                assert job['conclusion'] == 'success', job['name']
    for path, digest in subjects['sha256'].items():
        data = (ROOT / path).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, path
        tested = subprocess.run(['git', 'show', subjects['commit'] + ':' + path], cwd=ROOT,
                                capture_output=True, check=True).stdout
        assert tested == data, path
    expected = ROOT / 'development/execplans/EP-08-audit-upgrade.md'
    assert active_plan(ROOT) == expected
    assert plan_state(ROOT / 'development/execplans/EP-07-knowledge-seed.md') == 'done'
    assert '| OS-17 |' in (ROOT / 'development/OWNER_STEPS.md').read_text()
    print(json.dumps(dict(commit=subjects['commit'], unchanged_tested_paths=len(subjects['sha256']),
                          implementation_ci='PASS', owner_acceptance='Inherited failure retained',
                          active_plan=str(expected.relative_to(ROOT)), ep07='done')))


if __name__ == '__main__':
    main()
