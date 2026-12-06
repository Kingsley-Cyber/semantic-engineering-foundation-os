"""Public observed behavior using preserved real receipts and authored tamper contrasts."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

HOME = Path(__file__).resolve().parents[1]
CONTRACT = 'development/evidence/ep09/recovery-launch.json'
CASES = json.loads((HOME / 'development/evidence/ep09/cases.json').read_text())['cases']


class ObservedCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        contract = json.loads((HOME / CONTRACT).read_text())
        paths = {CONTRACT, *CASES.values(), *contract['authority']}
        paths.update(p for step in contract['steps'] for p in step['implementation'])
        for name in paths:
            self.write(name, (HOME / name).read_bytes())

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())
        return path

    def cli(self, command, *args, ok=True):
        proc = subprocess.run([sys.executable, str(HOME / 'sef'), command, '--repo', str(self.root), *args],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stdout + proc.stderr)
        return proc

    def ingest(self, run):
        return json.loads(self.cli('observe', run, '--contract', CONTRACT, '--receipt', CASES[run]).stdout)

    def test_real_contrasts_preserve_three_views_and_immutable_bytes(self):
        for run in CASES:
            self.assertTrue(self.ingest(run)['ingested'])
            directory = self.root / '.sef/observations' / run
            before = {p.name: p.read_bytes() for p in directory.iterdir()}
            manifest = json.loads(before['manifest.json'])
            for ref in [manifest['contract'], *manifest['receipts']]:
                self.assertEqual(before[ref['sha256'] + '.json'], (self.root / ref['path']).read_bytes())
                self.assertEqual(hashlib.sha256(before[ref['sha256'] + '.json']).hexdigest(), ref['sha256'])
            self.assertFalse(self.ingest(run)['ingested'])
            self.assertEqual(before, {p.name: p.read_bytes() for p in directory.iterdir()})
            match = run == 'corrected-launch'
            result = json.loads(self.cli('drift', run, ok=match).stdout)
            self.assertEqual(result['comparison'], 'match' if match else 'mismatch')
            self.assertEqual(result['events'][0]['receipt'], json.loads((HOME / CASES[run]).read_text()))
            self.assertTrue(result['steps'][0]['implemented'][0]['present'])
            self.assertEqual(result['steps'][0]['intended']['expected'], {'exit': 0, 'answer_present': True})
            self.assertEqual(result['historical_execution_identity'], 'unknown')
            self.assertEqual(result['semantic_acceptance'], 'not evaluated')
            self.assertEqual(json.loads(self.cli('flow', run).stdout), result)

    def test_unknown_stale_conflict_and_tamper_are_not_success(self):
        self.assertEqual(json.loads(self.cli('drift', 'absent', ok=False).stdout)['comparison'], 'unknown')
        self.cli('observe', 'empty', '--contract', CONTRACT)
        empty = json.loads(self.cli('drift', 'empty', ok=False).stdout)
        self.assertEqual(empty['comparison'], 'unknown')
        self.assertIsNone(empty['steps'][0]['observed'])
        run = 'corrected-launch'
        self.ingest(run)
        directory = self.root / '.sef/observations' / run
        before = {p.name: p.read_bytes() for p in directory.iterdir()}
        self.write(CASES[run], (self.root / CASES[run]).read_bytes() + b'\n')
        result = json.loads(self.cli('drift', run, ok=False).stdout)
        self.assertEqual(result['comparison'], 'stale')
        self.assertEqual(result['changed'], [CASES[run]])
        failure = self.cli('observe', run, '--contract', CONTRACT, '--receipt', CASES[run], ok=False)
        self.assertIn('Conflicting observation identity', failure.stderr)
        self.assertEqual(before, {p.name: p.read_bytes() for p in directory.iterdir()})
        self.write(CASES[run], (HOME / CASES[run]).read_bytes())
        manifest = json.loads(before['manifest.json'])
        archived = directory / (manifest['receipts'][0]['sha256'] + '.json')
        archived.write_bytes(b'{}')
        self.assertIn('Changed archived observation bytes', self.cli('flow', run, ok=False).stderr)

    def test_graph_observed_edges_and_rebuild_provenance(self):
        for run in CASES:
            self.ingest(run)
        self.cli('index')
        def rows():
            with sqlite3.connect(self.root / '.sef/local/graph.sqlite') as db:
                return list(db.iterdump())
        before = rows()
        self.cli('index')
        self.assertEqual(rows(), before)
        for run in CASES:
            result = json.loads(self.cli('explain', f'OBS:{run}:event:0').stdout)
            self.assertEqual(result['node']['reliability'], 'observed')
            edges = [e for e in result['relationships'] if e['type'] == 'observes']
            self.assertEqual(len(edges), 1)
            self.assertEqual(edges[0]['reliability'], 'observed')
            receipt = json.loads((HOME / CASES[run]).read_text())
            self.assertEqual(edges[0]['exit'], receipt['exit'])
            self.assertEqual(edges[0]['status'], receipt['status'])
            self.assertEqual(edges[0]['supports'][CASES[run]], hashlib.sha256((HOME / CASES[run]).read_bytes()).hexdigest())
        source = 'development/evidence/ep06/recover.py'
        self.write(source, (self.root / source).read_bytes() + b'\n')
        result = json.loads(self.cli('explain', 'OBS:corrected-launch:event:0', ok=False).stdout)
        self.assertTrue(all(e['reliability'] == 'stale' for e in result['relationships']))
        self.cli('index')
        result = json.loads(self.cli('explain', 'OBS:corrected-launch:event:0').stdout)
        self.assertEqual(result['node']['reliability'], 'stale')
        self.assertEqual(json.loads(self.cli('drift', 'corrected-launch', ok=False).stdout)['comparison'], 'stale')

    def test_order_extra_events_validation_and_path_boundary(self):
        failed = CASES['failed-launch']
        corrected = CASES['corrected-launch']
        self.cli('observe', 'extra', '--contract', CONTRACT, '--receipt', corrected, '--receipt', failed)
        self.assertEqual(json.loads(self.cli('drift', 'extra', ok=False).stdout)['comparison'], 'mismatch')
        receipt = json.loads((HOME / corrected).read_text())
        receipt['argv'] = ['different-command']
        self.write('different.json', json.dumps(receipt))
        self.cli('observe', 'different', '--contract', CONTRACT, '--receipt', 'different.json')
        self.assertEqual(json.loads(self.cli('drift', 'different', ok=False).stdout)['comparison'], 'mismatch')
        receipt['exit'] = False
        self.write('invalid.json', json.dumps(receipt))
        self.cli('observe', 'invalid', '--contract', CONTRACT, '--receipt', 'invalid.json', ok=False)
        self.assertFalse((self.root / '.sef/observations/invalid').exists())
        self.cli('observe', '../escape', '--contract', CONTRACT, ok=False)
        self.cli('observe', 'escape', '--contract', '../outside.json', ok=False)
        self.cli('observe', 'duplicate', '--contract', CONTRACT, '--receipt', failed, '--receipt', failed, ok=False)
        (self.root / '.sef/observations/alias').symlink_to(self.root / '.sef/observations/extra', target_is_directory=True)
        self.cli('flow', 'alias', ok=False)


if __name__ == '__main__':
    unittest.main()
