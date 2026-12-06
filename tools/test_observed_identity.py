"""Regression proof for the two public provenance defects found during EP-09 review."""
import json
import unittest

from tools import test_observed_cli as fixture


class ObservedIdentity(unittest.TestCase):
    setUp = fixture.ObservedCLI.setUp
    cli = fixture.ObservedCLI.cli
    write = fixture.ObservedCLI.write
    ingest = fixture.ObservedCLI.ingest

    def test_aliases_cannot_duplicate_one_observed_event(self):
        receipt = fixture.CASES['corrected-launch']
        self.write('alias.json', (self.root / receipt).read_bytes())
        contract = json.loads((self.root / fixture.CONTRACT).read_text())
        contract['steps'].append(dict(contract['steps'][0], id='second-launch'))
        self.write('two.json', json.dumps(contract))
        result = self.cli('observe', 'duplicate-alias', '--contract', 'two.json',
                          '--receipt', receipt, '--receipt', 'alias.json', ok=False)
        self.assertIn('Duplicate receipt identity', result.stderr)
        self.assertFalse((self.root / '.sef/observations/duplicate-alias').exists())
        self.ingest('corrected-launch')
        manifest = self.root / '.sef/observations/corrected-launch/manifest.json'
        record = json.loads(manifest.read_text())
        record['receipts'].append(record['receipts'][0])
        manifest.write_text(json.dumps(record))
        self.assertIn('Duplicate receipt identity', self.cli('drift', 'corrected-launch', ok=False).stderr)

    def test_explicit_ignored_sources_have_real_freshness(self):
        receipt = fixture.CASES['corrected-launch']
        self.write('.gitignore', receipt + '\n')
        self.ingest('corrected-launch')
        self.cli('index')
        node = json.loads(self.cli('explain', 'OBS:corrected-launch:event:0').stdout)['node']
        self.assertEqual(node['reliability'], 'observed')
        self.assertEqual(json.loads(self.cli('drift', 'corrected-launch').stdout)['comparison'], 'match')
        self.write(receipt, (self.root / receipt).read_bytes() + b'\n')
        node = json.loads(self.cli('explain', 'OBS:corrected-launch:event:0', ok=False).stdout)['node']
        self.assertEqual(node['reliability'], 'stale')
        self.cli('index')
        node = json.loads(self.cli('explain', 'OBS:corrected-launch:event:0').stdout)['node']
        self.assertEqual(node['reliability'], 'stale')


if __name__ == '__main__':
    unittest.main()
