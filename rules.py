"""The entire replacement language. No checkpoint access or fitted tensors.

Shapes: ids[batch,time], residual[batch,time,channel]. Row i of a
routing matrix assigns weights to source positions 0 through i.
"""
import torch
import torch.nn.functional as F

ROUTES = ('self', 'previous', 'two_back', 'first', 'uniform', 'recent',
          'long_tail', 'duplicate', 'induction', 'newline', 'after_newline')


def route(name, ids):
    positions = torch.arange(ids.shape[1])
    lag = positions[:, None] - positions[None, :]
    causal = lag >= 0
    if name in ('self', 'previous', 'two_back', 'first'):
        offset = dict(self=0, previous=1, two_back=2, first=len(positions))[name]
        source = (positions - offset).clamp(min=0)
        return (source[:, None] == positions).float().expand(len(ids), -1, -1)
    if name == 'uniform':
        weight = causal.float()
    elif name == 'recent':
        weight = 0.5 ** lag.clamp(min=0)
    elif name == 'long_tail':
        weight = 1 / (1 + lag.clamp(min=0))
    elif name == 'duplicate':
        weight = (ids[:, :, None] == ids[:, None, :]) & (lag > 0)
    elif name == 'induction':
        # If the current token appeared at k, look at k+1, provided k+1 < t.
        previous = F.pad(ids[:, :-1], (1, 0), value=-1)
        weight = (ids[:, :, None] == previous[:, None, :]) & (lag > 0)
    elif name in ('newline', 'after_newline'):
        source = ids if name == 'newline' else F.pad(ids[:, :-1], (1, 0), value=-1)
        weight = source[:, None, :] == 187  # Pythia newline ID
    else:
        raise ValueError(name)
    weight = weight.float() * causal
    mass = weight.sum(-1, keepdim=True)
    # Fall back to the first position when there is no match.
    first = (positions == 0).float()
    return torch.where(mass > 0, weight / mass.clamp(min=1), first).expand(len(ids), -1, -1)


def routing(rule, ids):
    a, b, amount = rule
    if amount == 0:
        return route(a, ids)
    return (1 - amount) * route(a, ids) + amount * route(b, ids)


def directions(residual):
    z = F.layer_norm(residual, (residual.shape[-1],), weight=None, bias=None)  # no learned gain or bias
    return {'local': z, 'sign': z.sign(), 'outliers': z * (z.abs() >= 3),
            'raw': residual}


def full(spec, ids, residual):
    # One pointwise term plus (heads only) one average of previous states.
    local, gain, pooled_gain = spec['write']
    bases = directions(residual)
    result = gain * bases[local]
    if pooled_gain:
        result += pooled_gain * (routing(spec['route'], ids) @ bases['local'])
    return result


def sparse(spec, ids, residual):
    # Gray comparison only. Four fitted coordinates can store a short bias vector.
    result = full(spec, ids, residual)
    for channel, bias in spec['offsets']:
        result[..., channel] += bias
    return result


def residual_only(spec, residual):
    """Force every pool to read the current row, independent of ID and position."""
    local, gain, pooled_gain = spec['write']
    bases = directions(residual)
    return gain * bases[local] + pooled_gain * bases['local']


def without_tokens(spec, residual):
    """Unique, non-newline IDs turn off all content matches."""
    blank = torch.arange(residual.shape[1]).expand(*residual.shape[:2]) + 1000
    return full(spec, blank, residual)
