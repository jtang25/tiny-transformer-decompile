# What survived rewriting Pythia?

**The readable full writes restored at most 0.86% of the all-head
development-mean loss gap along the cumulative curve.** Routing alone
reached 45.82%. I found a previous-token rule that transferred at every
size, but could not reproduce what those heads write.

![Cumulative recovery](results/composition.svg)

## How to read the curve

Each model gets 12 heads sampled across depth, the same 2,048 held-out
Shakespeare predictions and 128-token contexts. Order heads by individual
development loss saved over replacing the head by its mean development
write. Replace successive prefixes of that order and recompute downstream
states. Stop at the first prefix that fails to improve on its own mean
lesion. Routing must also beat causal uniform attention.

The plotted numerator is the net loss saved at the last winning prefix.
The denominator is the damage from mean-ablating **every head in that
model**. This measures a gain conditional on the rest of the network.
It can be small even when several heads beat mean. It is distinct from
the share of the model's improvement over uniform logits, reported in the
[full tables](results/RESULTS.md).

Stopping on test is descriptive. We also locked a cutoff on development
text before scoring the new prefixes. At 410M, 11 strict test prefixes
won, yet the last saved only 0.05% of all-head damage. The bootstrap count
spanned 0–12. The development cutoff of 12 gave −0.06% [−0.56, 0.46].
There is no clear monotonic size trend. Twelve heads cover half of 14M
and only 1/32 of 410M. Changing coverage, single samples, and the order
of interventions confound a scaling interpretation.

## Where the gap comes from

The [strict program](rules.py) reads raw incoming residual coordinates.
It scales a local transformation and optionally a causal average of the
same coordinates. Normalization uses the current row's mean and population
variance, without learned gain or bias. It cannot rotate one channel
into another. Routing retains learned value and output maps.

On 8,192 targets at 14M, forcing all pools to self gave −118.1% local
joint recovery. Restoring position and history added 3.7 points, then
true token matches added 0.1 point. These are ordered differences with
shared gains. Upstream states already encode tokens. Four fitted channel
offsets per head improved the joint result to −80.7% and are labeled
gray. Neither approach matched the constant mean vector. These
results constrain this particular family of programs.

Across 144 main head tests, **0 strict and 30 routing** rules recovered
at least half of a ≥0.01-nat mean gap, with routing also beating uniform.
Only 73 lesions cleared the gap threshold. Individual gains need not
compose. At 14M, routing recovered 13.9% on average single-head losses
and −51.1% when replacing all heads together.

Uniform routing beat zeroing all heads at every size but lost to
development means at every size. The mean-based recoveries were −58.5%,
−14.4%, −46.4%, −32.8% and −43.8% in size order. The choice of lesion
matters. This comparison alone cannot diagnose distribution shift.

## A fixed routing program and an intervention

One head per size fitted a mixture dominated by the previous token with
a geometric recency tail. After inspecting the primary results I locked
a [75/25 implementation](transfer_rules.py) and tested it on 2,048 new
targets. **It recovered 87.4–98.0% against mean and beat uniform at every
size.** A fixed scalar full write lost to mean at all five. This exploratory
check includes two heads outside the main samples. The main counts exclude
it. A good substitute does not uniquely identify the teacher's algorithm.

At 14M L3H3, blocking attention to prior continuations on 966 repeated pairs
cost 0.520 nats per repeat. Blocking the matching tokens instead cost
0.083. The paired difference was 0.437 [0.363, 0.509]. This supports a
role for induction-like routing. The contrast was also positive at 31M
and 70M, inconclusive in the two larger samples. I established no
unpublished mechanism. See [the prior-work notes](PRIOR.md) for how the
routing comparison relates to Hayes, Li & Andreas and other work.

## Limits and forecasts

* All 648 heads and 54 MLPs received individual zero lesions. Every head
  has a routing fit. Full writes were tested on all heads through 70M
  and the designated samples above that. The 14M MLP selected on dev
  (layer 0) recovered −42.1% against mean. MLP and attention lesions
  interact strongly. At 410M, mean-ablating MLPs alone costs more than
  ablating both groups, so equal interaction allocation gives heads a
  negative share. Individual lesion costs cannot be added.
* The [weight-free predictor](standalone.py) scored 7.489 nats versus
  4.818 at 14M, 55.4% higher. This behavioral control missed the 10%
  target. The model has not been decompiled end to end.
* On the [pre-fit zero scale](PREDICTIONS.md), the two designated joint
  endpoints differed by about five points, with 410M higher. The predicted routing advantage of ≥25 points
  held at four sizes. Previous-token dominance recurred. First-position
  dominance was absent at the three smallest sizes. The MLP share exceeded
  a third at every size under zero lesions.
* The [conditional 410M forecast](PREDICTION.md) missed both cumulative
  shares by about 0.05 point but missed the strict count by 11 heads.
  Strict and routing joint predictions missed by +46.39 and +34.87 points
  against mean. Both zero-based errors were under one point. The
  [error table](results/RESULTS.md#410m-prediction-errors) includes the
  initial unconditional predictions too.
* Two CPU cores, float32, inference only. The 410M census alone took
  3,809 seconds, missing the one-hour target. Exact logit checks use a
  seeded batch at each size. The paired 95% intervals resample windows,
  with no adjustment for head selection, multiple testing or correlated
  passages. Pretraining overlap is unknown. The [protocol log](PYTHIA.md)
  records changes after early results, including the primary baseline,
  matched comparison and cumulative stopping rule.
