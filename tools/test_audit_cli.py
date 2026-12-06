"""Public audit contracts with real repositories, identity changes and failures."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AuditCLI(unittest.TestCase):
    def test_fleet_reports_failures_versions_and_identity_drift_without_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            project = base / 'adopted'
            subprocess.run(['git', 'init', '-q', str(project)], check=True)
            def cli(*args):
                return subprocess.run([sys.executable, str(ROOT/'sef'), *args], capture_output=True, text=True)
            init = cli('init', '--repo', str(project))
            self.assertEqual(init.returncode, 0, init.stderr)
            state = project/'development/SESSION_STATE.md'
            (project/'source.py').write_text('value = 1\n')
            state.touch()
            # Exercise the existing hook's identity observation, without manufacturing metadata.
            hook = subprocess.run([sys.executable, str(ROOT/'kernel/hooks/continuity.py'), '--host', 'codex'],
                                  input=json.dumps({'hook_event_name':'SessionStart','cwd':str(project)}),
                                  capture_output=True,text=True)
            self.assertEqual(hook.returncode, 0, hook.stderr)
            source = project/'source.py'
            timestamp = source.stat()
            source.write_text('value = 2\n')
            os.utime(source, ns=(timestamp.st_atime_ns,timestamp.st_mtime_ns))
            (project/'GOALS.md').unlink()
            plain = base/'unadopted'; plain.mkdir()
            registry = base/'registry.toml'
            registry.write_text('repositories = ["adopted", "unadopted", "missing"]\n')
            def inventory():
                return {str(p.relative_to(base)): (p.read_bytes(),p.stat().st_mtime_ns)
                        for p in base.rglob('*') if p.is_file() and not p.is_symlink()}
            before = inventory()
            result = cli('audit','--all','--registry',str(registry),'--offline')
            self.assertEqual(result.returncode,1,result.stderr)
            report=json.loads(result.stdout)
            self.assertEqual(before,inventory())
            rows=report['repositories']
            self.assertEqual(len(rows),3)
            self.assertEqual(rows[0]['baseline_version'],(ROOT/'baseline/BASELINE_VERSION').read_text().strip())
            self.assertFalse(rows[0]['upgrade_available'])
            self.assertEqual(rows[0]['state_freshness'],'stale')
            self.assertIn('source.py',rows[0]['changed_paths'])
            self.assertTrue(any('GOALS.md' in e for e in rows[0]['check_errors']))
            self.assertTrue(any('No foundation.toml' in e for e in rows[1]['issues']))
            self.assertEqual(rows[2]['issues'],['Repository directory is missing'])
            self.assertTrue(all(r['lookup']=='unavailable: explicitly offline' for r in report['upstream']))


if __name__ == '__main__':
    unittest.main()
