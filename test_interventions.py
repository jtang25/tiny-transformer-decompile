"""Local algebra and integration checks with synthetic, causally masked traces."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import torch

from experiment import evaluate, save
from neox import NeoX
from programs import fit
from report import analysis


class Synthetic(unittest.TestCase):
    def setUp(self):
        c = dict(num_hidden_layers=2, num_attention_heads=2, hidden_size=16,
                 use_parallel_residual=True, hidden_act='gelu', layer_norm_eps=1e-5,
                 rotary_pct=.25, rotary_emb_base=10000, vocab_size=32)
        torch.manual_seed(2001)
        state = {'embed_out.weight': torch.randn(32, 16), 'embed_in.weight': torch.randn(32, 16)}
        for p in ['final_layer_norm'] + [f'layers.{i}.{name}' for i in range(2)
                                          for name in ('input_layernorm', 'post_attention_layernorm')]:
            state[p+'.weight'] = torch.ones(16)
            state[p+'.bias'] = torch.zeros(16)
        for i in range(2):
            for name, a, b in [('attention.query_key_value', 16, 48), ('attention.dense', 16, 16),
                               ('mlp.dense_h_to_4h', 16, 64), ('mlp.dense_4h_to_h', 64, 16)]:
                p = f'layers.{i}.' + name
                state[p+'.weight'] = torch.randn(b, a) * .1
                state[p+'.bias'] = torch.randn(b) * .1
        for target, value in [('neox.config', c), ('neox.weights', None), ('neox.load_file', state),
                              ('inputs.config', c), ('report.config', c)]:
            self.enterContext(patch(target, return_value=value))
        self.model = NeoX(14)
        self.rows = {part: np.random.default_rng(i).integers(0,32,(2,129))
                     for i, part in enumerate(['fit','dev','test'])}

    def test_entropy_and_cross_entropy_use_same_reduction(self):
        from experiment import expected_nll, teacher_batches
        ids, _, _, _, _, prob, entropy, _ = next(teacher_batches(
            self.model, torch.from_numpy(self.rows['test'])))
        cross = expected_nll(prob, self.model.run(ids).log_softmax(-1))
        torch.testing.assert_close(entropy, cross, rtol=0, atol=0)

    def test_order_and_stopping(self):
        from composition import consecutive, rank
        from prefix_report import run_lengths
        scores = {'0.0':{'strict':2, 'dev_mean':3}, '0.1':{'strict':3, 'dev_mean':3},
                  '1.0':{'strict':2, 'dev_mean':3}}
        self.assertEqual(rank(scores,[(0,1),(1,0),(0,0)],'strict'),[(0,0),(1,0),(0,1)])
        wins = np.array([[True,False,True],[False,True,True],[True,True,True]])
        self.assertEqual(run_lengths(wins).tolist(), [1,0,3])
        self.assertEqual(consecutive(wins[0]),1)

    def test_accounting(self):
        model = self.model
        ids = torch.from_numpy(self.rows['test'][:, :-1])
        logits, cache = model.teacher(ids)
        tr = cache[0]
        bias = model.params['layers.0.attention.dense.bias']
        empty = model.add(0, tr, {0: None, 1: None, 'mlp': 0})
        torch.testing.assert_close(empty, tr.x + bias)
        torch.testing.assert_close(model.add(0,tr), empty + tr.mlp + model.write(0,0,tr) + model.write(0,1,tr))
        restore = {h: ('route', tr.prob[:, h]) for h in range(2)}
        torch.testing.assert_close(model.add(0, tr, restore), model.add(0, tr), rtol=0, atol=0)
        for i in range(2):
            def lesion(j, x):
                return {1: None} if i == j else {}
            a = model.run(ids, lesion, cache, i)
            b = model.run(ids, lesion)
            torch.testing.assert_close(a, b, rtol=0, atol=0)
            self.assertFalse(torch.equal(logits, b))

    @torch.inference_mode()
    def test_stages(self):
        with tempfile.TemporaryDirectory(dir='work') as folder:
            path = Path(folder)/'14'
            path.mkdir()
            for phase in ('baseline','census'):
                evaluate(self.model,14,self.rows,path,phase)
            specs = fit(self.model,14,torch.from_numpy(self.rows['fit'][:, :-1]),
                        torch.from_numpy(self.rows['dev']))
            save(path/'programs.json', specs)
            evaluate(self.model,14,self.rows,path,'test')
            from inputs import repeats
            counts = repeats(self.rows['test'])
            from report import read
            def manifest(p):
                return {'repeats':{'2':counts}} if p.name=='pythia_splits.json' else read(p)
            with patch('report.read', side_effect=manifest), patch.dict('report.TEST_ROWS',{14:2}):
                result = analysis(14,path,self.rows)
                self.assertEqual(result['sample'], 4)
                from tables import build
                from xml.etree import ElementTree
                from experiment import read as read_result, save as save_result
                report = read_result(path/'summary.json')
                report['matched'] = report['common']
                save_result(path/'summary.json', report)
                build(path.parent, [14])
                for file in ('complexity.svg','curve.svg'):
                    ElementTree.parse(path.parent/file)


if __name__ == '__main__':
    unittest.main()
