# Pythia results

**Fraction of all-head development-mean ablation loss recovered** in percent for cumulative composition. Brackets give paired 95% window bootstrap intervals. Other joint and local results use the corresponding designated or individual mean lesion. Values outside 0–100 are retained. A dash indicates an unstable or nonpositive denominator.

## Uniform routing across every head

| Size | Dev mean CE | Zero CE | Uniform CE | vs mean % | vs zero % |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 6.170 | 7.611 | 6.961 | -58.5 [-63.3, -54.1] | 23.3 [21.5, 25.1] |
| [31M](31/components.csv) | 5.908 | 7.490 | 6.108 | -14.4 [-18.4, -10.3] | 46.5 [44.3, 48.6] |
| [70M](70/components.csv) | 5.438 | 8.645 | 5.969 | -46.4 [-54.4, -37.8] | 61.5 [59.7, 63.2] |
| [160M](160/components.csv) | 5.643 | 7.388 | 6.198 | -32.8 [-41.1, -24.1] | 34.6 [30.4, 38.5] |
| [410M](410/components.csv) | 5.755 | 7.079 | 6.728 | -43.8 [-50.1, -34.8] | 9.9 [6.4, 13.4] |

Every head together, including those outside the 12-head samples.

## Main composition curve

![Cumulative recovery](composition.svg)

## Full writes

| Size | All-head gap | Test run | All-head share % | Local % | vs zero % | Dev k | Dev k share % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/prefixes.csv) | 1.340 [1.242, 1.442] | 1/12 [1, 8] | 0.86 [0.04, 2.82] | 4.3 | 0.2 | 1 | 0.86 [0.45, 1.40] |
| [31M](31/prefixes.csv) | 1.376 [1.264, 1.521] | 0/12 [0, 2] | 0.00 [0.00, 0.89] | — | — | 3 | -2.49 [-4.18, -0.79] |
| [70M](70/prefixes.csv) | 1.134 [0.979, 1.335] | 0/12 [0, 0] | 0.00 [0.00, 0.00] | — | — | 0 | 0.00 [0.00, 0.00] |
| [160M](160/prefixes.csv) | 1.690 [1.508, 1.928] | 0/12 [0, 7] | 0.00 [0.00, 0.17] | — | — | 5 | -0.02 [-0.30, 0.22] |
| [410M](410/prefixes.csv) | 2.222 [2.033, 2.488] | 11/12 [0, 12] | 0.05 [0.00, 0.46] | 3.1 | -0.2 | 12 | -0.06 [-0.56, 0.46] |

All-head share = net gain over the same-prefix mean lesion divided by all-head mean damage. Local uses only same-prefix damage. Test run stops at the first miss. Count intervals repeat that rule in bootstrap samples. Dev k is locked before test-prefix scoring. Size links give every prefix with intervals. Ordering is by single development gain. Routing also has to beat uniform.

## Routing only

| Size | All-head gap | Test run | All-head share % | Local % | vs zero % | Dev k | Dev k share % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/prefixes.csv) | 1.340 [1.242, 1.442] | 11/12 [11, 11] | 35.48 [30.80, 41.56] | 53.3 | 70.0 | 11 | 35.48 [30.80, 41.56] |
| [31M](31/prefixes.csv) | 1.376 [1.264, 1.521] | 12/12 [12, 12] | 10.06 [7.10, 12.89] | 32.5 | 67.5 | 12 | 10.06 [7.10, 12.89] |
| [70M](70/prefixes.csv) | 1.134 [0.979, 1.335] | 12/12 [12, 12] | 45.82 [32.63, 59.50] | 70.6 | 81.0 | 12 | 45.82 [32.98, 59.56] |
| [160M](160/prefixes.csv) | 1.690 [1.508, 1.928] | 10/12 [0, 11] | 0.68 [0.00, 1.61] | 12.2 | 36.0 | 10 | 0.68 [-0.41, 1.88] |
| [410M](410/prefixes.csv) | 2.222 [2.033, 2.488] | 12/12 [12, 12] | 0.73 [0.12, 1.47] | 38.4 | 40.9 | 12 | 0.73 [0.10, 1.47] |

