"""Compose captured EP-04 adoption, baseline prerequisite and public P8 migration."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from development.adoption.ep04 import adoption
from kernel.sef import file_identities

LEGACY='47d760ee2fdbb6a16ee47d41c60fdaadb94298e7'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','apply-prerequisite','undo-prerequisite'))
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--repo',type=Path)
    args=parser.parse_args()
    output=args.output.resolve()
    if args.action!='prepare':
        if args.repo is None:
            parser.error('--repo is required')
        adoption.change(args.repo.resolve(),json.loads((output/'prerequisite-source.json').read_text()),
                        json.loads((output/'prerequisite.json').read_text()),output/'prerequisite.patch',
                        reverse=args.action=='undo-prerequisite')
        print(args.action+' verified')
        return
    output.mkdir(parents=True,exist_ok=False)
    events=[]
    def run(argv,cwd=ROOT,expected=0):
        proc=subprocess.run([str(a) for a in argv],cwd=cwd,capture_output=True,text=True,
                            env=dict(os.environ,UV_CACHE_DIR='/tmp/sef-ep08/uv'))
        events.append(dict(argv=[str(a) for a in argv],cwd=str(cwd),exit=proc.returncode,stdout=proc.stdout,stderr=proc.stderr))
        (output/'commands.json').write_text(json.dumps(events,indent=2)+'\n')
        if proc.returncode!=expected:
            raise RuntimeError('Unexpected exit: '+str(argv)+'\n'+proc.stderr)
        return proc
    scratch=Path(tempfile.mkdtemp(prefix='existing-',dir='/tmp/sef-ep08'))
    project=scratch/'language'
    legacy=scratch/'legacy'
    legacy.mkdir()
    archive=scratch/'legacy.tar'
    with archive.open('wb') as f:
        subprocess.run(['git','-C',str(ROOT),'archive',LEGACY,'baseline','skills','kernel','sef','scripts'],stdout=f,check=True)
    with tarfile.open(archive) as f:
        f.extractall(legacy,filter='data')
    manifest=json.loads((ROOT/'development/adoption/ep04/language-source.json').read_text())
    adoption.prepare(project,manifest)
    native=['uv','run','--python','3.11','--with','pyyaml','python','-B','-m','unittest','discover','-s','tests','-v']
    run(native,cwd=project)
    run([sys.executable,ROOT/'development/adoption/ep04/adoption.py','apply','language','--repo',project])
    # This records the actual missing-provenance boundary of the previously prepared continuity patch.
    run([sys.executable,ROOT/'sef','upgrade','prepare','--repo',project,'--output',scratch/'missing-provenance'],expected=1)
    names=file_identities(project)
    before={n:adoption.identity(project/n) for n in names}
    original={n:(project/n).read_bytes() for n in names}
    source=dict(source=str(Path(manifest['source'])),head=manifest['head'],files=before)
    (output/'prerequisite-source.json').write_text(json.dumps(source,indent=2)+'\n')
    saved=(project/'foundation.toml').read_text()
    # Materialize only continuity-core baseline metadata on this disposable adopted capture.
    # Preserve EP-04's role/check contract exactly; live application uses a reviewed guarded patch below.
    (project/'foundation.toml').unlink()
    run([sys.executable,legacy/'sef','init','--repo',project,'--state','context/SESSION_STATE.md','--modules','none'])
    generated=(project/'foundation.toml').read_text()
    foundation=generated[generated.index('[foundation]'):generated.index('[roles]')]
    (project/'foundation.toml').write_text(saved+'\n'+foundation)
    import yaml
    answers_path=project/'.copier-answers.yml'
    answers=yaml.safe_load(answers_path.read_text())
    doc=tomllib.loads((project/'foundation.toml').read_text())
    answers.update(roles_toml=''.join(f'{k} = {json.dumps(v)}\n' for k,v in doc['roles'].items()),
                   sef_command=str(sys.executable)+' '+str(ROOT/'sef'))
    answers_path.write_text(yaml.safe_dump(answers,sort_keys=False))
    run([sys.executable,ROOT/'sef','check','--repo',project])
    after=file_identities(project)
    # EP-04's generic patch helper handles regular files. The optional host skill alias is excluded from this prerequisite.
    alias=project/'.claude/skills'
    if alias.is_symlink():
        alias.unlink()
    after=file_identities(project)
    import difflib
    changes={}
    patch=[]
    for name in sorted(set(before)|set(after)):
        old=original.get(name)
        new=(project/name).read_bytes() if (project/name).is_file() else None
        if old==new:
            continue
        changes[name]=dict(before=before.get(name),after=adoption.identity(project/name))
        patch.extend(difflib.unified_diff((old or b'').decode().splitlines(True),(new or b'').decode().splitlines(True),
                                         'a/'+name if old is not None else '/dev/null',
                                         'b/'+name if new is not None else '/dev/null'))
    patch_path=output/'prerequisite.patch'
    patch_path.write_text(''.join(patch))
    (output/'prerequisite.json').write_text(json.dumps(dict(changes=changes,patch_sha256=hashlib.sha256(patch_path.read_bytes()).hexdigest()),indent=2)+'\n')
    # Every native source stays byte-identical to its already-adopted state.
    for name,data in original.items():
        if name!='foundation.toml':
            assert (project/name).read_bytes()==data,name
    bundle=output/'upgrade'
    run([sys.executable,ROOT/'sef','upgrade','prepare','--repo',project,'--output',bundle])
    before_upgrade=file_identities(project)
    run([sys.executable,ROOT/'sef','upgrade','apply','--repo',project,'--bundle',bundle])
    run(native,cwd=project)
    run([sys.executable,ROOT/'sef','check','--repo',project])
    upgraded=file_identities(project)
    run([sys.executable,ROOT/'sef','upgrade','undo','--repo',project,'--bundle',bundle])
    assert file_identities(project)==before_upgrade,'Undo did not restore the captured baseline'
    # Keep a separate conflict-free, unapplied bundle for the live owner procedure.
    run([sys.executable,ROOT/'sef','upgrade','prepare','--repo',project,'--output',output/'live-upgrade'])
    # Prove the prerequisite's guarded reverse/forward application too.
    run([sys.executable,Path(__file__),'undo-prerequisite','--repo',project,'--output',output])
    run([sys.executable,Path(__file__),'apply-prerequisite','--repo',project,'--output',output])
    assert file_identities(project)==before_upgrade
    adoption.verify_source(Path(manifest['source']),manifest)
    summary=dict(scratch=str(project),live_source_unchanged=True,source_manifest=str(ROOT/'development/adoption/ep04/language-source.json'),
                 prerequisite_changes=list(changes),before_upgrade=before_upgrade,after_upgrade=upgraded,
                 restored=file_identities(project),native_exits=[e['exit'] for e in events if e['argv']==native],
                 live_applied=False,live_adoption_prerequisite='OS-7 plus reviewed prerequisite.patch')
    (output/'proof.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('before_upgrade','after_upgrade','restored')},indent=2))


if __name__=='__main__':
    main()
