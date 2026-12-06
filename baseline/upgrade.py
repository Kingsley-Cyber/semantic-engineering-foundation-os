"""Reviewed Copier migration with guarded application and snapshot undo.

sef-implements: C-baseline, OP-upgrade
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import difflib
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib

from baseline.render import SKILLS
from kernel.sef import (KernelError, check, file_identities, git, load_manifest,
                        project_path, snapshot, write_json)

ROOT = Path(__file__).resolve().parents[1]
# EP-07's actual source revision supplies the legacy 1.0.0 template, not an inferred reconstruction.
LEGACY_REVISION = '47d760ee2fdbb6a16ee47d41c60fdaadb94298e7'
ANSWERS = '.copier-answers.yml'


def target(root, name):
    path = project_path(root, name)
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise KernelError('Migration target traverses a symlink: ' + name)
    return path


def image(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise KernelError('Migration requires a regular file: ' + str(path))
    if not path.exists():
        return None
    data = path.read_bytes()
    return {'sha256': hashlib.sha256(data).hexdigest(), 'mode': path.stat().st_mode & 0o777,
            'data': base64.b64encode(data).decode()}


def put(path, content):
    if content is None:
        path.unlink(missing_ok=True)
    else:
        data = base64.b64decode(content['data'], validate=True)
        if hashlib.sha256(data).hexdigest() != content['sha256']:
            raise KernelError('Bundle payload hash differs: ' + str(path))
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            try:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            except BaseException:
                temporary.unlink(missing_ok=True)
                raise
        try:
            temporary.chmod(content['mode'])
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def commit(root, message):
    git(root, 'add', '--all')
    git(root, '-c', 'user.name=SEF migration', '-c', 'user.email=sef@localhost',
        'commit', '--allow-empty', '-qm', message)


def source_files(revision=None):
    if revision:
        names = git(ROOT, 'ls-tree', '-r', '--name-only', revision, '--', 'baseline',
                    *('skills/' + name for name in SKILLS)).stdout.decode().splitlines()
        return {name: git(ROOT, 'show', revision + ':' + name).stdout for name in names}
    names = [p for p in (ROOT/'baseline').rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    names += [p for name in SKILLS for p in (ROOT/'skills'/name).rglob('*') if p.is_file()]
    return {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in names}


def template(root, files):
    if root.exists():
        for path in root.iterdir():
            if path.name == '.git':
                continue
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
    else:
        root.mkdir()
        git(root, 'init', '-q')
    for name, data in files.items():
        if name == 'baseline/copier.yml' or name.startswith('baseline/template/'):
            path = root / name.removeprefix('baseline/')
        elif name.startswith('skills/'):
            _, skill, rest = name.split('/', 2)
            module = SKILLS[skill]
            folder = skill if module is None else "{% if '" + module + "' in modules %}" + skill + "{% endif %}"
            path = root/'template/.agents/skills'/folder/rest
        else:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def copy_project(root, stage):
    stage.mkdir()
    git(stage, 'init', '-q')
    for name in file_identities(root):
        path = project_path(root, name)
        destination = stage/name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.is_symlink():
            # Preserve aliases as links; never dereference them into source content.
            if not path.resolve().is_relative_to(root):
                raise KernelError('Project symlink escapes source: ' + name)
            destination.symlink_to(os.readlink(path), target_is_directory=path.is_dir())
        elif path.is_file():
            shutil.copy2(path, destination)
        else:
            raise KernelError('Migration cannot stage a gitlink: ' + name)


def strip_legacy_version(data):
    lines = data.decode().splitlines(keepends=True)
    inside = False
    kept = []
    import re
    for line in lines:
        if line.lstrip().startswith('['):
            inside = line.strip() == '[foundation]'
        if inside and re.match(r'\s*version\s*=', line):
            continue
        kept.append(line)
    return ''.join(kept).encode()


def prepare(root, output):
    from copier import run_update
    import yaml
    if version('copier') != '9.19.1':
        raise KernelError('Upgrade requires Copier 9.19.1')
    if output.exists():
        raise KernelError('Bundle already exists; retain it and choose a new path')
    if output.is_relative_to(root):
        raise KernelError('Prepare the bundle outside the target project')
    doc = load_manifest(root)
    answers = yaml.safe_load(target(root, ANSWERS).read_text())
    if not isinstance(answers, dict) or answers.get('baseline_version') != '1.0.0':
        raise KernelError('This reviewed bridge requires recorded baseline 1.0.0 answers')
    if answers.get('_commit'):
        raise KernelError('This compatibility bridge accepts only the original unversioned-template answers')
    required = {'project_name', 'state_path', 'roles_toml', 'modules', 'overrides', 'sef_command', 'created_date'}
    if not required.issubset(answers):
        raise KernelError('Legacy Copier answers are incomplete: ' + ', '.join(sorted(required - answers.keys())))
    old_files, new_files = source_files(LEGACY_REVISION), source_files()
    if old_files['baseline/BASELINE_VERSION'].strip() != b'1.0.0':
        raise KernelError('Legacy source revision does not contain baseline 1.0.0')
    recorded_source = Path(answers.get('_src_path', '')).resolve()
    if recorded_source != ROOT/'baseline':
        for name,data in old_files.items():
            if name == 'baseline/copier.yml' or name.startswith('baseline/template/'):
                path = recorded_source/name.removeprefix('baseline/')
                if not path.is_file() or path.read_bytes()!=data:
                    raise KernelError('Unknown legacy template provenance: ' + str(recorded_source))
    new_version = new_files['baseline/BASELINE_VERSION'].decode().strip()
    if new_version != '1.1.0':
        raise KernelError('No reviewed migration exists for target ' + new_version)
    source = file_identities(root)
    source_head = git(root,'rev-parse','--verify','HEAD',check=False).stdout.decode().strip()
    before_errors = check(root)
    output.mkdir(parents=True)
    plan = {'status': 'preparing', 'source_path': str(root), 'source_head': source_head,
            'source': source, 'from': answers['baseline_version'], 'to': new_version,
            'copier': '9.19.1', 'bridge_revision': LEGACY_REVISION,
            'template_sources': {n: hashlib.sha256(b).hexdigest() for n,b in new_files.items()},
            'before_check_errors': before_errors, 'changes': {}, 'conflicts': [],
            'created_at': datetime.now(timezone.utc).isoformat()}
    write_json(output/'plan.json',plan)
    try:
        with tempfile.TemporaryDirectory(prefix='copier-',dir=output) as temporary:
            scratch = Path(temporary)
            provider = scratch/'template'
            template(provider,old_files)
            commit(provider,'Legacy baseline 1.0.0 including installed skill copies')
            git(provider,'tag','v1.0.0')
            template(provider,new_files)
            commit(provider,'Reviewed baseline 1.1.0')
            git(provider,'tag','v1.1.0')
            plan['bridge_commits'] = {tag: git(provider,'rev-parse',tag).stdout.decode().strip()
                                      for tag in ('v1.0.0','v1.1.0')}
            stage = scratch/'project'
            copy_project(root,stage)
            bridge_answers = dict(answers, _src_path=str(provider), _commit='v1.0.0')
            (stage/ANSWERS).write_text(yaml.safe_dump(bridge_answers,sort_keys=False))
            commit(stage,'Captured project working bytes with explicit legacy provenance bridge')
            # Let Copier replay local manifest edits once, against the original answers.
            data = dict(answers, baseline_version=new_version)
            overrides = doc.get('foundation',{}).get('project_overrides',[])
            role_names = [p for value in doc['roles'].values() for p in ([value] if isinstance(value,str) else value)]
            protected_existing = sorted({p for p in overrides + role_names if (root/p).exists()
                                         and p not in ('foundation.toml', ANSWERS)})
            for name in protected_existing:
                project_path(root,name)
            plan['preserved_paths'] = {p: 'Existing project override or mapped authority; excluded from template changes'
                                       for p in protected_existing}
            exclusions = ['/foundation.toml'] + [item for p in protected_existing
                                                 for item in ('/' + p, '/' + p.rstrip('/') + '/**')]
            # Copier requires overwrite for its scratch merge. No source project path is supplied to it.
            run_update(stage,data=data,vcs_ref='v1.1.0',defaults=True,overwrite=True,quiet=True,
                       conflict='rej',exclude=exclusions)
            # D-045's compatibility edit is exact; Copier must not restructure authoritative TOML.
            (stage/'foundation.toml').write_bytes(strip_legacy_version((root/'foundation.toml').read_bytes()))
            merged = yaml.safe_load((stage/ANSWERS).read_text())
            # Persist real source identity, never the now-disposable bridge directory.
            merged['_src_path'] = str(ROOT/'baseline')
            merged.pop('_commit', None)  # The scratch tag does not exist at the persisted source path.
            merged['roles_toml'] = ''.join(f'{k} = {json.dumps(v)}\n' for k,v in doc['roles'].items())
            merged['state_path'] = doc['roles']['state']
            merged['modules'] = doc.get('foundation',{}).get('adopted_modules',answers['modules'])
            merged['overrides'] = overrides
            (stage/ANSWERS).write_text(yaml.safe_dump(merged,sort_keys=False))
            names = set(source) | set(file_identities(stage))
            overrides = doc.get('foundation',{}).get('project_overrides',[])
            role_names = [p for value in doc['roles'].values() for p in ([value] if isinstance(value,str) else value)]
            for name in sorted(names):
                if name.endswith('.rej') and (stage/name).exists() and name not in source:
                    plan['conflicts'].append(name + ': Copier rejected a local change')
                    continue
                if (root/name).is_symlink() or (stage/name).is_symlink():
                    if (root/name).is_symlink() and (stage/name).is_symlink() and os.readlink(root/name)==os.readlink(stage/name):
                        continue
                    plan['conflicts'].append(name + ': changed symlink')
                    continue
                before, after = image(target(root,name)), image(target(stage,name))
                if before == after:
                    continue
                classification = 'safe' if before is None else 'needs review'
                reason = 'New template path' if before is None else 'Copier merged template and local changes'
                if name == 'foundation.toml':
                    reason = 'D-045: remove only the duplicate installed version; preserve all other manifest bytes'
                protected = [p for p in overrides + role_names if name==p or name.startswith(p.rstrip('/')+'/')]
                if protected and name != 'foundation.toml':
                    classification = 'conflicts with an override'
                    reason = 'Protected project paths: ' + ', '.join(protected)
                    plan['conflicts'].append(name + ': ' + reason)
                plan['changes'][name] = {'before':before,'after':after,'classification':classification,'reason':reason}
            # A local manifest is authoritative. The only admitted manifest edit removes its duplicate baseline version.
            manifest = target(root,'foundation.toml').read_bytes()
            expected = strip_legacy_version(manifest)
            if (stage/'foundation.toml').read_bytes() != expected:
                plan['conflicts'].append('foundation.toml: merge changes authoritative project configuration')
            after_doc = load_manifest(stage)
            if after_doc['roles'] != doc['roles']:
                plan['conflicts'].append('Role mappings changed')
            plan['after_check_errors'] = check(stage)
            if plan['after_check_errors'] != before_errors:
                plan['conflicts'].append('Structural check results changed; review before application')
            if file_identities(root) != source:
                plan['conflicts'].append('Source changed during preparation')
            diff = []
            for name, row in plan['changes'].items():
                old = base64.b64decode(row['before']['data']).decode(errors='replace').splitlines(True) if row['before'] else []
                new = base64.b64decode(row['after']['data']).decode(errors='replace').splitlines(True) if row['after'] else []
                diff.extend(difflib.unified_diff(old,new,'a/'+name,'b/'+name))
            (output/'changes.diff').write_text(''.join(diff))
            plan['status'] = 'conflicted' if plan['conflicts'] else 'prepared'
    except Exception as exc:
        plan['status'] = 'failed'
        plan['failure'] = type(exc).__name__ + ': ' + str(exc)
        write_json(output/'plan.json',plan)
        raise
    write_json(output/'plan.json',plan)
    return plan


def load_bundle(bundle):
    path = bundle/'plan.json'
    plan = json.loads(path.read_text())
    if plan['status'] != 'prepared' or plan['conflicts']:
        raise KernelError('Bundle is not a conflict-free prepared migration')
    for name,row in plan['changes'].items():
        for content in (row['before'],row['after']):
            if content and hashlib.sha256(base64.b64decode(content['data'],validate=True)).hexdigest()!=content['sha256']:
                raise KernelError('Bundle content hash differs: ' + name)
    return plan,hashlib.sha256(path.read_bytes()).hexdigest()


def apply(root,bundle):
    plan,digest = load_bundle(bundle)
    receipt_path = bundle/'application.json'
    if receipt_path.exists():
        raise KernelError('Application receipt exists; retain it and prepare a new bundle')
    if file_identities(root)!=plan['source']:
        raise KernelError('Source drift: prepare and review a new migration')
    head = git(root,'rev-parse','--verify','HEAD',check=False).stdout.decode().strip()
    if head!=plan['source_head']:
        raise KernelError('Source HEAD changed')
    for name,row in plan['changes'].items():
        if image(target(root,name))!=row['before']:
            raise KernelError('Changed migration target: '+name)
    before_errors = check(root)
    if before_errors!=plan['before_check_errors']:
        raise KernelError('Source check results changed')
    capture = snapshot(root)
    excluded={r['path'] for r in capture['excluded']}
    if excluded.intersection(plan['changes']):
        raise KernelError('Snapshot excludes migration paths; no application performed')
    receipt={'status':'applying','plan_sha256':digest,'snapshot':capture,'root':str(root)}
    write_json(receipt_path,receipt)
    written=[]
    try:
        # Version metadata is published only after the migrated structural checks retain their result.
        names=sorted(n for n in plan['changes'] if n!=ANSWERS)
        for name in names:
            put(target(root,name),plan['changes'][name]['after']); written.append(name)
        errors=check(root)
        if errors!=before_errors:
            raise KernelError('Post-application structural results changed: '+json.dumps(errors))
        if ANSWERS in plan['changes']:
            put(target(root,ANSWERS),plan['changes'][ANSWERS]['after']); written.append(ANSWERS)
        for name,row in plan['changes'].items():
            if image(target(root,name))!=row['after']:
                raise KernelError('Applied identity differs: '+name)
        receipt.update(status='applied',check_errors=errors)
    except Exception as exc:
        receipt.update(status='failed',error=type(exc).__name__+': '+str(exc))
        for name in reversed(written):
            put(target(root,name),plan['changes'][name]['before'])
        receipt['restored_before_bytes']=True
        write_json(receipt_path,receipt)
        raise
    write_json(receipt_path,receipt)
    return receipt


def undo(root,bundle):
    plan,digest=load_bundle(bundle)
    receipt=json.loads((bundle/'application.json').read_text())
    if receipt.get('status')!='applied' or receipt['plan_sha256']!=digest or receipt['root']!=str(root):
        raise KernelError('No matching applied receipt')
    for name,row in plan['changes'].items():
        if image(target(root,name))!=row['after']:
            raise KernelError('Undo conflict: affected path changed: '+name)
        if row['before']:
            saved=git(root,'show',receipt['snapshot']['commit']+':'+name).stdout
            if hashlib.sha256(saved).hexdigest()!=row['before']['sha256']:
                raise KernelError('Snapshot does not match prior bytes: '+name)
    for name,row in plan['changes'].items():
        put(target(root,name),row['before'])
    receipt['status']='undone'
    receipt['undo_check_errors']=check(root)
    write_json(bundle/'application.json',receipt)
    return receipt


def dispatch(args,root):
    if args.action=='prepare':
        result=prepare(root,Path(args.output).resolve())
        return result,int(result['status']!='prepared')
    bundle=Path(args.bundle).resolve()
    return (apply(root,bundle) if args.action=='apply' else undo(root,bundle)),0


def register(subs):
    parser=subs.add_parser('upgrade',help='Prepare, apply or undo a reviewed baseline migration')
    actions=parser.add_subparsers(dest='action',required=True)
    for action in ('prepare','apply','undo'):
        sub=actions.add_parser(action)
        sub.add_argument('--repo',default='.')
        sub.add_argument('--output' if action=='prepare' else '--bundle',required=True)