All-head share = net gain over the same-prefix mean lesion divided by all-head mean damage. Local uses only same-prefix damage. Test run stops at the first miss. Count intervals repeat that rule in bootstrap samples. Dev k is locked before test-prefix scoring. Size links give every prefix with intervals. Ordering is by single development gain. Routing also has to beat uniform.

## Matched 12-head samples

| Size | Mean gap | Strict % | vs zero % | Routing % | vs zero % | Routing less strict (pp) | Above uniform % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 1.0058 [0.9015, 1.1510] | -45.6 [-55.4, -35.8] | 0.2 [-0.8, 1.0] | -89.8 [-109.1, -72.0] | -30.2 [-37.6, -22.6] | -44.2 [-56.9, -32.3] | 3.6 [0.6, 7.0] |
| [31M](31/components.csv) | 0.4257 [0.3650, 0.4985] | -101.3 [-119.5, -86.2] | 3.0 [1.6, 4.2] | 32.5 [24.7, 39.2] | 67.5 [63.9, 71.1] | 133.9 [118.0, 150.4] | 45.9 [42.4, 49.5] |
| [70M](70/components.csv) | 0.7359 [0.5747, 0.8833] | -53.1 [-71.9, -41.0] | 0.9 [-0.0, 1.9] | 70.6 [64.5, 76.1] | 81.0 [76.6, 84.7] | 123.7 [110.5, 141.8] | 57.6 [51.0, 63.9] |
| [160M](160/components.csv) | 0.0967 [0.0576, 0.1395] | -37.7 [-68.3, -20.3] | 4.0 [2.1, 7.3] | -25.5 [-63.6, -0.4] | 12.6 [-4.8, 30.8] | 12.3 [-14.2, 42.7] | 41.3 [34.9, 49.0] |
| [410M](410/components.csv) | 0.0425 [0.0272, 0.0582] | -2.9 [-35.9, 23.9] | 1.3 [-1.8, 6.0] | 38.4 [5.8, 69.5] | 40.9 [11.0, 71.3] | 41.3 [8.3, 78.4] | 76.2 [66.7, 88.2] |

Common 2,048 targets. The two series have different joint lesions.

![Matched 12-head samples](curve.svg)

## All heads through 70M

| Size | Mean gap | Strict % | vs zero % | Routing % | vs zero % | Routing less strict (pp) | Above uniform % |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 1.3399 [1.2420, 1.4424] | -113.3 [-122.2, -106.0] | -4.0 [-5.1, -2.9] | -53.5 [-60.6, -46.6] | 25.2 [21.9, 28.2] | 59.8 [52.2, 67.9] | 4.1 [2.0, 5.9] |
| [31M](31/components.csv) | 1.3763 [1.2641, 1.5214] | -129.7 [-144.9, -114.5] | -6.1 [-7.1, -5.0] | 28.1 [23.9, 32.7] | 66.8 [65.7, 67.7] | 157.8 [146.4, 169.3] | 36.8 [34.4, 39.0] |
| [70M](70/components.csv) | 1.1336 [0.9793, 1.3353] | -369.8 [-434.5, -308.4] | -22.3 [-23.4, -21.4] | 10.6 [2.7, 18.5] | 76.7 [74.7, 78.8] | 380.5 [325.4, 439.0] | 38.5 [35.3, 41.5] |

Common 2,048 targets. The two series have different joint lesions.

![All heads through 70M](all_heads.svg)

## Designated heads at each full text budget

