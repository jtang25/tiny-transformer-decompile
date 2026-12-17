"""Paired window bootstrap and compact loss tables from saved interventions."""
import argparse
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path

import numpy as np

from inputs import ROOT, TEST_ROWS, config, heads, locked
from standalone import loss as standalone_loss


def read(path):
    return json.loads(path.read_text())


@lru_cache(None)
def draws(n):
    return np.random.default_rng(41).integers(n, size=(1000, n))


def estimate(nums, den=None, *, recovery=False):
    x = np.asarray(nums, dtype=float)
    y = np.ones_like(x) if den is None else np.asarray(den, dtype=float)
    if recovery and y.mean() <= .001:
        return [None] * 3
    point = float(x.mean() / y.mean())
    rows = draws(len(x))
    gaps = y[rows].mean(1)
    if np.quantile(gaps, .025) <= 0:
        return [point, None, None]
    ratios = x[rows].mean(1) / gaps
    return [point, *np.quantile(ratios, [.025, .975]).tolist()]


def loss(arm, n=None):
    return np.asarray(arm['loss'][:n])


def recovery(a, p, t):
    return estimate(a-p, a-t, recovery=True)


def passes(gap, score):
    return bool(gap >= .01 and score is not None and score >= .5)


def group_effects(size, base, reference="zero"):
    t = loss(base['teacher'])
    h = loss(base['joint' if size < 160 else 'all'][reference])
    m = loss(base['all_mlp'][reference])
    d = loss(base['both'][reference])
    head = (h-t+d-m) / 2
    mlp = (m-t+d-h) / 2
    return {**{k: estimate(v) for k, v in dict(H=h, M=m, D=d, interaction=d-h-m+t,
                                              head_nats=head, mlp_nats=mlp).items()},
            'head_share': estimate(head, d-t), 'mlp_share': estimate(mlp, d-t)}


def flatten(row, name, values):
    for suffix, v in zip(('', '_lo', '_hi'), values):
        row[name + suffix] = v


def component(name, base, test, specs):
    t, a = loss(base['teacher']), loss(base[name]['zero'])
    has_mean = 'dev_mean' in base[name]
    m = loss(base[name]['dev_mean']) if has_mean else a
    gap = (m-t).mean()
    row = dict(site=name, teacher=t.mean(), zero=a.mean(), weak=bool(gap < .01) if has_mean else None)
    flatten(row, 'zero_gap', estimate(a-t))
    if has_mean:
        flatten(row, 'gap', estimate(m-t))
    spec = specs.get(name, {})
    for k in ['route', 'write', 'dev_route_explained', 'dev_write_explained', 'induction_excess']:
        row['fit_' + k] = spec.get(k)
    for kind, arm in {**base[name], **test.get(name, {})}.items():
        p = loss(arm)
        row[kind] = p.mean()
        row[kind + '_kl'] = arm['kl']
        row[kind + '_agreement'] = arm['agreement']
        if kind not in ('zero', 'dev_mean'):
            flatten(row, kind + '_recovery', recovery(m, p, t))
            flatten(row, kind + '_vs_zero', recovery(a, p, t))
        if kind == 'route':
            u = loss(base[name]['uniform'])
            flatten(row, 'vs_uniform', recovery(u, p, t))
            flatten(row, 'uniform_gain_nats', estimate(u-p))
            row['beats_uniform'] = bool(p.mean() < u.mean())
    if 'strict' not in row:
        row['outcome'] = 'ablation only, outside program sample' if '.mlp' not in name else 'ablation only'
    else:
        for k in ('strict', 'route'):
            if k in row:
                row[k + '_pass'] = passes(gap, row[k + '_recovery'])
                row[k + '_zero_pass'] = passes(row['zero_gap'], row[k + '_vs_zero'])
        if 'route_pass' in row:
            row['route_pass'] &= row['beats_uniform']
            row['route_zero_pass'] &= row['beats_uniform']
        if gap < .01:
            row['outcome'] = 'weak or nonpositive lesion'
        elif row['strict_pass']:
            row['outcome'] = 'strict passes'
        elif row.get('route_pass'):
            row['outcome'] = 'routing passes, scalar write fails'
        elif row.get('mean_recovery', 0) >= .5:
            row['outcome'] = 'constant vector helps, scalar write fails'
        elif name.endswith('mlp'):
            row['outcome'] = 'pointwise rule fails'
        else:
            row['outcome'] = 'neither rule passes'
    return row


