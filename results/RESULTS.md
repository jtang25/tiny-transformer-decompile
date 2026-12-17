# Pythia results

**Fraction of all-head development-mean ablation loss recovered** in percent for cumulative composition. Brackets give paired 95% window bootstrap intervals. Other joint and local results use the corresponding designated or individual mean lesion. Values outside 0–100 are retained. A dash indicates an unstable or nonpositive denominator.

## Uniform routing across every head

| Size | Dev mean CE | Zero CE | Uniform CE | vs mean % | vs zero % |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 6.170 | 7.611 | 6.961 | -58.5 [-63.3, -54.1] | 23.3 [21.5, 25.1] |

Every head together, including those outside the 12-head samples.

## Main composition curve

![Cumulative recovery](composition.svg)

## Full writes

| Size | All-head gap | Test run | All-head share % | Local % | vs zero % | Dev k | Dev k share % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/prefixes.csv) | 1.340 [1.242, 1.442] | 1/12 | 0.86 [0.04, 2.82] | 4.3 | 0.2 | 1 | 0.86 [0.45, 1.40] |

All-head share = net gain over the same-prefix mean lesion divided by all-head mean damage. Local uses only same-prefix damage. Test run stops at the first miss, repeating that rule in bootstrap samples. Dev k is locked before test-prefix scoring. Size links give every prefix with intervals. Ordering is by single development gain. Routing also has to beat uniform.

## Routing only

| Size | All-head gap | Test run | All-head share % | Local % | vs zero % | Dev k | Dev k share % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/prefixes.csv) | 1.340 [1.242, 1.442] | 11/12 | 35.48 [30.80, 41.56] | 53.3 | 70.0 | 11 | 35.48 [30.80, 41.56] |

All-head share = net gain over the same-prefix mean lesion divided by all-head mean damage. Local uses only same-prefix damage. Test run stops at the first miss, repeating that rule in bootstrap samples. Dev k is locked before test-prefix scoring. Size links give every prefix with intervals. Ordering is by single development gain. Routing also has to beat uniform.

## Matched 12-head samples

| Size | Mean gap | Strict % | vs zero % | Routing % | vs zero % | Routing less strict (pp) | Above uniform % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 1.0058 [0.9015, 1.1510] | -45.6 [-55.4, -35.8] | 0.2 [-0.8, 1.0] | -89.8 [-109.1, -72.0] | -30.2 [-37.6, -22.6] | -44.2 [-56.9, -32.3] | 3.6 [0.6, 7.0] |

Common 2,048 targets. The two series have different joint lesions.

![Matched 12-head samples](curve.svg)

## All heads through 70M

| Size | Mean gap | Strict % | vs zero % | Routing % | vs zero % | Routing less strict (pp) | Above uniform % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 1.3399 [1.2420, 1.4424] | -113.3 [-122.2, -106.0] | -4.0 [-5.1, -2.9] | -53.5 [-60.6, -46.6] | 25.2 [21.9, 28.2] | 59.8 [52.2, 67.9] | 4.1 [2.0, 5.9] |

Common 2,048 targets. The two series have different joint lesions.

![All heads through 70M](all_heads.svg)

## Designated heads at each full text budget

| Size | Strict % | Constants / LOC | vs zero % | Routing % | Constants / LOC | vs zero % | Routing less strict (pp) | Targets |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -114.3 [-123.6, -106.9] | 66 / 350 | -3.8 [-4.2, -3.3] | -51.1 [-56.0, -46.8] | 24 / 315 | 26.9 [25.3, 28.6] | 63.2 [58.4, 68.8] | 8192 |

All heads through 70M. The 160M and 410M interventions replace 12 preselected heads, keeping the others intact. Complexity sums specialized functions across these heads without deduplication. See [per-rule results](rules.csv) for recovery, counts, discrete choices and intervals. Size links give individual lesions, including MLPs, per-arm CE, KL, agreement and outcome.

## Routing above uniform

| Size | Uniform vs mean % | Uniform vs zero % | Routing vs uniform % | U−R nats | R < U | Lower bound > 0 |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -58.5 [-63.3, -54.1] | 23.3 [21.5, 25.1] | 4.7 [3.7, 5.7] | 0.1006 [0.0786, 0.1254] | 22 | 20 |

The last two columns count individual sites. A lower loss than uniform is required for a routing pass.

## Raw joint losses and total benefit

| Size | Teacher | Dev mean | Zero | Strict | Uniform | Routing | Strict excess over teacher % | Restored share of total benefit % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 4.818 | 6.170 | 7.611 | 7.715 | 6.961 | 6.861 | 60.1 [57.0, 63.3] | -25.7 [-26.8, -24.8] |

Nats per target. Total benefit is log(50304) minus teacher loss. The numerator is joint development mean minus strict loss.

## Input ablations