| Size | Strict % | Constants / LOC | vs zero % | Routing % | Constants / LOC | vs zero % | Routing less strict (pp) | Targets |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -114.3 [-123.6, -106.9] | 66 / 350 | -3.8 [-4.2, -3.3] | -51.1 [-56.0, -46.8] | 24 / 315 | 26.9 [25.3, 28.6] | 63.2 [58.4, 68.8] | 8192 |
| [31M](31/components.csv) | -127.0 [-139.0, -114.7] | 136 / 725 | -6.2 [-7.0, -5.4] | 30.1 [26.2, 33.9] | 48 / 630 | 67.3 [66.0, 68.7] | 157.1 [147.1, 167.1] | 4096 |
| [70M](70/components.csv) | -364.2 [-402.2, -325.7] | 134 / 719 | -22.1 [-22.9, -21.3] | 11.5 [6.1, 16.9] | 48 / 637 | 76.7 [75.6, 77.9] | 375.7 [341.6, 408.7] | 4096 |
| [160M](160/components.csv) | -37.7 [-68.3, -20.3] | 32 / 168 | 4.0 [2.1, 7.3] | -25.5 [-63.6, -0.4] | 12 / 154 | 12.6 [-4.8, 30.8] | 12.3 [-14.2, 42.7] | 2048 |
| [410M](410/components.csv) | -2.9 [-35.9, 23.9] | 32 / 160 | 1.3 [-1.8, 6.0] | 38.4 [5.8, 69.5] | 12 / 150 | 40.9 [11.0, 71.3] | 41.3 [8.3, 78.4] | 2048 |

All heads through 70M. The 160M and 410M interventions replace 12 preselected heads, keeping the others intact. Complexity sums specialized functions across these heads without deduplication. See [per-rule results](rules.csv) for recovery, counts, discrete choices and intervals. Size links give individual lesions, including MLPs, per-arm CE, KL, agreement and outcome.

## Routing above uniform

| Size | Uniform vs mean % | Uniform vs zero % | Routing vs uniform % | U−R nats | R < U | Lower bound > 0 |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -58.5 [-63.3, -54.1] | 23.3 [21.5, 25.1] | 4.7 [3.7, 5.7] | 0.1006 [0.0786, 0.1254] | 22 | 20 |
| [31M](31/components.csv) | -14.4 [-18.4, -10.3] | 46.5 [44.3, 48.6] | 38.9 [37.0, 40.7] | 0.6186 [0.5732, 0.6766] | 42 | 35 |
| [70M](70/components.csv) | -46.4 [-54.4, -37.8] | 61.5 [59.7, 63.2] | 39.5 [37.6, 41.6] | 0.6621 [0.6145, 0.7159] | 39 | 31 |
| [160M](160/components.csv) | -113.9 [-184.1, -72.4] | -49.0 [-73.6, -28.1] | 41.3 [34.9, 49.0] | 0.0855 [0.0669, 0.1030] | 8 | 4 |
| [410M](410/components.csv) | -159.1 [-263.1, -103.1] | -148.6 [-251.6, -88.7] | 76.2 [66.7, 88.2] | 0.0840 [0.0651, 0.1020] | 10 | 4 |

The last two columns count individual sites. A lower loss than uniform is required for a routing pass.

## Raw joint losses and total benefit

| Size | Teacher | Dev mean | Zero | Strict | Uniform | Routing | Strict excess over teacher % | Restored share of total benefit % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 4.818 | 6.170 | 7.611 | 7.715 | 6.961 | 6.861 | 60.1 [57.0, 63.3] | -25.7 [-26.8, -24.8] |
| [31M](31/components.csv) | 4.516 | 5.908 | 7.490 | 7.675 | 6.108 | 5.489 | 70.0 [65.4, 74.9] | -28.0 [-29.6, -26.3] |
| [70M](70/components.csv) | 4.294 | 5.438 | 8.645 | 9.605 | 5.969 | 5.307 | 123.7 [117.3, 130.4] | -63.8 [-66.9, -60.7] |
| [160M](160/components.csv) | 3.954 | 4.050 | 4.092 | 4.087 | 4.160 | 4.075 | 3.4 [2.4, 4.4] | -0.5 [-0.7, -0.4] |
| [410M](410/components.csv) | 3.533 | 3.575 | 3.577 | 3.576 | 3.643 | 3.559 | 1.2 [0.8, 1.7] | -0.0 [-0.2, 0.1] |

