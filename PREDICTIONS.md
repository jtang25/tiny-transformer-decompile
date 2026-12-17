# Expectations before fitting

The headline is the fraction of the designated **joint zero-ablation
loss recovered**, (A − P)/(A − T), in percent. Secondary counts use the
0.01-nat and 50% cutoffs in PYTHIA.md. The 14M baseline job is in progress.
No fitted rules or test intervention losses have been examined.

* **Size.** I expect strict joint recovery near zero, with no improvement
  from 14M to 410M. A rise of more than 15 percentage points, or strict
  recovery above 25% at any size, would surprise me. More capacity need
  not align the learned output basis with the input coordinates.
* **Routing.** I expect routing to beat strict writes by at least 25 points
  at three or more sizes. A nonpositive median gap would surprise me.
  Approximating positional attention should be easier than reconstructing
  a value-to-residual map. Joint interventions could also compound errors.
* **Persistence.** I expect first-position and previous-token rules each
  to be the dominant term in some head at every size in the all-head trace
  survey. Absence at two or more sizes for either would surprise me.
  A dominant term is a trace match, not proof of loss recovery.
* **410M prior.** For the locked 12-head sample I predict 5% strict and
  60% routing joint recovery, with 0/12 and 4/12 heads passing respectively.
  Errors over 20 points in recovery or three heads would surprise me.
  PREDICTION.md will separately record the forecast conditioned on smaller
  models before the first 410M forward pass.

Also expect MLPs to account for at least a third of the two-group loss
increase in most sizes and strict recovery below 20% for the dev-selected
14M MLP. These are directional expectations, not significance tests.
