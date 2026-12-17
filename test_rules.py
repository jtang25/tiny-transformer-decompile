import unittest

import torch

from rules import ROUTES, route, full, sparse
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

    def test_selective_lesion(self):
        ids = torch.tensor([[1, 2, 1, 4]])
        class Trace:
            prob = route('uniform', ids)[:, None]
        for mode, column in [('block_next', 1), ('block_match', 0)]:
            _, p = replace(mode, {}, ids, None, Trace, 0)
            self.assertEqual(p[0, 2, column].item(), 0.)
            torch.testing.assert_close(p.sum(-1), torch.ones_like(ids).float())

    def test_normalized(self):
        for prefix in ([], [1, 2, 1], [187]):
            self.assertAlmostEqual(sum(probability(prefix, i) for i in range(VOCAB)), 1)


if __name__ == '__main__':
    unittest.main()
