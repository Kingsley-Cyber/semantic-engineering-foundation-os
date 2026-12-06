#!/usr/bin/env python3
"""Check frozen EP-07 inputs, archived retrieval receipts and review arithmetic."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
from _okf import split_frontmatter


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    inventory = json.loads((HERE / 'source-inventory.json').read_text())
    for group in ('source_sha256', 'protected_sha256'):
        for name, expected in inventory[group].items():
            assert sha(ROOT / name) == expected, name
    assert sha(HERE / 'queries.json') == inventory['queries_sha256'], 'Frozen questions changed'
    spec = json.loads((HERE / 'queries.json').read_text())
    provenance = json.loads((HERE / 'archive-provenance.json').read_text())
    for name, expected in provenance['archived_sha256'].items():
        assert sha(HERE / name) == expected, name
    archive = HERE / 'retrieval'
    result = json.loads((archive / 'results.json').read_text())
    assert result['queries_sha256'] == inventory['queries_sha256']
    for name, expected in result['corpus_sha256'].items():
        assert sha(ROOT / name) == expected, name
    commands = json.loads((archive / 'commands.json').read_text())
    assert all(c['exit'] == 0 for c in commands), 'A final command failed'
    assert len(result['results']) == len(spec['queries']) * 2
    corpus = set(spec['corpus'])
    for q in spec['queries']:
        plain = sorted((archive / (q['id'] + '-plain-search.stdout')).read_text().splitlines())
        node = json.loads((archive / (q['id'] + '-graph-node.stdout')).read_text())
        docs = sorted({e['s'][2:] for e in node['relationships'] if e['type'] == 'documents'
                       and e['t'] == q['node'] and e['s'].startswith('F:') and e['s'][2:] in corpus})
        graph = list(docs)
        for n, doc in enumerate(docs):
            relations = json.loads((archive / f"{q['id']}-graph-document-{n}.stdout").read_text())
            refs = sorted({e['t'][2:] for e in relations['relationships'] if e['type'] == 'references'
                           and e['s'] == 'F:' + doc and e['t'].startswith('F:') and e['t'][2:] in corpus})
            graph.extend(p for p in refs if p not in graph)
        for method, candidates in [('plain', plain), ('graph', graph)]:
            row, = [r for r in result['results'] if r['query'] == q['id'] and r['method'] == method]
            assert row['candidates'] == candidates
            returned = candidates
            if q['scope'] == 'canon':
                returned = []
                for path in candidates:
                    metadata, _, error = split_frontmatter((ROOT / path).read_text())
                    assert error is None, (path, error)
                    metadata = metadata or {}
                    if path.startswith('knowledge/_canon/') and metadata.get('status') == 'stable' and metadata.get('verified') is True:
                        returned.append(path)
                assert {r['path'] for r in row['rejected']} == set(candidates) - set(returned)
            assert row['returned'] == returned
            for label, paths in [('candidates', candidates), ('returned', returned)]:
                if paths:
                    assert (archive / f"{q['id']}-{method}-{label}.stdout").read_bytes() == b''.join((ROOT / p).read_bytes() for p in paths)
            position = lambda p: returned.index(p) + 1 if p in returned else None
            assert row['card_position'] == position(q['card'])
            assert row['gold_positions'] == {g['path']: position(g['path']) for g in q['gold']}
            assert row['distractor_positions'] == {p: position(p) for p in q['distractors']}
    judgments = json.loads((HERE / 'judgments.json').read_text())
    metrics = []
    for row in result['results']:
        decisions = judgments[row['query']]['documents']
        assert set(row['candidates']) <= set(decisions), row['query']
        relevant = [p for p in row['returned'] if decisions[p]['relevant']]
        metrics.append(dict(query=row['query'], method=row['method'], returned=len(row['returned']),
                            relevant=len(relevant), precision=len(relevant)/len(row['returned']) if row['returned'] else None,
                            card_position=row['card_position'], gold_positions=row['gold_positions'],
                            distractor_positions=row['distractor_positions'], rejected=len(row['rejected'])))
    expected_metrics = json.loads((HERE / 'metrics.json').read_text())
    assert expected_metrics == metrics, 'Reported precision differs from the retained judgments'
    print(json.dumps(dict(protected_paths=len(inventory['protected_sha256']), original_sources=len(inventory['source_sha256']),
                          archived_files=len(provenance['archived_sha256']), queries=len(spec['queries']),
                          comparisons=len(metrics), commands=len(commands), integrity='PASS',
                          semantics='Builder judgments only; arithmetic and receipt integrity checked')))


if __name__ == '__main__':
    main()
