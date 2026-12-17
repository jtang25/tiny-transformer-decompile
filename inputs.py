"""Pinned final EleutherAI checkpoints and disjoint short-context text."""
import hashlib
import json
from urllib.request import urlopen

import numpy as np
from tokenizers import Tokenizer

from data import ROOT, WORK, URL, SHA, digest

MODELS = json.loads((ROOT / 'checkpoints.json').read_text())
TOKENIZER = 'c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624'
LENGTH = 32


def fetch(path, urls, expected):
    def valid(p):
        with p.open('rb') as f:
            return hashlib.file_digest(f, 'sha256').hexdigest() == expected

    if path.exists() and valid(path):
        return path
    tmp = path.with_suffix(path.suffix + '.part')
    for url in urls:
        try:
            with urlopen(url, timeout=180) as stream, tmp.open('wb') as f:
                while block := stream.read(1024 * 1024):
                    f.write(block)
            if valid(tmp):
                tmp.replace(path)
                return path
        except OSError as exc:
            print(path.name, type(exc).__name__, flush=True)
    raise ValueError(f'No verified download for {path.name}')


def artifact(size, filename, expected):
    urls = [f'https://huggingface.co/EleutherAI/pythia-{size}m/resolve/{ref}/{filename}'
            for ref in [MODELS[str(size)]['revision'], 'main', 'main']]
    return fetch(WORK / f'{size}.{filename}', urls, expected)


def config(size):
    return json.loads(artifact(size, 'config.json', MODELS[str(size)]['config']).read_text())


def weights(size):
    return artifact(size, 'model.safetensors', MODELS[str(size)]['weights'])


def windows():
    corpus = fetch(WORK / 'input.txt', [URL, URL], SHA)
    tok = Tokenizer.from_file(str(artifact(70, 'tokenizer.json', TOKENIZER)))
    ids = tok.encode(corpus.read_text('ascii'), add_special_tokens=False).ids
    n = len(ids) // (LENGTH + 1)
    rows = np.asarray(ids[:n * (LENGTH + 1)], dtype='<i8').reshape(n, -1)
    perm = np.random.default_rng(8401).permutation(n)
    return {s: rows[i] for s, i in zip(('fit', 'dev', 'test'),
                                      np.split(perm[:96], [32, 48]))}


def heads(size):
    cfg = config(size)
    layers, width = cfg['num_hidden_layers'], cfg['num_attention_heads']
    if size < 160:
        return [(l, h) for l in range(layers) for h in range(width)]
    rng = np.random.default_rng(71 + size)
    return [(int(rng.choice(group)), int(rng.integers(width)))
            for group in np.array_split(np.arange(layers), 12)]


def manifest(data):
    return dict(splits={k: dict(shape=list(v.shape), sha256=digest(v.tobytes()))
                        for k, v in data.items()},
                samples={s: heads(int(s)) for s in MODELS if int(s) >= 160})


def locked():
    data = windows()
    lock = json.loads((ROOT / 'pythia_splits.json').read_text())
    if json.loads(json.dumps(manifest(data))) != lock:
        raise ValueError('Split or head selection changed')
    return data


if __name__ == '__main__':
    print(json.dumps(manifest(windows()), indent=2))