def joint(size, base, test, n):
    t = loss(base['teacher'], n)
    a = loss(base['joint']['zero'], n)
    u = loss(base['joint']['uniform'], n)
    m = loss(base['joint']['dev_mean'], n)
    results = dict(teacher=estimate(t), zero=estimate(a), uniform=estimate(u),
                   gap=estimate(m-t), zero_gap=estimate(a-t), dev_mean_nll=estimate(m),
                   uniform_recovery=recovery(m, u, t), uniform_vs_zero=recovery(a, u, t))
    for k, arm in test['joint'].items():
        p = loss(arm, n)
        results[k + '_nll'] = estimate(p)
        results[k] = recovery(m, p, t)
        results[k + '_vs_zero'] = recovery(a, p, t)
        results[k + '_total'] = estimate(m-p, base['teacher']['uniform_logits']-t)
        results[k + '_relative'] = estimate(p-t, t)
    r = loss(test['joint']['route'], n)
    p = loss(test['joint']['strict'], n)
    local = loss(test['joint']['residual_only'], n)
    positional = loss(test['joint']['without_tokens'], n)
    results['position_increment'] = estimate(local-positional, m-t, recovery=True)
    results['token_increment'] = estimate(positional-p, m-t, recovery=True)
    results['route_minus_strict'] = estimate(p-r, m-t, recovery=True)
    results['gap_vs_zero'] = estimate(p-r, a-t, recovery=True)
    results['vs_uniform'] = recovery(u, r, t)
    results['uniform_gain_nats'] = estimate(u-r)
    return results


def induction(base, test):
    site, = [s for s in test if 'block_next' in test[s]]
    counts = base['teacher']['counts']
    result = dict(site=site, hits=sum(counts))
    for name, control, patch in [('next', base['teacher'], test[site]['block_next']),
                                 ('match', base['teacher'], test[site]['block_match']),
                                 ('contrast', test[site]['block_match'], test[site]['block_next'])]:
        result[name] = estimate(loss(patch) - loss(control))
        result[name + '_hits'] = estimate(np.subtract(patch['hit'], control['hit']), counts)
    return result


def singles(base, test, specs, keys):
    """Mean loss of a uniformly chosen single lesion, before taking the ratio."""
    t = loss(base['teacher'])
    def average(source, arm):
        return np.mean([loss(source[k][arm]) for k in keys], axis=0)
    m, a = average(base, 'dev_mean'), average(base, 'zero')
    result = {}
    for mode in ['strict', 'route', 'gray']:
        p = average(test, mode)
        types = {}
        for k in keys:
            name = specs[k]['route'][0]
            group = types.setdefault(name, dict(n=0, wins=0, positive_ci=0))
            gain = estimate(loss(base[k]['dev_mean']) - loss(test[k][mode]))
            group['n'] += 1
            group['wins'] += int(gain[0] > 0)
            group['positive_ci'] += int(gain[1] > 0)
        result[mode] = dict(vs_mean=recovery(m,p,t), vs_zero=recovery(a,p,t), types=types)
    return result


