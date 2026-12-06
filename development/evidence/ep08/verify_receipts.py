"""Verify archived P8 command outcomes and source identities, not semantic acceptance."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
subprocess.run([sys.executable,str(HERE/'integrity.py')],check=True)
proof=json.loads((HERE/'existing/proof.json').read_text())
events=json.loads((HERE/'existing/commands.json').read_text())
assert proof['native_exits']==[0,0]
assert proof['before_upgrade']==proof['restored']
assert proof['live_source_unchanged'] and not proof['live_applied']
assert [e['exit'] for e in events].count(1)==1
assert '.copier-answers.yml' in next(e['stderr'] for e in events if e['exit']==1)
assert all(e['exit'] in (0,1) for e in events)
for folder in ('upgrade','live-upgrade'):
    plan=json.loads((HERE/'existing'/folder/'plan.json').read_text())
    assert plan['status']=='prepared' and not plan['conflicts']
    assert plan['from']=='1.0.0' and plan['to']=='1.1.0'
    for name,digest in plan['template_sources'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    assert all(proof['before_upgrade'][name]==proof['after_upgrade'][name]
               for name in proof['before_upgrade'] if name not in plan['changes'])
receipt=json.loads((HERE/'existing/upgrade/application.json').read_text())
assert receipt['status']=='undone' and receipt['check_errors']==receipt['undo_check_errors']==[]
assert receipt['snapshot']['commit']
assert not (HERE/'existing/live-upgrade/application.json').exists()
for log,count in (('final-prototype.log',48),('final-kernel.log',28),('final-graph.log',7)):
    text=(HERE/log).read_text()
    assert f'Ran {count} tests in ' in text and text.rstrip().endswith('OK'),log
for name in ('fleet-audit.json','weekly-audit.json'):
    audit=json.loads((HERE/name).read_text())
    assert audit['read_only'] and len(audit['repositories'])==2
    assert all(any('No foundation.toml' in error for error in row['issues']) for row in audit['repositories'])
    assert all(row['lookup']=='observed' for row in audit['upstream'])
print('PASS: captured migration/undo, unchanged native checks, all suites, actual audit reports and current template identities')
print('LIMIT: scratch execution; live application, weekly installation and independent acceptance remain unobserved')
