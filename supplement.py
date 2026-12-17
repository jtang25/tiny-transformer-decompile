"""Additional matched-head comparisons on frozen rules, no program selection."""
import argparse
from pathlib import Path

import torch

from experiment import read, save, spend, teacher_batches
from inputs import ROOT, TEST_ROWS, locked
from neox import preflight
from programs import fit_means
from sampling import sample, verify_sample


@torch.inference_mode()
def supplement(size, root):
    verify_sample(size)
    folder = root/str(size)
    if (folder/'supplement.json').exists():
        return
    specs = read(folder/'programs.json')
    base = read(folder/'baseline.json')
    model, timing = preflight(size)
    save(folder/'gate_supplement.json', timing)
    data = locked()
    means = fit_means(model, torch.from_numpy(data['dev'][:, :-1]))
    batches = list(teacher_batches(model, torch.from_numpy(data['test'][:TEST_ROWS[size]])))
    if torch.cat([b[3].mean(-1) for b in batches]).tolist() != base['teacher']['loss']:
        raise RuntimeError('teacher changed since baseline')
    scratch = [torch.empty_like(batches[0][5]) for _ in range(2)]
    path = folder/'supplement.partial'
    results = read(path) if path.exists() else {}

    def score(name, sites, arm, dataset, vectors=means):
        entry = results.setdefault(name, {})
        if arm not in entry:
            entry[arm] = spend(model, dataset, sites, arm, specs, vectors, scratch)
            save(path, results)

    mlps = [(i, 'mlp') for i in range(model.layers)]
    every = [(i, h) for i in range(model.layers) for h in range(model.heads)]
    score('all_mlp', mlps, 'dev_mean', batches)
    score('both', every + mlps, 'dev_mean', batches)
    if size < 160:
        chosen = sample(size)
        common = batches[:8]  # 16 whole windows
        for mode in ['dev_mean', 'zero', 'uniform']:
            score('matched', chosen, mode, common)
        for mode in ['strict', 'route', 'gray', 'residual_only', 'without_tokens']:
            score('matched', chosen, mode, common)
        fit = fit_means(model, torch.from_numpy(data['fit'][:, :-1]))
        score('matched', chosen, 'mean', common, fit)
    path.replace(folder/'supplement.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('size', type=int, choices=TEST_ROWS)
    parser.add_argument('--root', type=Path, default=ROOT/'results')
    args = parser.parse_args()
    supplement(args.size, args.root)
