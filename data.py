"""Deterministic split construction. Each array holds (context, labels) per example."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'work'
WORK.mkdir(exist_ok=True)
URL = ('https://raw.githubusercontent.com/karpathy/char-rnn/'
       '6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt')
SHA = '86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed'
ALPHABET = "\n !$&',-.3:;?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
TASKS = ('copy', 'xor', 'text')
PARTS = ('train', 'dev', 'test')


def digest(x):
    return hashlib.sha256(x).hexdigest()


def prepare(task):
    if task == 'text':
        path = WORK / 'input.txt'
        if not path.exists():
            raw = urlopen(URL, timeout=45).read()
            if digest(raw) != SHA:
                raise ValueError('Corpus hash mismatch')
            path.write_bytes(raw)
        raw = path.read_bytes()
        if digest(raw) != SHA:
            raise ValueError('Corpus hash mismatch')
        ids = np.array([ALPHABET.index(c) for c in raw.decode('ascii')], dtype='u1')
        n = 14600 + 1024 + 1500
        rows = ids[:n*65].reshape(n, 65)
        data = np.stack([rows[:, :-1], rows[:, 1:]], axis=1)
        return np.split(data, [14600, 15624])
    assert task in ('copy', 'xor')
    rng = np.random.default_rng(8401)
    ids = rng.choice(2**24, size=8192+1024+4096, replace=False)
    bits = ((ids[:, None] >> np.arange(24)) & 1).astype('u1')
    labels = np.zeros_like(bits)
    labels[:, 2:] = bits[:, :-2]
    if task == 'xor':
        labels ^= bits
    labels ^= rng.random(bits.shape) < .08
    data = np.stack([bits, labels], axis=1)
    return np.split(data, [8192, 9216])


def split(task, part):
    lock = json.loads((ROOT / 'splits.json').read_text())[task][part]
    array = prepare(task)[PARTS.index(part)]
    if list(array.shape) != lock['shape'] or digest(array.tobytes()) != lock['sha256']:
        raise ValueError(f'Unregistered data for {task}/{part}')
    return array.astype('int64')


if __name__ == '__main__':
    manifest = {task: {name: dict(shape=list(a.shape), sha256=digest(a.tobytes()))
                       for name, a in zip(PARTS, prepare(task))} for task in TASKS}
    print(json.dumps(manifest, indent=2))
