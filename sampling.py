"""One depth-stratified design for the 12-head comparison across all sizes."""
import json

import numpy as np

from inputs import TEST_ROWS, ROOT, config, heads


def sample(size):
    c = config(size)
    layers, width = c['num_hidden_layers'], c['num_attention_heads']
    rng = np.random.default_rng(71 + size)
    # Flatten in layer-major order. Each equal stratum covers two layers,
    # one layer, or half of one layer for these architectures.
    grid = np.arange(layers * width)
    selected = []
    for group in np.split(grid, 12):
        layer = int(rng.choice(np.unique(group // width)))
        available = group[group // width == layer] % width
        selected.append((layer, int(rng.choice(available))))
    if size >= 160 and selected != heads(size):
        raise ValueError('Large-model sample changed')
    return selected


def verify_sample(size):
    lock = json.loads((ROOT/'matched_samples.json').read_text())[str(size)]
    if lock != [list(pair) for pair in sample(size)]:
        raise ValueError('Matched sample changed')


if __name__ == '__main__':
    print(json.dumps({size: sample(size) for size in TEST_ROWS}, indent=2))
