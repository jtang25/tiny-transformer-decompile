# 410M forecast after 14M–160M

Written after commit 1f54c32 and before any 410M forward pass, including
profiling. Only the public artifact metadata, architecture and sampling
indices have been accessed. The earlier unconditional forecast is retained
in PREDICTIONS.md. This forecast uses the updated development-mean criterion.

For **cumulative composition**, predict 0 strict and 10 routing wins out
of 12 before the first miss. Predict that these restore **0.00% and 0.68%**
of all-head mean-ablation damage respectively. Carry over 160M, the closest
size and the only other model where 12 heads span fewer than a tenth of
all heads. I expect 0 strict and 0 routing individual passes under the
0.01-nat, 50%, beat-uniform (for routing) criterion, also carrying over 160M.

For **jointly replacing all 12**, use the median of the four smaller
matched 12-head results on the same 2,048 targets, rounded to 0.1 point.
The estimates vary widely, especially for routing. I would be surprised
if the cumulative strict share exceeded 5% or if strict joint recovery
were positive. I have little confidence in the routing point estimate.

| Joint arm | Predicted recovery vs dev mean | vs zero |
|---|---:|---:|
| Strict | −49.3% | 2.0% |
| Routing | 3.5% | 40.0% |
| Gray | −43.3% | |
| Uniform | −60.7% | |

Score signed errors as observed minus forecast, in percentage points or
heads. Use 3 percentage points as the tolerance for “within a few points.”
