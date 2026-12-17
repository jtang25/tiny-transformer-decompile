"""Checkpoint once per intervention. Never select a program on evaluation losses."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import time

import torch

from inputs import heads, locked, LENGTH, ROOT, TEST_ROWS
from neox import preflight, rss


def save(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, separators=(',', ':'), allow_nan=False) + '\n')
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text())


def uniform(length=LENGTH):
    mask = torch.ones(length, length).tril()
    return mask / mask.sum(-1, keepdim=True)


def key(l, h):
    return f'{l}.{h}'


def groups(size):
    sample = heads(size)
    for l, h in sample:
        yield key(l, h), [(l, h)]
    yield 'joint', sample
    for i in sorted(set(l for l, _ in sample)):
        yield key(i, 'mlp'), [(i, 'mlp')]


def baselines(model, size):
    for name, sites in groups(size):
        yield name, sites, ['zero'] if sites[0][1] == 'mlp' else ['zero', 'uniform']
    if size >= 160:
        yield 'all', [(i, h) for i in range(model.layers)
                      for h in range(model.heads)], ['zero']


def census(model, size):
    designated = set(heads(size))
    all_heads = [(i, h) for i in range(model.layers) for h in range(model.heads)]
    mlps = [(i, 'mlp') for i in range(model.layers)]
    yield 'all_mlp', mlps, ['zero']
    yield 'both', all_heads + mlps, ['zero']
    # All sites with rule scoring receive their own dev mean lesion.
    for name, sites in groups(size):
        if sites[0][1] != 'mlp' or size == 14:
            yield name, sites, ['dev_mean']
    if size >= 160:
        yield 'all', all_heads, ['dev_mean', 'uniform']
    for i, h in mlps:
        if i not in {l for l, _ in designated}:
            yield key(i, h), [(i, h)], ['zero']
    for site in all_heads:
        if site not in designated:
            yield key(*site), [site], ['zero']


def repeat_mask(rows):
    pairs = rows.unfold(1, 2, 1)
    return (pairs[:, :, None] == pairs[:, None, :]).all(-1).tril(-1).any(-1)


def expected_nll(prob, logp):
    # Use the same dot-product reduction for entropy and cross entropy.
    return -torch.bmm(prob.flatten(0, 1).unsqueeze(1),
                      logp.flatten(0, 1).unsqueeze(2)).view(prob.shape[:2])


def teacher_batches(model, rows):
    for batch in rows.split(2):
        ids, labels = batch[:, :-1], batch[:, 1:]
        logits, cache = model.teacher(ids)
        logp = logits.log_softmax(-1)
        loss = -logp.gather(-1, labels.unsqueeze(-1)).squeeze(-1)
        best = logp.max(-1).indices
        prob = logp.exp()
        entropy = expected_nll(prob, logp)
        del logits, logp
        yield ids, labels, cache, loss, best, prob, entropy, repeat_mask(batch)


def spend(model, batches, sites, mode, specs, means, scratch):
    layers = defaultdict(list)
    for i, h in sites:
        layers[i].append(h)
    losses, hit_nll, kl, same = [], [], [], []
    for ids, labels, cache, base, best, prob, entropy, hits in batches:
        def patch(i, x):
            change = {}
            for h in layers.get(i, ()):
                name = key(i, h)
                if mode == 'zero':
                    change[h] = 0 if h == 'mlp' else None
                elif mode == 'uniform':
                    change[h] = ('route', uniform())
                elif mode in ('mean', 'dev_mean'):
                    change[h] = means[name]
                else:
                    from programs import replace
                    change[h] = replace(mode, specs[name], ids, x, cache[i], h)
            return change

        logits = model.run(ids, patch, cache, min(layers), out=scratch[0])
        p = torch.log_softmax(logits, -1, out=scratch[1])
        nll = -p.gather(-1, labels.unsqueeze(-1)).squeeze(-1)
        losses.extend(nll.mean(-1).tolist())
        hit_nll.extend((nll * hits).sum(-1).tolist())
        ce = expected_nll(prob, p)
        kl.append(float((ce.view_as(entropy) - entropy).mean()))
        same.append(float((best == p.max(-1).indices).float().mean()))
        del logits, p
    return dict(loss=losses, hit=hit_nll, kl=sum(kl)/len(kl), agreement=sum(same)/len(same))


def evaluate(model, size, rows, out, phase):
    start = time.monotonic()
    path = out / (phase + '.json')
    progress = out / (phase + '.partial')
    result = read(progress) if progress.exists() else {}
    specs = means = None
    if phase == 'baseline':
        plan = baselines(model, size)
    elif phase == 'census':
        from programs import fit_means
        means = fit_means(model, torch.from_numpy(rows['dev'][:, :-1]))
        plan = census(model, size)
    else:
        from programs import trials, fit_means
        specs = read(out / 'programs.json')
        means = fit_means(model, torch.from_numpy(rows['fit'][:, :-1]))
        plan = trials(size, specs)
    batches = list(teacher_batches(model, torch.from_numpy(rows['test'][:TEST_ROWS[size]])))
    teacher = dict(loss=torch.cat([b[3].mean(-1) for b in batches]).tolist(),
                   hit=torch.cat([(b[3]*b[-1]).sum(-1) for b in batches]).tolist(),
                   counts=torch.cat([b[-1].sum(-1) for b in batches]).tolist(),
                   uniform_logits=math.log(model.cfg['vocab_size']))
    if phase == 'baseline':
        result['teacher'] = teacher
    else:
        if teacher != read(out / 'baseline.json')['teacher']:
            raise RuntimeError('teacher changed since baseline')
    # Reuse two large readout buffers instead of paging hundreds of GB.
    scratch = [torch.empty_like(batches[0][5]) for _ in range(2)]
    for name, sites, arms in plan:
        entry = result.setdefault(name, {})
        for arm in arms:
            if arm in entry:
                continue
            entry[arm] = spend(model, batches, sites, arm, specs, means, scratch)
            save(progress, result)
        if len(result) % 5 == 0 or name == 'joint':
            print(size, phase, name, round(time.monotonic()-start), 's', rss(), 'MiB', flush=True)
    progress.replace(path)
    print(size, phase, 'done', round(time.monotonic()-start), 's', rss(), 'MiB', flush=True)


@torch.inference_mode()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('size', type=int, choices=TEST_ROWS)
    ap.add_argument('phase', choices=['baseline', 'census', 'fit', 'test', 'all'])
    ap.add_argument('--root', type=Path, default=ROOT / 'results')
    args = ap.parse_args()
    size = args.size
    if size == 410 and not (ROOT / 'PREDICTION.md').exists():
        raise RuntimeError('Forecast must precede 410M inference')
    out = args.root / str(size)
    out.mkdir(exist_ok=True, parents=True)
    model, timing = preflight(size)  # no scoring or fitting path bypasses the exact test
    save(out / ('gate_' + args.phase + '.json'), timing)
    rows = locked()
    for stage in ('baseline', 'census', 'fit', 'test'):
        if args.phase not in (stage, 'all'):
            continue
        file = out / (('programs' if stage == 'fit' else stage) + '.json')
        if file.exists():
            print('already complete', file)
            continue
        if stage != 'baseline' and not (out / 'baseline.json').exists():
            raise RuntimeError('Freeze baseline first')
        if stage in ('fit', 'test') and not (out / 'census.json').exists():
            raise RuntimeError('Freeze complete census first')
        if stage == 'fit':
            from programs import fit
            save(file, fit(model, size, torch.from_numpy(rows['fit'][:, :-1]), torch.from_numpy(rows['dev'])))
        else:
            evaluate(model, size, rows, out, stage)


if __name__ == '__main__':
    main()
