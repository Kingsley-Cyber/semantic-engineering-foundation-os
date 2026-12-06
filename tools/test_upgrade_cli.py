"""Real public Copier migration, customizations, source guards and undo."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LEGACY = '47d760ee2fdbb6a16ee47d41c60fdaadb94298e7'


class UpgradeCLI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source_temp = tempfile.TemporaryDirectory()
        cls.legacy = Path(cls.source_temp.name)
        # This is prior shipped input, not a replacement for the production update implementation.
        names = subprocess.check_output(['git','-C',str(ROOT),'ls-tree','-r','--name-only',LEGACY,'--',
                                         'baseline','skills','kernel','sef','scripts']).decode().splitlines()
        for name in names:
            path=cls.legacy/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(subprocess.check_output(['git','-C',str(ROOT),'show',LEGACY+':'+name]))

    @classmethod
    def tearDownClass(cls):
        cls.source_temp.cleanup()

    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name)
        self.root=self.base/'project'
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        (self.root/'README.md').write_text('Project-owned README; preserve exactly.\n')
        self.call('init',source=self.legacy)
        state=self.root/'development/SESSION_STATE.md'
        (self.root/'context').mkdir()
        state.rename(self.root/'context/state.md')
        manifest=self.root/'foundation.toml'
        manifest.write_text(manifest.read_text().replace('state = "development/SESSION_STATE.md"','state = "context/state.md"'))
        (self.root/'AGENTS.md').write_text((self.root/'AGENTS.md').read_text()+'\nProject rule: preserve the native parser.\n')
        (self.root/'untracked.txt').write_text('Unrelated work\n')

    def call(self,*args,ok=True,source=ROOT):
        result=subprocess.run([sys.executable,str(source/'sef'),*args[:1],'--repo',str(self.root),*args[1:]]
                              if args[0]!='upgrade' else
                              [sys.executable,str(source/'sef'),*args[:2],'--repo',str(self.root),*args[2:]],
                              capture_output=True,text=True)
        self.assertEqual(result.returncode==0,ok,result.stdout+result.stderr)
        return result

    def test_applied_upgrade_preserves_customizations_and_undo_preserves_later_work(self):
        bundle=self.base/'bundle'
        preserved={name:(self.root/name).read_bytes() for name in ('README.md','AGENTS.md','context/state.md','untracked.txt')}
        self.call('check')
        prepared=self.call('upgrade','prepare','--output',str(bundle))
        plan=json.loads(prepared.stdout)
        self.assertEqual(plan['from'],'1.0.0')
        self.assertEqual(plan['to'],'1.1.0')
        self.assertEqual(plan['copier'],'9.19.1')
        self.assertIn('BASELINE-UPGRADE.md',plan['changes'])
        self.assertIn('upgrade prepare',(bundle/'changes.diff').read_text())
        before_answers=(self.root/'.copier-answers.yml').read_bytes()
        before_manifest=(self.root/'foundation.toml').read_bytes()
        applied=json.loads(self.call('upgrade','apply','--bundle',str(bundle)).stdout)
        self.assertEqual(applied['status'],'applied')
        import yaml,tomllib
        self.assertEqual(yaml.safe_load((self.root/'.copier-answers.yml').read_text())['baseline_version'],'1.1.0')
        doc=tomllib.loads((self.root/'foundation.toml').read_text())
        self.assertNotIn('version',doc['foundation'])
        self.assertEqual(doc['roles']['state'],'context/state.md')
        self.assertEqual(doc['foundation']['adopted_modules'],tomllib.loads(before_manifest.decode())['foundation']['adopted_modules'])
        self.assertEqual(doc['foundation']['project_overrides'],tomllib.loads(before_manifest.decode())['foundation']['project_overrides'])
        for name,data in preserved.items():
            self.assertEqual((self.root/name).read_bytes(),data,name)
        self.call('check')
        self.assertIn('upgrade prepare',(self.root/'.agents/skills/baseline-upgrade/SKILL.md').read_text())
        self.assertIn('context/state.md',self.call('resume').stdout)
        (self.root/'later.txt').write_text('Later unrelated work\n')
        upgraded=(self.root/'BASELINE-UPGRADE.md').read_bytes()
        (self.root/'BASELINE-UPGRADE.md').write_text('Changed after upgrade\n')
        self.assertIn('Undo conflict',self.call('upgrade','undo','--bundle',str(bundle),ok=False).stderr)
        (self.root/'BASELINE-UPGRADE.md').write_bytes(upgraded)
        undone=json.loads(self.call('upgrade','undo','--bundle',str(bundle)).stdout)
        self.assertEqual(undone['status'],'undone')
        self.assertEqual((self.root/'.copier-answers.yml').read_bytes(),before_answers)
        self.assertEqual((self.root/'foundation.toml').read_bytes(),before_manifest)
        self.assertFalse((self.root/'BASELINE-UPGRADE.md').exists())
        self.assertEqual((self.root/'later.txt').read_text(),'Later unrelated work\n')
        self.call('check')

    def test_source_drift_refuses_before_application(self):
        bundle=self.base/'bundle'
        self.call('upgrade','prepare','--output',str(bundle))
        original=(self.root/'.copier-answers.yml').read_bytes()
        (self.root/'untracked.txt').write_text('Changed after review\n')
        result=self.call('upgrade','apply','--bundle',str(bundle),ok=False)
        self.assertIn('Source drift',result.stderr)
        self.assertEqual((self.root/'.copier-answers.yml').read_bytes(),original)
        self.assertFalse((self.root/'BASELINE-UPGRADE.md').exists())

    def test_declared_override_and_copier_merge_conflicts_refuse(self):
        manifest=self.root/'foundation.toml'
        manifest.write_text(manifest.read_text().replace('project_overrides = [','project_overrides = ["BASELINE-UPGRADE.md", '))
        bundle=self.base/'override'
        result=self.call('upgrade','prepare','--output',str(bundle),ok=False)
        plan=json.loads(result.stdout)
        self.assertEqual(plan['status'],'conflicted')
        self.assertEqual(plan['changes']['BASELINE-UPGRADE.md']['classification'],'conflicts with an override')
        self.call('upgrade','apply','--bundle',str(bundle),ok=False)
        self.assertFalse((self.root/'BASELINE-UPGRADE.md').exists())
        # A second case makes an actual Copier conflict on the changed skill, with no override declaration.
        manifest.write_text(manifest.read_text().replace('"BASELINE-UPGRADE.md", ',''))
        skill=self.root/'.agents/skills/baseline-upgrade/SKILL.md'
        skill.write_text('Local migration policy replaces the upstream skill.\n')
        bundle=self.base/'merge-conflict'
        plan=json.loads(self.call('upgrade','prepare','--output',str(bundle),ok=False).stdout)
        self.assertTrue(any('Copier rejected' in c for c in plan['conflicts']))
        self.assertEqual(skill.read_text(),'Local migration policy replaces the upstream skill.\n')
        self.call('upgrade','apply','--bundle',str(bundle),ok=False)


if __name__=='__main__':
    unittest.main()
