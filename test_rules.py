import unittest

import torch

from rules import directions, residual_only, without_tokens, ROUTES, route, full, sparse
from programs import replace, induction_edges, best_routes, basis
from standalone import probability, VOCAB


class Programs(unittest.TestCase):
    def test_causal(self):
        ids = torch.tensor([[4, 187, 6, 4, 187, 3]])
        x = torch.arange(48).float().view(1, 6, 8) ** 2
        for name in ROUTES:
            p = route(name, ids)
            self.assertTrue((p.triu(1) == 0).all(), name)
            torch.testing.assert_close(p.sum(-1), torch.ones_like(ids).float())
            spec = dict(route=[name, 'first', .2], write=['sign', .1, .2], offsets=[[1, .1]])
            for rule in full, sparse:
                torch.testing.assert_close(rule(spec, ids, x)[:, :4],
                                           rule(spec, ids[:, :4], x[:, :4]))
        self.assertEqual(route('induction', ids)[0, 3, 1].item(), 1)
        self.assertEqual(route('duplicate', ids)[0, 3, 0].item(), 1)
        self.assertTrue(induction_edges(ids)[0, 3, 1])
        recovered = best_routes(route('previous', ids)[:, None], basis(ids))
        self.assertEqual(recovered[0][0], 'previous')

    def test_residual_interface(self):
        from unittest.mock import patch
        import torch.nn.functional as F
        x = torch.randn(2, 5, 16)
        spec = dict(route=['duplicate', 'first', .25], write=['local', 1., .25])
        with patch.object(F, 'layer_norm', wraps=F.layer_norm) as fn:
            z = directions(x)['local']
            fn.assert_called_once_with(x, (16,), weight=None, bias=None)
        manual = (x - x.mean(-1, keepdim=True)) / (x.var(-1, unbiased=False, keepdim=True) + 1e-5).sqrt()
        torch.testing.assert_close(z, manual)
        torch.testing.assert_close(residual_only(spec, x), 1.25*z)
        torch.testing.assert_close(without_tokens(spec, x), z + .25*z[:, :1])

    def test_selective_lesion(self):
        ids = torch.tensor([[1, 2, 1, 4]])
        class Trace:
            prob = route('uniform', ids)[:, None]
        for mode, column in [('block_next', 1), ('block_match', 0)]:
            _, p = replace(mode, {}, ids, None, Trace, 0)
            self.assertEqual(p[0, 2, column].item(), 0.)
            torch.testing.assert_close(p.sum(-1), torch.ones_like(ids).float())

    def test_exports(self):
        from export import validate
        for name in ROUTES:
            spec = dict(route=[name, 'first', .25], write=['outliers', .2, -.1],
                        offsets=[[i, .1] for i in range(4)])
            for mode, n in [('route', 1), ('strict', 3), ('gray', 11)]:
                self.assertEqual(validate(spec, mode, 16)[0], n)

    def test_transfer_programs(self):
        from rules import routing
        from transfer import SPEC
        from transfer_rules import previous_and_recent, full_write
        for width in (128, 256, 512, 768, 1024):
            ids = torch.arange(128).expand(2, -1)
            x = torch.randn(2, 128, width)
            torch.testing.assert_close(previous_and_recent(ids), routing(SPEC['route'], ids),
                                       atol=0, rtol=0)
            torch.testing.assert_close(full_write(ids, x), full(SPEC, ids, x), atol=0, rtol=0)

    def test_normalized(self):
        for prefix in ([], [1, 2, 1], [187]):
            self.assertAlmostEqual(sum(probability(prefix, i) for i in range(VOCAB)), 1)


if __name__ == '__main__':
    unittest.main()
