"""Window uncertainty for frozen single-head orderings and all cumulative prefixes."""
import csv

import numpy as np

from composition import MODES, consecutive, joint_key, rank, site
from sampling import sample


def run_lengths(wins):
    """One row per bootstrap replicate. Stop permanently on the first miss."""
    return np.cumprod(wins, axis=1).sum(1).astype(int)


def composition_summary(size, folder, base):
    from report import read, loss, draws, recovery, estimate, flatten
    plan = read(folder/'order.json')
    records = read(folder/'prefix.json')['scores']
    t = loss(base['teacher'],16)
    all_mean = loss(base['joint' if size<160 else 'all']['dev_mean'],16)
    denominator = all_mean - t
    ix = draws(16)
    result, table = {}, []
    for mode in MODES:
        order = plan[mode]['order']
        assert [tuple(x) for x in order] == rank(plan['scores'], sample(size), mode)
        cutoff = plan[mode]['cutoff']
        gains, vs_uniform, local, zeros, dev_passes = [], [], [], [], []
        for k in range(1,len(order)+1):
            subset = joint_key(order[:k])
            if k <= cutoff+1:
                dev = plan['scores'][subset]
                dev_passes.append(dev[mode] < dev['dev_mean'] and
                                  (mode=='strict' or dev[mode] < dev['uniform']))
            arms = records[subset]
            p, m, a = (np.asarray(arms[key]) for key in (mode,'dev_mean','zero'))
            gains.append(m-p)
            vs_uniform.append(np.asarray(arms['uniform'])-p if mode=='route' else m-p)
            local.append(recovery(m,p,t))
            zeros.append(recovery(a,p,t))
            row = dict(mode=mode, k=k, added=site(order[k-1]), prefix=subset, dev_cutoff=k==cutoff,
                       teacher=t.mean(), all_mean=all_mean.mean(), mean=m.mean(), zero=a.mean(),
                       program=p.mean())
            flatten(row,'gain',estimate(m-p))
            flatten(row,'all_head_fraction',estimate(m-p,denominator,recovery=True))
            flatten(row,'same_site',local[-1])
            flatten(row,'vs_zero',zeros[-1])
            if mode=='route':
                flatten(row,'gain_vs_uniform',estimate(vs_uniform[-1]))
            table.append(row)
        assert consecutive(dev_passes) == cutoff
        gain = np.stack(gains)
        alt = np.stack(vs_uniform)
        wins = (gain.mean(1)>0) & (alt.mean(1)>0)
        count = consecutive(wins)
        gain_boot = gain[:,ix].mean(-1).T
        wins_boot = (gain_boot>0) & (alt[:,ix].mean(-1).T>0)
        lengths = run_lengths(wins_boot)
        fractions = np.column_stack([np.zeros(len(ix)), gain_boot])[np.arange(len(ix)),lengths]
        denom_boot = denominator[ix].mean(1)
        fixed = lambda k: estimate(gain[k-1] if k else np.zeros_like(t),denominator,recovery=True)
        dynamic = fixed(count)
        if dynamic[1] is not None:
            dynamic[1:] = np.quantile(fractions / denom_boot,[.025,.975]).tolist()
        result[mode] = dict(count=count, count_interval=np.quantile(lengths,[.025,.975]).tolist(),
                            mean_only_count=consecutive(gain.mean(1)>0),
                            fraction=dynamic, same_site=local[count-1] if count else None,
                            vs_zero=zeros[count-1] if count else None,
                            dev_count=cutoff, dev_fraction=fixed(cutoff),
                            all_head_gap=estimate(denominator))
    with (folder/'prefixes.csv').open('w') as f:
        csvout = csv.DictWriter(f,lineterminator='\n',fieldnames=list(dict.fromkeys(k for row in table for k in row)))
        csvout.writeheader()
        csvout.writerows(table)
    return result