Nats per target. Total benefit is log(50304) minus teacher loss. The numerator is joint development mean minus strict loss.

## Input ablations

| Size | Current residual only % | Add position/history (pp) | Add true IDs (pp) | Full % |
|---|---:|---:|---:|---:|
| [14M](14/components.csv) | -118.1 [-128.0, -110.5] | 3.7 [2.9, 4.6] | 0.1 [0.1, 0.1] | -114.3 [-123.6, -106.9] |
| [31M](31/components.csv) | -123.5 [-135.5, -111.1] | -3.4 [-4.5, -2.3] | -0.1 [-0.2, 0.1] | -127.0 [-139.0, -114.7] |
| [70M](70/components.csv) | -545.3 [-603.3, -485.2] | 183.6 [162.4, 206.1] | -2.5 [-4.4, -0.7] | -364.2 [-402.2, -325.7] |
| [160M](160/components.csv) | -36.2 [-65.9, -19.1] | -1.4 [-4.9, 1.4] | -0.1 [-0.8, 0.8] | -37.7 [-68.3, -20.3] |
| [410M](410/components.csv) | -2.4 [-33.6, 23.9] | -1.8 [-5.7, 0.3] | 1.3 [0.5, 2.9] | -2.9 [-35.9, 23.9] |

Signed increments at fixed gains. The current residual already carries upstream context. With the residual set to zero these rules write zero for every ID and position.

## Gray and dense controls

| Size | Gray % | Constants / LOC | vs zero % | Fit mean % | vs zero % | Gray CE | Fit mean CE |
|---|---:|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | -80.7 [-87.4, -75.4] | 258 / 446 | 12.5 [11.6, 13.4] | 1.2 [0.5, 1.9] | 52.2 [50.6, 54.0] | 7.261 | 6.153 |
| [31M](31/components.csv) | -105.7 [-116.3, -95.5] | 520 / 917 | 3.7 [2.2, 5.1] | 1.4 [0.4, 2.1] | 53.8 [51.4, 56.0] | 7.380 | 5.889 |
| [70M](70/components.csv) | -318.2 [-350.6, -285.4] | 518 / 911 | -10.0 [-10.8, -9.1] | -0.0 [-1.3, 1.1] | 73.7 [71.6, 75.5] | 9.079 | 5.439 |
| [160M](160/components.csv) | -36.1 [-64.9, -19.3] | 128 / 216 | 5.2 [2.4, 9.5] | -1.0 [-5.1, 2.4] | 29.6 [18.1, 44.5] | 4.085 | 4.051 |
| [410M](410/components.csv) | -1.1 [-32.2, 25.8] | 128 / 208 | 3.0 [-0.8, 9.1] | -3.3 [-7.1, 0.7] | 0.9 [-31.3, 26.1] | 3.576 | 3.577 |

Gray adds four fitted coordinate offsets per head. Mean stores a dense vector per head. Neither enters the strict count.

## One head at a time

