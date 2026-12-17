# Evaluation contract (before training or decompilation)

The byte hashes in splits.json lock every input and label, including order.
Use Python 3.12, PyTorch CPU 2.8.0 and NumPy 2.3.5. All models are causal
pre-norm decoder transformers with learned token and absolute position
embeddings, softmax attention, GELU feed-forwards and a final normalization.
Train end to end with cross-entropy, with no mechanistic supervision.
Use the final checkpoint. No test-time fitting, seed selection or early stopping.

| Task | Width / layers / heads per layer / FF | Train / dev / test windows | Scored positions | Seed / updates / batch |
|---|---|---|---|---|
| copy | 12 / 1 / 1 / 24 | 8192 / 1024 / 4096 | 2…23 | 71 / 1800 / 64 |
| xor | 12 / 1 / 1 / 24 | 8192 / 1024 / 4096 | 2…23 | 71 / 3000 / 64 |
| text | 32 / 2 / 4 / 64 | 14600 / 1024 / 1500 | 0…63 | 71 / 3000 / 32 |

Toy examples are distinct 24-bit contexts from a fixed random permutation
sample. At t predict x[t−2], or x[t−2] XOR x[t], flipped independently with
probability .08. The tasks share contexts and noise. They are supervised
sequence tasks. Text predicts the next raw character on Tiny Shakespeare.
Split consecutive disjoint windows of 65 characters, with no context across
windows. Score all 96,000 test targets. The trailing unused bytes are discarded.
The source URL, checksum, tokenizer and generators are in data.py.

## Interventions and denominator

For each site run the same model on the same examples with exactly that site
ablated or replaced. Hold all other weights fixed and recompute downstream
nodes. Use the complete causal token prefix as input to a program. Declare
a program that bypasses a component's internal inputs as such.

* Whole attention head = its additive write after its slice of the output
  projection. Zero that vector. Joint head ablations zero each selected write.
* Routing only = the normalized attention pattern. Substitute a causal uniform
  distribution over positions 0 through t. Retain the value and output
  projections in both conditions. Never count routing as a whole head.
* Feature = one post-GELU scalar before the outgoing linear map. Zero that
  scalar. Select the single most damaging individual zero lesion per layer by
  **dev** CE. Score all heads, both individual and joint within each layer,
  the selected feature, whole MLP and full block on test.
* MLP = its final additive vector. Zero it. Block = both residual writes.
  Skip the block. For all blocks together, keep embeddings and readout.
* Standalone full model = zero logits (uniform). Also compare against an
  unconditional distribution, the mean teacher probabilities on the first
  1024 training windows. That distribution is a diagnostic, never a program.
  Report recovery beyond it as well to expose the effect of class imbalance.
* For vector and feature lesions also give a constant control using the
  unmodified site's mean over scored positions of the first 1024 training
  windows. For joint lesions sum the corresponding mean writes. A constant
  control never replaces the primary denominator.

Let T, A and P be mean held-out cross-entropy in nats per scored target for
teacher, same-site ablation and program. Report (A−P)/(A−T), without clipping,
and the raw losses. If A−T ≤ 0.001 nats, omit the unstable fraction and
retain the losses. Flag gaps under 0.01 as weak. Also report forward KL
from teacher to patched predictions and top-1 agreement to expose cases
where the task loss is misleading. Never add component fractions.

Use paired percentile intervals (2.5%, 97.5%, 1000 resamples, NumPy seed 41)
on the ratio by resampling whole toy windows or groups of 10 adjacent text
windows. Omit intervals if the resampled gap crosses zero at the 2.5th
percentile. These describe sampling uncertainty, conditional on a single
training run. Day 2 passes if a **complete** toy head with gap ≥ .01 has
a readable replacement whose lower bound exceeds 50%. No gray adapter needed.

## Separation and readability

Use train traces and dev only for discovery, diagnosis and choice of constants.
Freeze programs in Git before test. Report every frozen variant. Do not revise
programs after seeing that task's test scores. New studies need fresh splits.
No network calls, examples, per-token tables or weight matrices in programs.
Permit short scalar rules and explicit channel groups. Report continuous
fitted residual directions separately as gray, alongside a version without them.
Also distinguish a standalone behavioral predictor from a composed circuit.