def analysis(size, folder, data):
    base = read(folder/'baseline.json')
    for site, arms in read(folder/'census.json').items():
        base.setdefault(site, {}).update(arms)
    specs, test = read(folder/'programs.json'), read(folder/'test.json')
    cfg = config(size)
    names = [f'{i}.{h}' for i in range(cfg['num_hidden_layers'])
             for h in range(cfg['num_attention_heads'])]
    mlps = [f'{i}.mlp' for i in range(cfg['num_hidden_layers'])]
    rows = [component(k, base, test, specs) for k in names + mlps + ['joint']]
    from export import validate
    for row in rows[:-1]:
        for mode in ('strict', 'route', 'gray'):
            if mode in row:
                counts = validate(specs[row['site']], mode, cfg['hidden_size'])
                for k, v in zip(('constants', 'choices', 'loc'), counts):
                    row[mode + '_' + k] = v
    assert sum('strict' in r for r in rows[:len(names)]) == len(heads(size))
    assert len(base['teacher']['loss']) == TEST_ROWS[size]
    assert sum(base['teacher']['counts']) == read(ROOT/'pythia_splits.json')['repeats'][str(TEST_ROWS[size])]['bigrams']
    for r in rows:
        for k, v in r.items():
            if k.endswith('_agreement'):
                assert 0 <= v <= 1
            if k.endswith('_kl'):
                assert v >= -1e-4, (r['site'], k, v)
    with (folder/'components.csv').open('w') as f:
        writer = csv.DictWriter(f, lineterminator='\n', fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(size=size, tokens=128 * TEST_ROWS[size], heads=len(names), mlps=len(mlps),
                   joint=joint(size, base, test, None), common=joint(size, base, test, 16),
                   groups=group_effects(size, base), induction=induction(base, test),
                   dominant=dict(Counter(specs[k]['route'][0] for k in names)),
                   exact_rules=dict(Counter(specs[k]['route'][0] for k in names if specs[k]['route'][2] == 0)))
    if (folder/'supplement.json').exists():
        extra = read(folder/'supplement.json')
        for k in ('all_mlp', 'both'):
            base[k].update(extra[k])
        summary['mean_groups'] = group_effects(size, base, 'dev_mean')
        if size < 160:
            matched = extra['matched']
            ref = {k:matched[k] for k in ('zero','dev_mean','uniform')}
            arms = {k:v for k,v in matched.items() if k not in ref}
            summary['matched'] = joint(size, dict(base, joint=ref), dict(joint=arms), 16)
        else:
            summary['matched'] = summary['common']
    if (folder/'prefix.json').exists():
        from prefix_report import composition_summary
        summary['composition'] = composition_summary(size, folder, base)
    all_sites = base['joint' if size < 160 else 'all']
    t, a, m, u = (loss(v) for v in (base['teacher'], all_sites['zero'],
                                    all_sites['dev_mean'], all_sites['uniform']))
    summary['whole'] = dict(dev_mean=estimate(m), uniform=estimate(u),
                            uniform_vs_zero=recovery(a,u,t), uniform_vs_mean=recovery(m,u,t))
    chosen = [r for r in rows[:len(names)] if 'strict' in r]
    summary['single'] = singles(base, test, specs, [r['site'] for r in chosen])
    summary['sample'] = len(chosen)
    summary['beats_uniform'] = sum(r['beats_uniform'] for r in chosen)
    summary['beats_uniform_ci'] = sum(r['uniform_gain_nats_lo'] > 0 for r in chosen)
    summary['strong'] = sum(not r['weak'] for r in chosen)
    for mode in ('strict', 'route'):
        summary[mode + '_pass'] = sum(r[mode + '_pass'] for r in chosen)
        summary[mode + '_zero_pass'] = sum(r[mode + '_zero_pass'] for r in chosen)
        summary[mode + '_robust'] = sum(r[mode + '_pass'] and (r[mode + '_recovery_lo'] or 0) > .5
                                        for r in chosen)
    if size == 14:
        t = loss(base['teacher'])
        p = np.asarray([standalone_loss(row.tolist()) for row in data['test']])
        b = base['teacher']['uniform_logits']
        summary['standalone'] = dict(nll=estimate(p), relative=estimate(p-t, t),
                                     recovery=estimate(b-p, b-t))
        name = f"{specs['mlp_layer']}.mlp"
        a = loss(base[name]['zero'])
        m = loss(base[name]['dev_mean'])
        summary['mlp'] = dict(site=name, zero=estimate(a), dev_mean=estimate(m),
                              strict_vs_zero=recovery(a,loss(test[name]['strict']),t), **{
            k: recovery(m, loss(v), t) for k, v in test[name].items()})
    (folder/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')
    return summary


def fmt(vals, scale=100, digits=1):
    if vals[0] is None:
        return '—'
    parts = [f'{scale*v:.{digits}f}' if v is not None else '—' for v in vals]
    return parts[0] + ' [' + ', '.join(parts[1:]) + ']'


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('sizes', nargs='*', type=int)
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    data = locked()
    for size in args.sizes or TEST_ROWS:
        s = analysis(size, args.root / str(size), data)
        print(size, 'joint vs dev mean %, strict', fmt(s['joint']['strict']),
              'routing', fmt(s['joint']['route']), 'passes', s['strict_pass'], '/', s['sample'])
