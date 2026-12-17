"""Select scalar programs from teacher traces. No test inputs or model updates."""
from itertools import combinations

import torch
import torch.nn.functional as F

from inputs import heads
from rules import residual_only, without_tokens, ROUTES, directions, full, route, routing, sparse


def induction_edges(ids):
    previous = F.pad(ids[:, :-1], (1, 0), value=-1)
    return (ids[:, :, None] == previous[:, None, :]).tril(-1)


def replace(mode, spec, ids, x, trace, h):
    if mode == 'residual_only':
        return residual_only(spec, x)
    if mode == 'without_tokens':
        return without_tokens(spec, x)
    if mode == 'strict':
        return full(spec, ids, x)
    if mode == 'gray':
        return sparse(spec, ids, x)
    if mode == 'route':
        return ('route', routing(spec['route'], ids))
    # Interventions on true attention only. No teacher pattern enters rules.py.
    assert mode in ('block_next', 'block_match')
    edges = induction_edges(ids)
    if mode == 'block_match':
        edges = edges.roll(-1, -1)  # column zero was empty
    p = trace.prob[:, h].masked_fill(edges, 0)
    mass = p.sum(-1, keepdim=True)
    return ('route', torch.where(mass > 0, p / mass, route('self', ids)))


def trials(size, specs):
    sites = heads(size)
    for l, h in sites:
        yield f'{l}.{h}', [(l, h)], ['strict', 'route', 'gray', 'mean']
    yield 'joint', sites, ['strict', 'route', 'gray', 'mean',
                           'residual_only', 'without_tokens']
    l, h = max(sites, key=lambda pair: specs['%d.%d' % pair]['induction_excess'])
    yield f'{l}.{h}', [(l, h)], ['block_next', 'block_match']
    if size == 14:
        l = specs['mlp_layer']
        yield f'{l}.mlp', [(l, 'mlp')], ['strict', 'gray', 'mean']


def basis(ids):
    return torch.stack([route(name, ids).reshape(-1) for name in ROUTES])


def best_routes(attention, bank):
    # Project each pattern onto every line segment between two simple rules.
    # Compute the squared errors from inner products to avoid expanding a grid.
    truth = attention.transpose(0, 1).flatten(1)
    gram = (bank @ bank.T).double()
    dots = (truth @ bank.T).double()
    scales = truth.square().sum(1).double()
    answers = []
    for dot, scale in zip(dots.tolist(), scales.tolist()):
        fits = []
        for i, j in combinations(range(len(ROUTES)), 2):
            ii, jj, ij = float(gram[i,i]), float(gram[j,j]), float(gram[i,j])
            den = ii + jj - 2 * ij
            t = (dot[j] - dot[i] - ij + ii) / max(den, 1e-12)
            t = round(min(1., max(0., t)), 3)
            err = scale + ii - 2*dot[i] + t*t*den - 2*t*(dot[j]-dot[i]-ij+ii)
            if t > .5:
                i, j, t = j, i, round(1 - t, 3)
            fits.append((err, [ROUTES[i], ROUTES[j] if t else ROUTES[i], t]))
        answers.append(min(fits)[1])
    return answers


def dot(x, y):
    return float(torch.dot(x.flatten(), y.flatten()))


def short(x):
    return float(f'{x:.4g}')


def fit_write(spec, train, dev):
    # Candidate forms and coefficients use fit. Choose a form by dev MSE.
    ids, x, target = train
    ids_d, xd, target_d = dev
    bases = directions(x)
    pool = routing(spec['route'], ids) @ bases['local'] if 'route' in spec else None
    candidates = []
    for name, local in bases.items():
        ll = dot(local, local)
        ly = dot(local, target)
        options = [(ly / max(ll, 1e-12), 0.)]
        if pool is not None:
            pp, lp, py = dot(pool, pool), dot(local, pool), dot(pool, target)
            det = ll * pp - lp**2
            if det > 1e-5 * ll * pp:
                options.append(((ly*pp - py*lp)/det, (py*ll - ly*lp)/det))
        for a, b in options:
            rule = [name, short(a), short(b)]
            error = full(dict(spec, write=rule), ids_d, xd) - target_d
            candidates.append((dot(error, error), rule))
    error, spec['write'] = min(candidates)
    spec['dev_write_explained'] = 1 - error / dot(target_d, target_d)
    bias = (target - full(spec, ids, x)).mean((0, 1))
    spec['offsets'] = [[k, short(float(bias[k]))] for k in bias.abs().topk(4).indices.tolist()]


def choose_mlp(model, ids, labels):
    losses = []
    for i in range(model.layers):
        total = 0.
        for x, y in zip(ids.split(2), labels.split(2)):
            logits = model.run(x, lambda j, _: {'mlp': 0} if i == j else {})
            total += float(F.cross_entropy(logits.flatten(0, 1), y.flatten()))
        losses.append(total / (len(ids) // 2))
    return losses


def fit(model, size, train, dev_rows):
    dev = dev_rows[:, :-1]
    result = {}
    mlp = None
    if size == 14:
        losses = choose_mlp(model, dev, dev_rows[:, 1:])
        result['dev_mlp_zero'] = losses
        result['mlp_layer'] = mlp = losses.index(max(losses))

    chosen = set(heads(size))
    bank = basis(train)
    edges = induction_edges(train)
    chance = (edges * route('uniform', train)).sum(-1).mean()
    a, b = model.embed(train), model.embed(dev)
    for l in range(model.layers):
        tr, val = model.trace(l, a), model.trace(l, b)
        patterns = best_routes(tr.prob, bank)
        for h, pattern in enumerate(patterns):
            attention = val.prob[:, h]
            err = attention - routing(pattern, dev)
            excess = (edges * tr.prob[:, h]).sum(-1).mean() - chance
            spec = dict(route=pattern, dev_route_explained=1 - dot(err, err)/dot(attention, attention),
                        induction_excess=float(excess), sampled=(l, h) in chosen)
            if (l, h) in chosen:
                fit_write(spec, (train, a, model.write(l, h, tr)),
                          (dev, b, model.write(l, h, val)))
            result[f'{l}.{h}'] = spec
        if l == mlp:
            spec = {}
            fit_write(spec, (train, a, tr.mlp), (dev, b, val.mlp))
            result[f'{l}.mlp'] = spec
        a, b = model.add(l, tr), model.add(l, val)
    return result


def fit_means(model, ids):
    # Dense diagnostic vectors are regenerated in memory, never exported as rules.
    means = {}
    x = model.embed(ids)
    for l in range(model.layers):
        tr = model.trace(l, x)
        for h in range(model.heads):
            means[f'{l}.{h}'] = model.write(l, h, tr).mean((0, 1))
        means[f'{l}.mlp'] = tr.mlp.mean((0, 1))
        x = model.add(l, tr)
    return means
