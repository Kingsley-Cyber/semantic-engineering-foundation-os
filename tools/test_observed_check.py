"""A12 check through the public CLI against preserved failure receipts."""
import json
import unittest

from tools import test_observed_cli as fixture


class ObservedCheck(unittest.TestCase):
    cli = fixture.ObservedCLI.cli
    write = fixture.ObservedCLI.write
    ingest = fixture.ObservedCLI.ingest

    def setUp(self):
        fixture.ObservedCLI.setUp(self)
        self.write('foundation.toml', 'version = 1\n[roles]\nstate = "state.md"\ntraceability = ["trace.md"]\n[check]\nrequired_sections = ["Next action"]\n')
        self.write('state.md', '## Next action\nReview the observed launch.\n')
        for run in fixture.CASES:
            self.ingest(run)

    def trace(self, runs, status='VERIFIED'):
        self.write('trace.md', '| Requirement | Status | Implemented by (paths) | Evidence | Observed runs |\n'
                   '|---|---|---|---|---|\n'
                   f'| launch | {status} | `development/evidence/ep06/recover.py` | `{fixture.CASES["corrected-launch"]}` | {runs} |\n')

    def test_real_recurrence_replay_rejects_false_verified_with_existing_module(self):
        for run in ('failed-launch', 'repeated-failed-launch'):
            self.trace(run)
            result = self.cli('check', ok=False)
            self.assertIn(f'Observed run {run}: mismatch', result.stdout)
            self.assertNotIn('missing implemented', result.stdout)
            self.trace(run, 'IMPLEMENTED')
            self.cli('check')
        self.trace('corrected-launch')
        self.cli('check')
        self.trace('corrected-launch; failed-launch')
        self.assertIn('failed-launch: mismatch', self.cli('check', ok=False).stdout)

    def test_unknown_stale_and_corrupt_evidence_block_verified(self):
        self.trace('absent')
        self.assertIn('absent: unknown', self.cli('check', ok=False).stdout)
        self.trace('-')
        self.assertIn('Observed runs is empty', self.cli('check', ok=False).stdout)
        self.trace('corrected-launch')
        path = self.root / fixture.CASES['corrected-launch']
        original = path.read_bytes()
        path.write_bytes(original + b'\n')
        self.assertIn('corrected-launch: stale', self.cli('check', ok=False).stdout)
        path.write_bytes(original)
        self.cli('check')
        directory = self.root / '.sef/observations/corrected-launch'
        record = json.loads((directory / 'manifest.json').read_text())
        (directory / (record['receipts'][0]['sha256'] + '.json')).write_bytes(b'{}')
        self.assertIn('invalid evidence', self.cli('check', ok=False).stdout)


if __name__ == '__main__':
    unittest.main()
