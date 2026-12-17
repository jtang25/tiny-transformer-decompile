# Pythia evaluation lock

This replaces the earlier toy-task plan for this study. No model training.
Use the final, non-deduped EleutherAI Pythias pinned by SHA-256 in
checkpoints.json. CPU float32, eval mode. Benchmark time and peak process
RSS on synthetic inputs before admitting each size. Use a separate fit,
freeze and test cycle per size. Commit a numerical forecast based on
smaller sizes before any forward pass on 410M, including preflight.

## Data and sampling

Reuse data.py's Tiny Shakespeare file and hash. Encode once without BOS
or EOS with the common Pythia tokenizer. Disjoint 33-token rows, dropping
the tail. Shuffle indices with NumPy seed 8401. Take 32 rows for trace
fitting, 16 for development and 48 for held-out testing. Score all 32
shifted targets per row, including the first prediction. See inputs.py
and pythia_splits.json for hashes and actual sampled coordinates.
This is held out from program selection. Pretraining overlap is unknown.
Neighbors within a work can be related.

* Inspect fit traces for every head. Test every head through 70M.
  For 160M and 410M split layers in order into 12 equal strata. Draw
  one uniform layer then one uniform head per stratum with seed 71 + size.
  The large-size curves are for these samples, with no imputation.
* If resources permit, test a whole MLP in each represented layer.
  Keep MLP results outside all head statistics.

## Lesions and alternatives

Freeze these definitions for all sizes now and compute and save teacher and
ablation losses **before** fitting at each size. Keep the scoring data out
of fit and development. Commit chosen programs before testing. One fixed
family across sizes. No changes in response to test outcomes.

* T is unmodified held-out next-token cross-entropy in nats. A zeros the
  head's entire additive write (including its value bias contribution,
  excluding the shared output bias). P replaces that write by a short
  function of causal token IDs and the incoming residual stream. No access
  to any learned projection, layer norm parameters, other head traces or
  token tables. Allow a few scalar coefficients. Label indexed channel
  fits separately as gray. Report the dense fit-set mean write as a
  diagnostic control only. Zero a whole MLP including its output bias.
* R changes just the attention probabilities and retains V and O. Report
  against the same zero A for comparability. Also compare R to causal
  uniform routing U, per the earlier protocol. Never count R as a full
  write. Include a uniform-logits baseline B = ln(vocabulary size).
* Run each intervention alone, then simultaneously on **all** designated
  heads, irrespective of individual scores. Recompute all affected
  downstream computations. Also measure zeroing all heads across the
  model when the designated heads are a sample. No summing head scores.

## Readouts

Report raw losses. Recovery = (A − P)/(A − T), unclipped. Omit fractions
for gaps ≤ 0.001 and flag gaps < 0.01 nats as weak. A head counts as
replaced if gap ≥ 0.01 and recovery ≥ 50%. Divide by **all designated
heads**, also show the strong-gap denominator. Apply the same criterion to
R using the same A. Report paired percentile intervals from 1,000 resamples
of whole test windows with replacement (NumPy seed 41), suppress intervals
if gap p2.5 ≤ 0. Flag cases with lower bound > 50%. This does not cover
head-sampling error or selection uncertainty. Record teacher forward KL
and top-1 agreement for patches as checks against behavioral drift.

For total loss, report joint recovery, and (A_joint − P_joint)/(B − T),
the signed fraction of the whole model's improvement over uniform logits
restored by the patch. Also give P_joint relative to T. For samples these
condition on remaining heads being intact. All-head zero measures a
different lesion. None of these fractions is a fraction of FLOPs,
a unique attribution, or a standalone model. A standalone weight-free
14M attempt must take only prefix IDs and score within 10% of T.