| Size | Arm | Mean recovery % | Zero recovery % | Joint mean % | Joint zero % |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | strict | -38.8 [-43.1, -35.2] | 0.4 [0.2, 0.6] | -114.3 [-123.6, -106.9] | -3.8 [-4.2, -3.3] |
| [14M](14/components.csv) | route | 13.9 [7.9, 19.3] | 38.2 [35.0, 41.3] | -51.1 [-56.0, -46.8] | 26.9 [25.3, 28.6] |
| [14M](14/components.csv) | gray | -30.1 [-33.5, -27.1] | 6.6 [5.9, 7.4] | -80.7 [-87.4, -75.4] | 12.5 [11.6, 13.4] |
| [31M](31/components.csv) | strict | -66.3 [-74.6, -58.4] | -1.0 [-1.4, -0.6] | -127.0 [-139.0, -114.7] | -6.2 [-7.0, -5.4] |
| [31M](31/components.csv) | route | 22.9 [14.2, 30.9] | 53.2 [49.3, 56.7] | 30.1 [26.2, 33.9] | 67.3 [66.0, 68.7] |
| [31M](31/components.csv) | gray | -59.3 [-66.8, -52.0] | 3.2 [2.5, 4.1] | -105.7 [-116.3, -95.5] | 3.7 [2.2, 5.1] |
| [70M](70/components.csv) | strict | -81.2 [-96.9, -68.5] | 0.1 [-0.5, 0.7] | -364.2 [-402.2, -325.7] | -22.1 [-22.9, -21.3] |
| [70M](70/components.csv) | route | 36.9 [30.6, 42.8] | 65.2 [62.1, 68.4] | 11.5 [6.1, 16.9] | 76.7 [75.6, 77.9] |
| [70M](70/components.csv) | gray | -72.0 [-86.0, -60.2] | 5.2 [4.2, 6.1] | -318.2 [-350.6, -285.4] | -10.0 [-10.8, -9.1] |
| [160M](160/components.csv) | strict | -72.7 [-206.2, -37.2] | 3.4 [1.2, 7.1] | -37.7 [-68.3, -20.3] | 4.0 [2.1, 7.3] |
| [160M](160/components.csv) | route | -24.4 [-111.8, 13.6] | 30.4 [8.9, 58.2] | -25.5 [-63.6, -0.4] | 12.6 [-4.8, 30.8] |
| [160M](160/components.csv) | gray | -71.2 [-200.9, -36.8] | 4.2 [0.7, 9.0] | -36.1 [-64.9, -19.3] | 5.2 [2.4, 9.5] |
| [410M](410/components.csv) | strict | 12.6 [-15.8, 40.7] | 0.8 [-3.3, 6.3] | -2.9 [-35.9, 23.9] | 1.3 [-1.8, 6.0] |
| [410M](410/components.csv) | route | 40.3 [7.8, 73.4] | 32.3 [-4.8, 69.1] | 38.4 [5.8, 69.5] | 40.9 [11.0, 71.3] |
| [410M](410/components.csv) | gray | 14.3 [-12.0, 41.6] | 2.8 [-1.9, 9.7] | -1.1 [-32.2, 25.8] | 3.0 [-0.8, 9.1] |

For the single-site diagnostic, first average the CE of separate interventions over the designated heads, then form the ratio. This describes one uniformly drawn head. Joint replaces the whole set in a single forward pass.

## Which types beat the development mean?

| Size | Dominant term | Tested | Strict | Routing | Gray |
|---|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | long_tail | 11 | 2 (0) | 9 (8) | 2 (0) |
| [14M](14/components.csv) | previous | 1 | 0 (0) | 1 (1) | 0 (0) |
| [14M](14/components.csv) | recent | 2 | 0 (0) | 2 (2) | 0 (0) |
| [14M](14/components.csv) | self | 1 | 0 (0) | 1 (1) | 0 (0) |
| [14M](14/components.csv) | uniform | 9 | 1 (1) | 0 (0) | 1 (1) |
| [31M](31/components.csv) | long_tail | 19 | 3 (0) | 9 (6) | 1 (0) |
| [31M](31/components.csv) | newline | 3 | 1 (0) | 1 (1) | 0 (0) |
| [31M](31/components.csv) | previous | 1 | 0 (0) | 1 (1) | 0 (0) |
| [31M](31/components.csv) | recent | 6 | 0 (0) | 6 (6) | 0 (0) |
| [31M](31/components.csv) | self | 1 | 0 (0) | 1 (1) | 1 (0) |
| [31M](31/components.csv) | uniform | 18 | 3 (0) | 9 (5) | 4 (0) |
| [70M](70/components.csv) | long_tail | 21 | 2 (0) | 13 (9) | 2 (0) |
| [70M](70/components.csv) | newline | 9 | 0 (0) | 0 (0) | 0 (0) |
| [70M](70/components.csv) | previous | 1 | 0 (0) | 1 (1) | 0 (0) |
| [70M](70/components.csv) | recent | 2 | 0 (0) | 1 (0) | 0 (0) |
| [70M](70/components.csv) | uniform | 15 | 1 (0) | 3 (2) | 0 (0) |
| [160M](160/components.csv) | long_tail | 6 | 1 (0) | 3 (1) | 1 (0) |
| [160M](160/components.csv) | newline | 4 | 0 (0) | 1 (0) | 0 (0) |
| [160M](160/components.csv) | uniform | 2 | 0 (0) | 0 (0) | 0 (0) |
| [410M](410/components.csv) | first | 1 | 1 (0) | 0 (0) | 1 (0) |
| [410M](410/components.csv) | long_tail | 3 | 1 (0) | 2 (0) | 0 (0) |
| [410M](410/components.csv) | newline | 5 | 1 (0) | 2 (1) | 1 (0) |
| [410M](410/components.csv) | previous | 1 | 0 (0) | 1 (0) | 0 (0) |
| [410M](410/components.csv) | uniform | 2 | 1 (1) | 1 (0) | 1 (1) |