| Size | Current residual only % | Add position/history (pp) | Add true IDs (pp) | Full % |
|---|---:|---:|---:|---:|
| [14M](14/components.csv) | -118.1 [-128.0, -110.5] | 3.7 [2.9, 4.6] | 0.1 [0.1, 0.1] | -114.3 [-123.6, -106.9] |

Signed increments at fixed gains. The current residual already carries upstream context. With the residual set to zero these rules write zero for every ID and position.

## Gray and dense controls

| Size | Gray % | Constants / LOC | vs zero % | Fit mean % | vs zero % | Gray CE | Fit mean CE |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -80.7 [-87.4, -75.4] | 258 / 446 | 12.5 [11.6, 13.4] | 1.2 [0.5, 1.9] | 52.2 [50.6, 54.0] | 7.261 | 6.153 |

Gray adds four fitted coordinate offsets per head. Mean stores a dense vector per head. Neither enters the strict count.

## One head at a time

| Size | Arm | Mean recovery % | Zero recovery % | Joint mean % | Joint zero % |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | strict | -38.8 [-43.1, -35.2] | 0.4 [0.2, 0.6] | -114.3 [-123.6, -106.9] | -3.8 [-4.2, -3.3] |
| [14M](14/components.csv) | route | 13.9 [7.9, 19.3] | 38.2 [35.0, 41.3] | -51.1 [-56.0, -46.8] | 26.9 [25.3, 28.6] |
| [14M](14/components.csv) | gray | -30.1 [-33.5, -27.1] | 6.6 [5.9, 7.4] | -80.7 [-87.4, -75.4] | 12.5 [11.6, 13.4] |

For the single-site diagnostic, first average the CE of separate interventions over the designated heads, then form the ratio. This describes one uniformly drawn head. Joint replaces the whole set in a single forward pass.

## Which types beat the development mean?

| Size | Dominant term | Tested | Strict | Routing | Gray |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | long_tail | 11 | 2 (0) | 9 (8) | 2 (0) |
| [14M](14/components.csv) | previous | 1 | 0 (0) | 1 (1) | 0 (0) |
| [14M](14/components.csv) | recent | 2 | 0 (0) | 2 (2) | 0 (0) |
| [14M](14/components.csv) | self | 1 | 0 (0) | 1 (1) | 0 (0) |
| [14M](14/components.csv) | uniform | 9 | 1 (1) | 0 (0) | 1 (1) |

Individual wins in CE. Parentheses give counts where the paired gain interval excludes zero. These are descriptive, without multiplicity correction. The ≥50% pass criterion below is stricter.

## Secondary head counts

| Size | Tested / total | Strong | Strict passes | Routing passes | Strict lower >50% | Routing lower >50% |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 24/24 | 19 | 0/24 (0.0%) | 9/24 (37.5%) | 0 | 6 |

Pass = individual development-mean gap ≥0.01 nat and ≥50% recovered, plus R < U for routing. The final columns require a pass and a recovery interval lying above 50%. No multiplicity correction.

## Complete group lesions with development means

| Size | All heads | All MLPs | Both | Interaction | Head share % | MLP share % |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 6.170 | 10.271 | 8.145 | -3.478 | -11.6 [-13.7, -9.6] | 111.6 [109.6, 113.7] |

Full census. Nats, then two-group Shapley shares of the combined loss increase, splitting the interaction evenly. Negative shares are possible. The shared output biases remain.

## Complete group lesions with zero

| Size | All heads | All MLPs | Both | Interaction | Head share % | MLP share % |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 7.611 | 11.429 | 11.857 | -2.365 | 22.9 [22.0, 23.7] | 77.1 [76.3, 78.0] |

Full census. Nats, then two-group Shapley shares of the combined loss increase, splitting the interaction evenly. Negative shares are possible. The shared output biases remain.

## Induction intervention

| Size | Site | Repeated pairs | Block continuation | Block match | Continuation on repeats | Difference on repeats |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 3.3 | 966 | 0.1187 [0.1012, 0.1366] | 0.0076 [0.0035, 0.0119] | 0.5200 [0.4398, 0.5966] | 0.4371 [0.3628, 0.5092] |

CE increases in nats. Select by excess induction attention on fit. Compare blocking the earlier continuation with blocking the matching token itself. Difference = continuation minus match. Repeats are defined using labels only at evaluation.

## Dominant routing term on fit traces

| Kernel | [14M](14/components.csv) |
|---|---:|
| self | 1 (0) |
| previous | 1 (0) |
| two_back | 0 (0) |
| first | 0 (0) |
| uniform | 9 (0) |
| recent | 2 (0) |
| long_tail | 11 (0) |
| duplicate | 0 (0) |
| induction | 0 (0) |
| newline | 0 (0) |
| after_newline | 0 (0) |

All heads, including those outside the replacement samples. Parentheses count unmixed rules. Trace matches alone do not establish a causal role.

## Readability

![Recovery by fitted constants](complexity.svg)

Dots include the selected MLP when its gap is strong. See [the evaluation definitions](../PYTHIA.md) for counts, intervals and interventions.
