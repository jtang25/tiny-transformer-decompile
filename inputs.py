"""Pinned final EleutherAI checkpoints and disjoint short-context text."""
import hashlib
import json
from urllib.request import urlopen

import numpy as np
from tokenizers import Tokenizer

from data import ROOT, WORK, URL, SHA, digest

MODELS = json.loads((ROOT / 'checkpoints.json').read_text())
TOKENIZER = 'c24618a1b3e6a38167beff1c72cffd126c3a66254347304b50547d12c5f25624'
LENGTH = 128
TEST_ROWS = {14: 64, 31: 32, 70: 32, 160: 16, 410: 16}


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


def shuffled_rows():
    corpus = fetch(WORK / 'input.txt', [URL, URL], SHA)
    tok = Tokenizer.from_file(str(artifact(70, 'tokenizer.json', TOKENIZER)))
    ids = tok.encode(corpus.read_text('ascii'), add_special_tokens=False).ids
    n = len(ids) // (LENGTH + 1)
    rows = np.asarray(ids[:n * (LENGTH + 1)], dtype='<i8').reshape(n, -1)
    perm = np.random.default_rng(8401).permutation(n)
    return rows[perm]


def windows():
    rows = shuffled_rows()
    return dict(fit=rows[:16], dev=rows[16:24], test=rows[24:88])


def heads(size):
    cfg = config(size)
    layers, width = cfg['num_hidden_layers'], cfg['num_attention_heads']
    if size < 160:
        return [(l, h) for l in range(layers) for h in range(width)]
    rng = np.random.default_rng(71 + size)
    return [(int(rng.choice(group)), int(rng.integers(width)))
            for group in np.array_split(np.arange(layers), 12)]


def repeats(rows):
    """Can the prefix supply the actual next token via a previous occurrence?"""
    counts = dict(opportunities=0, bigrams=0, trigrams=0, lexical=0,
                  distant=0, windows_with_bigrams=0, windows_with_trigrams=0)
    for row in rows:
        seen, pairs, triples = set(), {}, set()
        hits = long_hits = 0
        for i in range(len(row) - 1):
            key = tuple(row[i:i+2])
            triple = tuple(row[max(0, i-1):i+2])
            counts['opportunities'] += int(row[i] in seen)
            if key in pairs:
                hits += 1
                counts['lexical'] += int(row[i+1] >= 256)
                counts['distant'] += int(i - pairs[key] >= 32)
            long_hits += int(i > 0 and triple in triples)
            seen.add(row[i])
            pairs.setdefault(key, i)
            if i > 0:
                triples.add(triple)
        counts['bigrams'] += hits
        counts['trigrams'] += long_hits
        counts['windows_with_bigrams'] += int(hits > 0)
        counts['windows_with_trigrams'] += int(long_hits > 0)
    return counts


def manifest(data):
    return dict(test_rows=TEST_ROWS, repeats={n: repeats(data['test'][:n])
                                             for n in sorted(set(TEST_ROWS.values()))},
                splits={k: dict(shape=list(v.shape), sha256=digest(v.tobytes()))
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