Individual wins in CE. Parentheses give counts where the paired gain interval excludes zero. These are descriptive, without multiplicity correction. The ≥50% pass criterion below is stricter.

## Secondary head counts

| Size | Tested / total | Strong | Strict passes | Routing passes | Strict lower >50% | Routing lower >50% |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 24/24 | 19 | 0/24 (0.0%) | 9/24 (37.5%) | 0 | 6 |
| [31M](31/components.csv) | 48/48 | 30 | 0/48 (0.0%) | 14/48 (29.2%) | 0 | 8 |
| [70M](70/components.csv) | 48/48 | 20 | 0/48 (0.0%) | 6/48 (12.5%) | 0 | 5 |
| [160M](160/components.csv) | 12/144 | 3 | 0/12 (0.0%) | 0/12 (0.0%) | 0 | 0 |
| [410M](410/components.csv) | 12/384 | 1 | 0/12 (0.0%) | 1/12 (8.3%) | 0 | 1 |

Pass = individual development-mean gap ≥0.01 nat and ≥50% recovered, plus R < U for routing. The final columns require a pass and a recovery interval lying above 50%. No multiplicity correction.

## Complete group lesions with development means

| Size | All heads | All MLPs | Both | Interaction | Head share % | MLP share % |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 6.170 | 10.271 | 8.145 | -3.478 | -11.6 [-13.7, -9.6] | 111.6 [109.6, 113.7] |
| [31M](31/components.csv) | 5.908 | 8.450 | 7.537 | -2.305 | 7.9 [6.5, 9.5] | 92.1 [90.5, 93.5] |
| [70M](70/components.csv) | 5.438 | 7.788 | 7.315 | -1.617 | 11.1 [9.7, 12.5] | 88.9 [87.5, 90.3] |
| [160M](160/components.csv) | 5.643 | 8.302 | 7.999 | -1.993 | 17.1 [15.8, 18.4] | 82.9 [81.6, 84.2] |
| [410M](410/components.csv) | 5.755 | 14.736 | 8.751 | -8.207 | -36.0 [-42.3, -29.6] | 136.0 [129.6, 142.3] |

Full census. Nats, then two-group Shapley shares of the combined loss increase, splitting the interaction evenly. Negative shares are possible. The shared output biases remain.

## Complete group lesions with zero

