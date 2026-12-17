"""Weight-free next-ID predictor. Pipe JSON arrays of Pythia IDs, one per line.

This is a behavioral baseline, not an implementation of the residual circuit.
No imports from the experiment or checkpoint. No fitted parameters.
"""
import json
import math
import sys

VOCAB = 50304
NEWLINE = 187
NORMALIZER = sum(1 / (k + 128) for k in range(VOCAB))


def probability(prefix, target):
    # Earlier BPE merges tend to be more common. Give every ID support.
    prior = 1 / ((target + 128) * NORMALIZER)
    # Simple formatting prior, then local counts and induction.
    p = .91 * prior + .09 * (target == NEWLINE)
    if prefix:
        p = .85 * p + .15 * prefix.count(target) / len(prefix)
        following = [b for a, b in zip(prefix, prefix[1:]) if a == prefix[-1]]
        if following:
            p = .65 * p + .35 * following.count(target) / len(following)
    return p


def loss(row):
    return -sum(math.log(probability(row[:i], row[i]))
                for i in range(1, len(row))) / (len(row) - 1)


if __name__ == '__main__':
    for line in sys.stdin:
        print(loss(json.loads(line)))
