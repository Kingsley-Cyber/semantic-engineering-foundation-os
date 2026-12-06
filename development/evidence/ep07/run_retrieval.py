#!/usr/bin/env python3
"""Execute the frozen EP-07 retrieval procedures; preserve every command receipt."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
SPEC = ROOT / 'development/evidence/ep07/queries.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    spec = json.loads(SPEC.read_text())
    corpus = set(spec['corpus'])
    hashes = {p: sha(ROOT / p) for p in sorted(corpus)}
    commands = []

    def run(argv, label, allowed=(0,)):
        started = datetime.datetime.now(datetime.timezone.utc).isoformat()
        proc = subprocess.run(argv, cwd=ROOT, capture_output=True)
        stdout = label + '.stdout'
        stderr = label + '.stderr'
        (out / stdout).write_bytes(proc.stdout)
        (out / stderr).write_bytes(proc.stderr)
        commands.append(dict(argv=argv, cwd=str(ROOT), started=started, exit=proc.returncode,
                             stdout=stdout, stderr=stderr))
        (out / 'commands.json').write_text(json.dumps(commands, indent=2) + '\n')
        if proc.returncode not in allowed:
            raise RuntimeError(f'{label} failed: exit {proc.returncode}; outputs preserved')
        return proc.stdout.decode()

    run([sys.executable, 'sef', 'index', '--repo', '.'], 'index')
    rows = []
    for q in spec['queries']:
        plain = run(['rg', '-l', '-i', '--sort', 'path', q['pattern'], *spec['corpus']],
                    q['id'] + '-plain-search', allowed=(0, 1)).splitlines()
        plain = sorted(plain)  # rg preserves explicit file argument order; the frozen consumer requires path order.
        edges = json.loads(run([sys.executable, 'sef', 'relationships', q['node'], '--repo', '.'],
                              q['id'] + '-graph-node'))['relationships']
        docs = sorted({e['s'][2:] for e in edges if e['type'] == 'documents'
                       and e['t'] == q['node'] and e['s'].startswith('F:') and e['s'][2:] in corpus})
        graph = list(docs)
        for n, doc in enumerate(docs):
            related = json.loads(run([sys.executable, 'sef', 'relationships', 'F:' + doc, '--repo', '.'],
                                     f"{q['id']}-graph-document-{n}"))['relationships']
            targets = sorted({e['t'][2:] for e in related if e['type'] == 'references'
                              and e['s'] == 'F:' + doc and e['t'].startswith('F:') and e['t'][2:] in corpus})
            for target in targets:
                if target not in graph:
                    graph.append(target)
        for method, candidates in [('plain', plain), ('graph', graph)]:
            returned, rejected = [], []
            for path in candidates:
                if q['scope'] == 'canon':
                    import yaml
                    body = (ROOT / path).read_text()
                    metadata = yaml.safe_load(body.split('---', 2)[1]) if body.startswith('---\n') else {}
                    if not (path.startswith('knowledge/_canon/') and metadata.get('status') == 'stable'
                            and metadata.get('verified') is True):
                        rejected.append(dict(path=path, status=metadata.get('status'),
                                             verified=metadata.get('verified'), reason='Not an admitted canonical card'))
                        continue
                returned.append(path)
            # Preserve candidate bytes too, including those rejected by admission scope.
            if candidates:
                run(['cat', *candidates], q['id'] + '-' + method + '-candidates')
            if returned:
                run(['cat', *returned], q['id'] + '-' + method + '-returned')
            position = lambda p: returned.index(p) + 1 if p in returned else None
            rows.append(dict(query=q['id'], method=method, candidates=candidates, returned=returned,
                             rejected=rejected, card_position=position(q['card']),
                             gold_positions={g['path']: position(g['path']) for g in q['gold']},
                             distractor_positions={p: position(p) for p in q['distractors']}))
    assert hashes == {p: sha(ROOT / p) for p in sorted(corpus)}, 'Corpus changed during retrieval'
    report = dict(queries_sha256=sha(SPEC), corpus_sha256=hashes, results=rows,
                  limits=spec['methods']['limits'], chunked_rag=spec['methods']['chunked_rag'])
    (out / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'queries': len(spec['queries']), 'comparisons': len(rows), 'commands': len(commands),
                      'output': str(out)}))


if __name__ == '__main__':
    main()