| Size | All heads | All MLPs | Both | Interaction | Head share % | MLP share % |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 7.611 | 11.429 | 11.857 | -2.365 | 22.9 [22.0, 23.7] | 77.1 [76.3, 78.0] |
| [31M](31/components.csv) | 7.490 | 10.946 | 11.662 | -2.258 | 25.8 [24.9, 26.8] | 74.2 [73.2, 75.1] |
| [70M](70/components.csv) | 8.645 | 16.359 | 18.255 | -2.455 | 22.4 [20.8, 23.8] | 77.6 [76.2, 79.2] |
| [160M](160/components.csv) | 7.388 | 22.421 | 28.851 | 2.996 | 19.8 [18.2, 21.3] | 80.2 [78.7, 81.8] |
| [410M](410/components.csv) | 7.079 | 13.147 | 13.817 | -2.876 | 20.5 [18.4, 22.6] | 79.5 [77.4, 81.6] |

Full census. Nats, then two-group Shapley shares of the combined loss increase, splitting the interaction evenly. Negative shares are possible. The shared output biases remain.

## 14M exploratory controls

| Selected site | Mean CE | Zero CE | Strict % | vs zero % | Gray % |
|---|---:|---:|---:|---:|---:|
| 0.mlp | 7.807 | 9.029 | -42.1 [-45.9, -38.9] | -0.8 [-1.0, -0.7] | -14.3 [-16.5, -12.4] |

Highest zero-lesion CE on development text. Strict uses a pointwise rule. The weight-free prefix predictor scored 7.489 [7.360, 7.623] nats, 55.4 [53.4, 57.6]% above the teacher and recovered 55.5 [54.1, 56.9]% of the uniform-logits gap. This is a behavioral control.

## Induction intervention

| Size | Site | Repeated pairs | Block continuation | Block match | Continuation on repeats | Difference on repeats |
|---|---:|---:|---:|---:|---:|---:|
| [14M](14/components.csv) | 3.3 | 966 | 0.1187 [0.1012, 0.1366] | 0.0076 [0.0035, 0.0119] | 0.5200 [0.4398, 0.5966] | 0.4371 [0.3628, 0.5092] |
| [31M](31/components.csv) | 4.7 | 445 | 0.0249 [0.0184, 0.0314] | 0.0011 [-0.0013, 0.0035] | 0.1569 [0.1279, 0.1901] | 0.1076 [0.0803, 0.1384] |
| [70M](70/components.csv) | 3.6 | 445 | 0.0004 [-0.0028, 0.0037] | -0.0006 [-0.0022, 0.0011] | 0.0544 [0.0408, 0.0673] | 0.0380 [0.0233, 0.0530] |
| [160M](160/components.csv) | 10.10 | 198 | -0.0010 [-0.0023, 0.0001] | 0.0000 [-0.0003, 0.0004] | -0.0018 [-0.0095, 0.0048] | -0.0020 [-0.0095, 0.0046] |
| [410M](410/components.csv) | 8.6 | 198 | 0.0001 [-0.0019, 0.0019] | -0.0001 [-0.0018, 0.0015] | 0.0034 [-0.0028, 0.0103] | 0.0020 [-0.0094, 0.0147] |

CE increases in nats. Select by excess induction attention on fit. Compare blocking the earlier continuation with blocking the matching token itself. Difference = continuation minus match. Repeats are defined using labels only at evaluation.

## Dominant routing term on fit traces

| Kernel | [14M](14/components.csv) | [31M](31/components.csv) | [70M](70/components.csv) | [160M](160/components.csv) | [410M](410/components.csv) |
|---|---:|---:|---:|---:|---:|
| self | 1 (0) | 1 (0) | 0 (0) | 4 (0) | 2 (0) |
| previous | 1 (0) | 1 (0) | 1 (0) | 2 (0) | 2 (0) |
| two_back | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| first | 0 (0) | 0 (0) | 0 (0) | 2 (0) | 46 (0) |
| uniform | 9 (0) | 18 (0) | 15 (0) | 42 (0) | 119 (0) |
| recent | 2 (0) | 6 (0) | 2 (0) | 2 (0) | 5 (0) |
| long_tail | 11 (0) | 19 (0) | 21 (0) | 35 (0) | 78 (0) |
| duplicate | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| induction | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |
| newline | 0 (0) | 3 (0) | 9 (0) | 57 (0) | 132 (0) |
| after_newline | 0 (0) | 0 (0) | 0 (0) | 0 (0) | 0 (0) |

