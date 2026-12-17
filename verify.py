"""Compare complete reruns, including every per-window loss, to Git records."""
import argparse
import math
from pathlib import Path

from report import ROOT, TEST_ROWS, read, analysis, locked


def compare(a, b, key=''):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), key
        for k in a:
            compare(a[k], b[k], f'{key}/{k}')
    elif isinstance(a, list):
        assert len(a) == len(b), key
        for i, (p, q) in enumerate(zip(a, b)):
            compare(p, q, f'{key}/{i}')
    elif isinstance(a, float):
        assert math.isclose(a, b, rel_tol=2e-5, abs_tol=2e-6), (key, a, b)
    else:
        assert a == b, (key, a, b)


def verify(folder, size, data):
    path = folder/str(size)
    ref = ROOT/'results'/str(size)
    for gate in [*path.glob('gate_*.json'), ref/'preflight.json']:
        assert read(gate)['max_abs_logit_error'] == 0, gate
    assert list(path.glob('gate_*.json')), 'Missing exact-logit gate'
    for name in ('baseline', 'census', 'programs', 'test', 'supplement', 'order', 'prefix'):
        file = name+'.json'
        compare(read(ref/file), read(path/file), file)
    if (ref/'transfer.json').exists():
        from transfer import HEAD, SPEC, summary as transfer_scores
        record = read(path/'transfer.json')
        assert record['max_abs_logit_error'] == 0
        assert record['spec'] == SPEC and record['site'] == '%d.%d' % HEAD[size]
        compare(transfer_scores(record), record['scores'], 'transfer scores')
        compare(read(ref/'transfer.json'),record,'transfer')
    before = read(ref/'summary.json')
    table = (ref/'components.csv').read_text()
    prefixes = (ref/'prefixes.csv').read_text()
    summary = analysis(size, path, data)
    compare(before, summary, 'summary')
    if path.resolve() == ref.resolve():
        assert table == (path/'components.csv').read_text(), 'Component table is stale'
        assert prefixes == (path/'prefixes.csv').read_text(), 'Prefix table is stale'
    for section in ['joint', 'common', 'matched']:
        j = summary[section]
        if j['strict'][0] is not None:
            parts = [j[k][0] for k in ('residual_only', 'position_increment', 'token_increment')]
            assert abs(sum(parts)-j['strict'][0]) < 1e-8
    for key in ('groups','mean_groups'):
        assert abs(sum(summary[key][k][0] for k in ('head_share','mlp_share')) - 1) < 1e-8
    print(size, 'checked', summary['heads'], 'heads and', summary['mlps'], 'MLPs')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('sizes', nargs='*', type=int)
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    data = locked()
    for size in args.sizes or TEST_ROWS:
        verify(args.root, size, data)
