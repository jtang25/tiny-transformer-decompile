"""Float32 CPU GPT-NeoX with an intervention at each residual addition."""
import json
import resource
import sys
import time
from typing import NamedTuple

import torch
import torch.nn.functional as F
from safetensors.torch import load_file

from inputs import LENGTH, ROOT, config, weights

torch.set_num_threads(2)
torch.set_num_interop_threads(1)


class Trace(NamedTuple):
    x: torch.Tensor         # unnormalized block input, [batch, time, channel]
    prob: torch.Tensor      # [batch, head, time, time]
    value: torch.Tensor     # [batch, head, time, head channel]
    mix: torch.Tensor
    mlp: torch.Tensor


class NeoX:
    def __init__(self, size):
        self.cfg = c = config(size)
        self.layers = c['num_hidden_layers']
        self.heads = c['num_attention_heads']
        self.d = c['hidden_size']
        self.width = self.d // self.heads
        assert c['use_parallel_residual'] and c['hidden_act'] == 'gelu'
        assert c['layer_norm_eps'] == 1e-5 and not c.get('rope_scaling')
        self.params = {k.removeprefix('gpt_neox.'): v.float()
                       for k, v in load_file(weights(size)).items()
                       if k.endswith(('.weight', '.bias')) and not k.endswith('attention.bias')}
        r = int(self.width * c['rotary_pct'])
        freq = 1 / c['rotary_emb_base'] ** (torch.arange(0, r, 2).float() / r)
        angles = torch.outer(torch.arange(LENGTH), freq).repeat(1, 2)
        self.sin, self.cos = angles.sin(), angles.cos()
        self.mask = torch.ones(LENGTH, LENGTH, dtype=torch.bool).triu(1)

    def rotate(self, x):
        n = self.sin.shape[-1]
        a, b = x[..., :n].chunk(2, dim=-1)
        rotated = x[..., :n] * self.cos + torch.cat((-b, a), -1) * self.sin
        return torch.cat((rotated, x[..., n:]), -1)

    def norm(self, x, name):
        return F.layer_norm(x, (self.d,), self.params[name + '.weight'],
                            self.params[name + '.bias'])

    def linear(self, x, name):
        return F.linear(x, self.params[name + '.weight'], self.params[name + '.bias'])

    def trace(self, i, x):
        p = f'layers.{i}.'
        a = self.norm(x, p + 'input_layernorm')
        qkv = self.linear(a, p + 'attention.query_key_value')
        q, k, v = qkv.view(*x.shape[:2], self.heads, 3, self.width).transpose(1, 2).unbind(3)
        scores = (self.rotate(q) @ self.rotate(k).transpose(-1, -2)) * self.width**-0.5
        prob = scores.masked_fill_(self.mask, -torch.inf).softmax(-1)
        m = self.norm(x, p + 'post_attention_layernorm')
        m = F.gelu(self.linear(m, p + 'mlp.dense_h_to_4h'))
        return Trace(x, prob, v, prob @ v, self.linear(m, p + 'mlp.dense_4h_to_h'))

    def write(self, i, h, trace):
        w = self.params[f'layers.{i}.attention.dense.weight']
        return F.linear(trace.mix[:, h], w[:, h*self.width:(h+1)*self.width])

    def add(self, i, trace, changes=None):
        # A tensor replaces a complete write. ('route', probabilities)
        # retains the original V and O. Shared output bias is added once.
        mix, mlp = trace.mix, trace.mlp
        extra = []
        if changes:
            mix = mix.clone()
            for h, value in changes.items():
                if h == 'mlp':
                    mlp = value
                elif isinstance(value, tuple):
                    assert value[0] == 'route'
                    mix[:, h] = value[1] @ trace.value[:, h]
                else:
                    mix[:, h] = 0
                    if value is not None:
                        extra.append(value)
        attn = self.linear(mix.transpose(1, 2).reshape_as(trace.x), f'layers.{i}.attention.dense')
        for vector in extra:
            attn = attn + vector
        return mlp + attn + trace.x

    def embed(self, ids):
        return self.params['embed_in.weight'][ids]

    def readout(self, x, out=None):
        normalized = self.norm(x, 'final_layer_norm')
        w = self.params['embed_out.weight']
        if out is None:
            return F.linear(normalized, w)
        torch.mm(normalized.flatten(0, 1), w.T, out=out.flatten(0, 1))
        return out

    def run(self, ids, patch=None, cache=None, start=0, out=None):
        """Reuse only an unaffected prefix, including the first changed layer's inputs."""
        x = self.embed(ids) if start == 0 else cache[start].x
        for i in range(start, self.layers):
            trace = cache[i] if i == start and cache is not None else self.trace(i, x)
            x = self.add(i, trace, patch(i, trace.x) if patch else None)
        return self.readout(x, out)

    def teacher(self, ids):
        cache = []
        x = self.embed(ids)
        for i in range(self.layers):
            cache.append(self.trace(i, x))
            x = self.add(i, cache[-1])
        return self.readout(x), cache


def rss():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)


@torch.inference_mode()
def preflight(size):
    model = NeoX(size)
    ids = torch.randint(0, 50000, (2, LENGTH), generator=torch.Generator().manual_seed(71))
    logits = model.run(ids)
    times = []
    for _ in range(3):
        start = time.perf_counter()
        model.run(ids).log_softmax(-1)
        times.append(time.perf_counter() - start)
    reused = model.run(ids, out=torch.empty_like(logits))
    torch.testing.assert_close(logits, reused, atol=0, rtol=0)
    del reused
    result = dict(tokens=ids.numel(), seconds=round(sorted(times)[1], 4), peak_MiB=rss())
    print(size, result, flush=True)
    # Independent implementation, loaded from exactly the same parameters.
    from transformers import GPTNeoXConfig, GPTNeoXForCausalLM
    cfg = GPTNeoXConfig(**model.cfg)
    cfg._attn_implementation = 'eager'
    with torch.device('meta'):
        ref = GPTNeoXForCausalLM(cfg)
    ref.to_empty(device='cpu')
    ref.gpt_neox.rotary_emb = type(ref.gpt_neox.rotary_emb)(config=cfg)
    state = {('' if k.startswith('embed_out.') else 'gpt_neox.') + k: v
             for k, v in model.params.items()}
    ref.load_state_dict(state, assign=True)
    expected = ref.eval()(ids, use_cache=False).logits
    result['max_abs_logit_error'] = float((logits - expected).abs().max())
    print('HF max abs error', result['max_abs_logit_error'], flush=True)
    torch.testing.assert_close(logits, expected, atol=0, rtol=0)
    return model, result


if __name__ == '__main__':
    size = int(sys.argv[1])
    if size == 410:
        assert (ROOT / 'PREDICTION.md').is_file()
    _, result = preflight(size)
    out = ROOT / 'results' / str(size)
    out.mkdir(exist_ok=True, parents=True)
    (out / 'preflight.json').write_text(json.dumps(result, indent=2) + '\n')
