# Pythia evaluation lock

## Reading this log

The dated order is in Git. The amendments below preserve the earlier
definitions and explain what changed. Later user requests supersede earlier
ones. In the final analysis development-mean ablation is primary and zero
is secondary. The main scaling curve uses the 12-head cumulative comparison
on the common first 16 windows. Full-budget individual and joint results,
the all-head series, and a fresh exploratory transfer test are separate.
Read [the results](results/RESULTS.md) for the active denominators.

This replaces the earlier toy-task plan for this study. No model training.
Use the final, non-deduped EleutherAI Pythias pinned by SHA-256 in
checkpoints.json. CPU float32, eval mode. Require exact elementwise agreement with Hugging Face eager logits on a
seeded 2 × 128 batch before scoring each model. Benchmark time and peak process
RSS on synthetic inputs before admitting each size. Use a separate fit,
freeze and test cycle per size. Commit a numerical forecast based on
smaller sizes before any forward pass on 410M, including preflight.

## Data and sampling

Reuse data.py's Tiny Shakespeare file and hash. Encode once without BOS
or EOS with the common Pythia tokenizer. Disjoint 129-token rows, dropping
the tail. Shuffle indices with NumPy seed 8401. Take 16 rows for trace
fitting, 8 for development and the next 64 for held-out testing. Use
nested prefixes of 64, 32, 32, 16, 16 test rows for 14, 31, 70, 160,
410M respectively to spend more CPU on small models. Score all 128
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

## Longer-context amendment before fitting

The 32-token design at 8d7a64b is superseded before any fit or test.
Count repeated next-token pairs and triples at each test budget. A bigram
hit at t means an earlier occurrence of x[t] was followed by the true
next ID. Also count hits at distance ≥32 and those whose target ID ≥256
(a rough proxy for avoiding common single-byte punctuation). These
diagnostics can use labels. Replacement rules never see them.

Intervention check for induction. Among designated heads select the one
with greatest mean excess attention over uniform to positions j < t
where j > 0 and x[j−1] = x[t], on fit only. At test time remove **only**
those edges and renormalize the remainder (fall back to self if empty).
Compare to removing the preceding, matching-token edges for the same
queries. Report paired CE changes overall and on repeated bigrams with
window bootstrap intervals. This tests sensitivity, not a unique circuit.

Report a common first-16-window sensitivity analysis alongside the larger
samples. Bootstrap by resampling the same windows across all arms. Individual
intervals are descriptive, with no multiplicity correction. Use mean per-window
CE (equal lengths), and aggregate sums over resampled hits for subgroups.

## Coverage amendment before fitting

Primary outcome everywhere is **fraction of joint ablation loss recovered**
by strict writes. Routing uses the same ablation. Head pass counts are
secondary. All sizes now get a census of individual zero ablations, including
unsampled heads and MLPs. Only the designated heads receive program tests.
MLP replacement is exploratory at 14M only. Choose the MLP with greatest
single zero-ablation CE on dev (lowest layer breaks ties), fit a pointwise
rule and report its held-out recovery. No lookup tables.

For a group decomposition run all heads zero (H), all MLPs zero (M),
and both zero (D), leaving shared attention output biases intact. Report
the raw losses, interaction D−H−M+T and two-group Shapley contributions
½[(H−T)+(D−M)] and ½[(M−T)+(D−H)] as shares of D−T. Individual losses
do not add. This allocation splits the interaction evenly by convention.

## Routing floor and residual interface

After 14M baselines and before any fit, add the user's routing requirement.
A routing pass must satisfy the original zero-lesion threshold **and**
R < U. Report the gain U−R with a paired interval, the uniform floor
(A−U)/(A−T) and recovery above uniform (U−R)/(U−T). A lower point loss
alone is not statistical evidence. Use the same gap guard for U−T.
The prior routing count is judged using this stricter rule.

The only neural input to rules.py is the entire incoming block residual
x[t,c], before either learned layer norm. It includes earlier layers and
the embedding. The strict rule outputs, for each coordinate c,

    a f(x[t])[c] + b sum_{j≤t} route[t,j] z[j,c]

where z = (x−mean_c x)/sqrt(var_c x + 1e−5), with population variance,
and f is x, z, sign(z) or z times the indicator |z|≥3. The MLP uses b=0.
No trainable normalization, learned projection or fitted direction.
Both gains are shared by all channels. Least squares uses inner products
during fitting only. Routing sees IDs and positions only, with no residual
access. The gray offset arm adds a fitted four-sparse constant vector.
The dense mean control is also learned and never counted. No fitted
projection arm is used.

## Strict input ablation and complexity before fitting

For all designated heads jointly, keep strict coefficients fixed. Begin at
zero, add current-residual access (collapse every pool to self), permit
position and history (replace IDs with unique non-newline IDs so content
rules take their fallback), finally restore true IDs. Report successive
changes divided by the same A−T, with paired intervals. Without any
residual, this strict family produces exactly zero, even given IDs and
positions. This order assigns interactions to later steps. It cannot
disentangle token information already encoded upstream.

