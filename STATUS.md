# Complete on main

All five sizes measured, pushed and checked. No experiment is pending.
See [the short report](REPORT.md), [full tables](results/RESULTS.md),
[per-rule recovery and complexity](results/rules.csv) and
[chronological checkpoints](HISTORY.md). The original research brief is in
README. PYTHIA.md records amendments, including the development-mean
baseline, matched samples and cumulative stopping.

## Main result

Descriptive uninterrupted test prefixes in development order. Each
number is the percentage of **all-head development-mean loss** restored
by the last winning prefix, on 2,048 common test targets. The count in
parentheses is out of 12. The tables also show fixed dev cutoffs, paired
intervals, zero controls and separate all-head and matched comparisons.

| Model | Strict % (k) | Routing % (k) |
|---|---:|---:|
| 14M | 0.86 (1) | 35.48 (11) |
| 31M | 0.00 (0) | 10.06 (12) |
| 70M | 0.00 (0) | 45.82 (12) |
| 160M | 0.00 (0) | 0.68 (10) |
| 410M | 0.05 (11) | 0.73 (12) |

The 410M strict count interval spans 0–12. The fixed dev cutoff there
restored −0.06%. Individual main passes were 0/144 strict, 30/144 routing.
All 648 heads have routing fits and zero lesions. All 54 MLPs have zero
lesions. The dev-selected 14M MLP failed and the standalone predictor
missed the target. The fresh post hoc [transfer rule](transfer_rules.py)
recovered 87.4–98.0% for routing and lost to mean for full writes.
The pre-fit forecast was committed at 3775a23, the conditional one at
60f0522 before 410M inference. See the signed errors in the full tables.

## Reproduction and verification

* `./reproduce.sh` runs the suite, reading pinned downloads and writing
  new scores in work/. The original study ran all sizes in stages with
  Git freezes. A second complete five-size inference run was not attempted.
* `./reproduce.sh 14` passed from a fresh results directory with cached
  artifacts in 1,237 seconds. Per-window results and program exports checked.
* `./reproduce.sh --analysis` passed all ten tests and regenerated every
  table and figure, checking claims against saved losses in 18 seconds on
  the final cached run. This skips model inference.
* Each size has a [preflight](neox.py) record and gate files in results/.
  Exact HF eager agreement on a seeded batch was required at every size.
  The [410M census](results/410/census.log) took 3,809 seconds by itself.
  The hour goal was missed. Measured times vary.

For an interrupted replay, set RUN_DIR to the exact directory printed
by the script and rerun the same command with unchanged code. For future
research, keep this test set closed to further rule selection.
