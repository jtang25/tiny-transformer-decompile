"""Post hoc transfer study on fresh windows. No effect on primary sampling."""
import argparse
from pathlib import Path

import torch

from experiment import preflight, read, save, spend, teacher_batches
from inputs import ROOT, TEST_ROWS, digest, locked, shuffled_rows
from programs import fit_means
from report import loss, estimate, recovery

SPEC = dict(route=['previous','recent',.25], write=['local',.01,-.005])
HEAD = {14:(2,2), 31:(3,0), 70:(2,1), 160:(3,2), 410:(5,2)}


def fresh():
    data = locked()
    rows = shuffled_rows()[88:104]
    seen = {tuple(row) for group in data.values() for row in group}
    assert rows.shape == (16,129) and all(tuple(row) not in seen for row in rows)
    assert digest(rows.tobytes()) == '7eb6d539dd5ae763f1d29f8875b857ddc126582f383167d0249bd0cde335db21'
    return torch.from_numpy(rows)


def summary(record):
    arms = record['arms']
    t, m, a, u, p, r = (loss(arms[k]) for k in ('teacher','dev_mean','zero','uniform','strict','route'))
    return dict(gap=estimate(m-t), strict=recovery(m,p,t), route=recovery(m,r,t),
                strict_zero=recovery(a,p,t), route_zero=recovery(a,r,t),
                uniform=recovery(m,u,t), above_uniform=recovery(u,r,t),
                gain=estimate(u-r), strict_gain=estimate(m-p), route_gain=estimate(m-r))


@torch.inference_mode()
def run(size, root):
    path = root/str(size)/'transfer.json'
    if path.exists():
        return
    trace = read(path.parent/'programs.json')
    eligible = sorted(tuple(map(int,k.split('.'))) for k,v in trace.items()
                      if isinstance(v,dict) and v.get('route',[])[:2] == SPEC['route'][:2])
    assert eligible == [HEAD[size]]
    name = '%d.%d' % HEAD[size]
    model, gate = preflight(size)
    data = fresh()
    means = fit_means(model, torch.from_numpy(locked()['dev'][:, :-1]))
    batches = list(teacher_batches(model, data))
    scratch = [torch.empty_like(batches[0][5]) for _ in range(2)]
    arms = dict(teacher=dict(loss=torch.cat([b[3].mean(-1) for b in batches]).tolist()))
    for mode in ('dev_mean','zero','uniform','strict','route'):
        arms[mode] = spend(model,batches,eligible,mode,{name:SPEC},means,scratch)
    record = dict(site=name,spec=SPEC,max_abs_logit_error=gate['max_abs_logit_error'],arms=arms)
    record['scores'] = summary(record)
    save(path, record)
    print(size, name, 'mean recovery strict/route',*[round(record['scores'][k][0],4)
          if record['scores'][k][0] is not None else 'unstable' for k in ('strict','route')])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('size', type=int, choices=TEST_ROWS)
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    run(args.size,args.root)