Count numeric fitted constants in **active** branches of each exported rule:
one local gain, a pooled gain if used, one mixture fraction for a nontrivial
active pair, and for gray another four channel numbers and four offsets.
Count fitted categorical choices (active kernel names and local transform)
separately. Fixed thresholds, token syntax and architecture constants are
shared design choices. LOC is nonblank noncomment Python source in the
specialized function including its signature and excluding imports. Compare
recovery against both counts in the per-rule tables. These are descriptive
complexity measures, not a randomized budget sweep.

## Development-mean baseline

Added after the user observed the 14M and 70M zero and uniform results,
before any real program fit. On the 1,024 development inputs average
each head's full additive write over windows and positions, independently
by channel. Hold this vector fixed at all positions on test. For every
rule-scored site, designated set and all-head group report absolute losses
and (M−P)/(M−T), with M this development mean lesion. Use the same gap
guard and intervals. Include uniform, strict, routing, gray and the original
fit-mean control. Keep zero as the registered primary denominator. The
unsampled-head individual census is zero-only. A dense mean is a diagnostic,
never a readable rule. This tests sensitivity to baseline choice and does
not determine whether activations are in distribution.

## Primary baseline and matched comparison amendment

At user request after seeing the four designated zero/uniform baselines
and 14M joint development-mean loss, during the first 14M program run,
make **fraction of development-mean ablation loss recovered** primary:
(M−P)/(M−T). Keep zero recovery alongside. Apply the same omission,
weakness, pass and interval criteria using M. Routing must still beat
uniform. The input decomposition and total-benefit numerator now start at
M. Include group lesions using development means for all heads and all
MLPs in addition to the original zero accounting. Original predictions in
PREDICTIONS.md remain on their original zero scale. No trend interpretation
before reporting 31M and 70M uniform vs mean.

Do not connect all-head with sampled-head results. For a matched analysis
at all five sizes, flatten heads in layer-major order into 12 equal strata,
uniformly draw one layer then one of its heads within each stratum, seeded
71 + size. The two largest selections must equal the original samples exactly.
At small sizes this is one head in each half of each of six layers.
Use the same first 16 held-out windows for every point on this curve, and
show the all-head series separately through 70M. See matched_samples.json.
This additional comparison was requested **after** the 14M rule freeze.
The same deterministic lesion definitions and existing frozen coefficients
apply without any refitting or reranking. Compute the additional joint
baselines before scoring these interventions. This is a secondary design
change, not a pre-fit five-size preregistration.

## Cumulative composition amendment

Requested after the 14M joint result. This is a post hoc extension with
frozen programs. The main composition curve uses the same 12 stratified
heads and first 2,048 targets at every size. For each arm (strict full
writes primary, routing for comparison), rank by single dev loss gain
over the same head's development-mean lesion, descending, ties in layer/head
order. For each prefix k = 1…12, recompute the whole downstream network
replacing those k heads jointly. Its baseline replaces exactly those k
heads by their development means. Keep every other head intact.

Freeze the order and longest **uninterrupted** positive-gain dev prefix
before new test-prefix scoring. On test report that fixed prefix, plus
the descriptive number of consecutive wins from k = 1 up to the first
nonpositive test gain. Later recoveries do not reset the count. Do not
change order based on test. For routing require improvement over both
mean and uniform to count a win, also give the mean-only run. No 50%
cutoff for the cumulative question. Individual pass criteria are unchanged.

The fraction of head-attributable loss restored is (M_k − P_k)/(M_all − T)
where all means **all heads in the network**, on these same windows. Also
show same-prefix (M_k − P_k)/(M_k − T) and the zero comparison. At k=0
the contribution is zero, local recovery undefined. Window bootstraps keep
order fixed. For the descriptive stopping rule repeat stopping within each
resample, and report the interval for the fixed dev cutoff separately.
Neither procedure removes post hoc design or head-sampling uncertainty.

## Separate exploratory transfer study

After examining all original routing fits and primary joint outcomes,
the previous + recent mixture appeared exactly once at each size, with a
recent coefficient between .167 and .270. The 14M, 31M and 70M instances
passed routing. The two larger instances were outside the primary sample.
This motivates a separate check with a new lock, excluded from every
primary result, forecast error and scaling curve.

Use the next 16 disjoint rows of the original shuffled corpus (indices
88 through 103, SHA-256 in transfer.py). No new fitting or adjustment.
Freeze the five sites and one unchanged 75% previous-token, 25% geometric
recency rule. Test both routing alone and a complete write
0.01 z[t] − 0.005 pooled(z), a rounded version of the 31M/70M local and
pooled gains. The coefficients are informed by the original data and
count toward complexity. Use the original development means, zero and
uniform controls, paired window intervals and same thresholds. A
cross-size loss success requires the same rule passing at every size.
