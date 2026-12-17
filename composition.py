"""Dev rankings and test-prefix scoring in separate processes on frozen programs."""
import argparse
from pathlib import Path

import torch

from experiment import read, save, spend, teacher_batches
from inputs import ROOT, TEST_ROWS, locked
from neox import preflight
from programs import fit_means
from sampling import sample, verify_sample

MODES = ('strict', 'route')


def site(pair):
    return '%d.%d' % tuple(pair)


def consecutive(wins):
    return next((i for i, win in enumerate(wins) if not win), len(wins))


def joint_key(pairs):
    return '+'.join(map(site, sorted(pairs)))


def rank(site_losses, pairs, mode):
    def order(pair):
        arm = site_losses[site(pair)]
        return arm[mode] - arm['dev_mean'], pair
    return sorted(pairs, key=order)


@torch.inference_mode()
def run(size, root, stage):
    verify_sample(size)
    d = root/str(size)
    path = d/(stage+'.json')
    if path.exists():
        return
    specs = read(d/'programs.json')
    model, timing = preflight(size)
    save(d/('gate_'+stage+'.json'), timing)
    rows = locked()
    means = fit_means(model, torch.from_numpy(rows['dev'][:, :-1]))
    dev = stage == 'order'
    dataset = rows['dev'] if dev else rows['test'][:16]
    batches = list(teacher_batches(model, torch.from_numpy(dataset)))
    scratch = [torch.empty_like(batches[0][5]) for _ in range(2)]
    progress = path.with_suffix('.partial')
    result = read(progress) if progress.exists() else {}
    scores = result.setdefault('scores', {})
    sites = sample(size)
    if not dev:
        plans = read(d/'order.json')
        base, census, test = (read(d/f'{k}.json') for k in ('baseline','census','test'))
        if torch.cat([b[3].mean(-1) for b in batches]).tolist() != base['teacher']['loss'][:16]:
            raise RuntimeError('teacher changed since baseline')
        extra = read(d/'supplement.json')
        for pair in sites:
            k = site(pair)
            arms = {**base[k], **census[k], **test[k]}
            scores[k] = {m: arms[m]['loss'][:16] for m in ('dev_mean','zero','uniform',*MODES)}
        all_arms = (extra['matched'] if size < 160 else
                    {**base['joint'], **census['joint'], **test['joint']})
        scores[joint_key(sites)] = {m: all_arms[m]['loss'][:16] for m in ('dev_mean','zero','uniform',*MODES)}

    def evaluate(prefix, mode):
        key = joint_key(prefix)
        scored = scores.setdefault(key, {})
        if mode not in scored:
            losses = spend(model, batches, sorted(prefix), mode, specs, means, scratch)['loss']
            scored[mode] = sum(losses)/len(losses) if dev else losses
            save(progress, result)
        return scored[mode]

    if dev:
        for pair in sites:
            for arm in ('dev_mean', *MODES):
                evaluate([pair], arm)
    for mode in MODES:
        ordered = rank(scores, sites, mode) if dev else plans[mode]['order']
        cutoff = 0
        for k in range(1, len(ordered)+1):
            prefix = ordered[:k]
            ref = evaluate(prefix, 'dev_mean')
            value = evaluate(prefix, mode)
            if not dev:
                evaluate(prefix, 'zero')
            if mode == 'route':
                u = evaluate(prefix, 'uniform')
            if dev:
                if value >= ref or (mode == 'route' and value >= u):
                    break
                cutoff = k
        if dev:
            result[mode] = dict(order=ordered, cutoff=cutoff)
        print(size, stage, mode, 'done', flush=True)
    save(path, result)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('size', type=int, choices=TEST_ROWS)
    ap.add_argument('stage', choices=['order','prefix'])
    ap.add_argument('--root', type=Path, default=ROOT/'results')
    args = ap.parse_args()
    run(args.size, args.root, args.stage)
