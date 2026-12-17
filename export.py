"""Print one specialized rule, count it, and check it against the shared code."""
import argparse
import json

import torch
import torch.nn.functional as F

from inputs import ROOT
from rules import full, routing, sparse


def kernel(name, out):
    if name in ('first', 'previous', 'self', 'two_back'):
        source = {'first': 'torch.zeros_like(t)', 'previous': '(t-1).clamp(min=0)',
                  'self': 't', 'two_back': '(t-2).clamp(min=0)'}[name]
        return [f'source = {source}', f'{out} = (source[:, None] == t).float()']
    expression = {
        'uniform': '(lag >= 0).float()',
        'recent': '0.5 ** lag.clamp(min=0)',
        'long_tail': '1 / (1 + lag.clamp(min=0))',
        'duplicate': '(ids[:, :, None] == ids[:, None, :]) & (lag > 0)',
        'induction': '(ids[:, :, None] == previous[:, None, :]) & (lag > 0)',
        'newline': 'ids[:, None, :] == 187',
        'after_newline': 'previous[:, None, :] == 187',
    }[name]
    lines = []
    if name in ('induction', 'after_newline'):
        lines.append('previous = F.pad(ids[:, :-1], (1, 0), value=-1)')
    lines += [f'matches = {expression}', 'weight = matches.float() * (lag >= 0)',
              'mass = weight.sum(-1, keepdim=True)',
              f'{out} = torch.where(mass > 0, weight / mass.clamp(min=1), (t == 0).float())']
    return lines


def emit(spec, mode):
    pattern = mode == 'route'
    constants = choices = 0
    lines = []
    if not pattern:
        local, gain, pool = spec['write']
        choices += 1
        constants += 1 + int(bool(pool))
        if local != 'raw' or pool:
            lines.append('z = F.layer_norm(x, (x.shape[-1],), weight=None, bias=None)')
        expr = dict(local='z', sign='z.sign()', raw='x', outliers='(z * (z.abs() >= 3))')[local]
        lines.append(f'write = {gain} * {expr}')
    if pattern or pool:
        a, b, mix = spec['route']
        constants += int(bool(mix))
        choices += 1 + int(bool(mix))
        lines.append('t = torch.arange(ids.shape[1])')
        if any(n not in ('first', 'previous', 'self', 'two_back') for n in (a, b)):
            lines.append('lag = t[:, None] - t[None, :]')
        lines.extend(kernel(a, 'p'))
        if mix:
            lines.extend(kernel(b, 'q'))
            lines.append(f'p = (1 - {mix}) * p + {mix} * q')
        lines.append('p = p.expand(len(ids), -1, -1)')
        if not pattern:
            lines.append(f'write += {pool} * (p @ z)')
    if mode == 'gray':
        for index, value in spec['offsets']:
            constants += 2
            lines.append(f'write[..., {index}] += {value}')
    lines.append('return p' if pattern else 'return write')
    source = 'def rule(ids, x):\n' + ''.join('    ' + line + '\n' for line in lines)
    return source, constants, choices, len(lines) + 1


def validate(spec, mode, width):
    source, count, choices, loc = emit(spec, mode)
    env = dict(torch=torch, F=F)
    exec(source, env)
    ids = torch.tensor([[9, 187, 3, 4, 9, 4, 1], [187, 19, 187, 31, 19, 4, 2]])
    x = torch.randn(2, 7, width, generator=torch.Generator().manual_seed(11))
    expected = (routing(spec['route'], ids) if mode == 'route'
                else (full if mode == 'strict' else sparse)(spec, ids, x))
    torch.testing.assert_close(env['rule'](ids, x), expected, atol=0, rtol=0)
    assert loc == len(source.splitlines())
    return count, choices, loc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('size')
    ap.add_argument('site', help='zero-indexed layer.head or layer.mlp')
    ap.add_argument('mode', choices=['strict', 'route', 'gray'])
    args = ap.parse_args()
    spec = json.loads((ROOT/'results'/args.size/'programs.json').read_text())[args.site]
    print('import torch\nimport torch.nn.functional as F\n')
    print(emit(spec, args.mode)[0])