All heads, including those outside the replacement samples. Parentheses count unmixed rules. Trace matches alone do not establish a causal role.

## Exploratory transfer on 2,048 fresh targets

| Size | Site | Mean gap | Strict % | Constants / LOC | vs zero % | Routing % | Constants / LOC | vs zero % | U−R nats |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 14M | 2.2 | 0.324 [0.267, 0.384] | -15.1 [-22.5, -9.4] | 3 / 15 | -12.3 [-19.3, -6.9] | 96.2 [94.0, 98.4] | 1 / 12 | 96.3 [94.1, 98.5] | 0.2999 [0.2459, 0.3564] |
| 31M | 3.0 | 0.229 [0.162, 0.300] | -6.1 [-9.3, -3.8] | 3 / 15 | -3.5 [-5.1, -2.3] | 98.0 [95.8, 100.1] | 1 / 12 | 98.1 [95.9, 100.1] | 0.2082 [0.1481, 0.2718] |
| 70M | 2.1 | 0.145 [0.104, 0.189] | -3.8 [-5.3, -2.2] | 3 / 15 | -2.7 [-5.0, -1.3] | 93.6 [89.0, 97.3] | 1 / 12 | 93.7 [89.1, 97.3] | 0.1252 [0.0894, 0.1657] |
| 160M | 3.2 | 0.085 [0.066, 0.106] | -7.4 [-11.8, -3.6] | 3 / 15 | 1.2 [-0.1, 2.7] | 87.4 [80.9, 93.2] | 1 / 12 | 88.4 [82.5, 93.7] | 0.0690 [0.0523, 0.0869] |
| 410M | 5.2 | 0.024 [0.010, 0.039] | -13.0 [-33.0, -3.7] | 3 / 15 | -1.0 [-4.3, 1.5] | 95.1 [81.3, 106.3] | 1 / 12 | 95.7 [84.9, 105.9] | 0.0244 [0.0106, 0.0391] |

Same 75% previous, 25% geometric recency mixture at every size. The full write uses 0.01 times the local normalized residual minus 0.005 times its routed average. Chosen after the main results, evaluated on new windows and excluded from the main samples. See transfer.json for raw losses.

## 410M prediction errors

| Measure | Forecast | Measured | Signed error |
|---|---:|---:|---:|
| Strict consecutive heads | 0 | 11 | +11 |
| Strict cumulative share % | 0.0 | 0.05 | +0.05 |
| Strict individual passes | 0 | 0 | +0 |
| Routing consecutive heads | 10 | 12 | +2 |
| Routing cumulative share % | 0.68 | 0.73 | +0.05 |
| Routing individual passes | 0 | 1 | +1 |
| strict vs mean % | -49.3 | -2.91 | +46.39 |
| routing vs mean % | 3.5 | 38.37 | +34.87 |
| gray vs mean % | -43.3 | -1.08 | +42.22 |
| uniform recovery vs mean % | -60.7 | -159.14 | -98.44 |
| strict vs zero % | 2.0 | 1.26 | -0.74 |
| routing vs zero % | 40.0 | 40.87 | +0.87 |
| Pre-fit strict vs zero % | 5 | 1.26 | -3.74 |
| Pre-fit strict passes vs zero | 0 | 0 | +0 |
| Pre-fit route vs zero % | 60 | 40.87 | -19.13 |
| Pre-fit route passes vs zero | 4 | 1 | -3 |

Errors are measured minus forecast in points or heads. The last four rows use the [pre-fit predictions](../PREDICTIONS.md) and zero baseline. Other rows use the [conditional forecast](../PREDICTION.md). Individual routing passes also require beating uniform.

## Readability

![Recovery by fitted constants](complexity.svg)

Dots include the selected MLP when its gap is strong. See [the evaluation definitions](../PYTHIA.md) for counts, intervals and interventions.
