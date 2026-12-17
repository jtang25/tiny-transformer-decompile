# Checkpoint history

Historical entries in chronological order. [Current status](STATUS.md).

Main, README current brief, PRIOR.md read. PYTHIA.md supersedes toy plan.
Python 3.12, `python -m pip install -r requirements.txt`. work/ disposable.
Check with `python inputs.py | diff - pythia_splits.json`.

Revised BEFORE fitting or held-out scoring per user. 128-token contexts,
2048 fit, 1024 dev. Test 8192/4096/4096/2048/2048 targets across sizes.
24/48/48/12/12 designated heads. Even first 16 test windows have 198
repeated bigrams, 136 with prior occurrence ≥32 back, 70 repeated trigrams.
Added causal intervention plan and common-window sensitivity to PYTHIA.md.
Longer contexts fit memory. Exact HF eager parity required. Per 2 × 128
preflight seconds / peak MiB so far, 14M 0.5938/468, 31M 0.3184/550,
70M 0.7651/706, 160M 1.1077/1164. All zero max error. No 410M runs.
Timing varies substantially. Under an hour now unlikely.

Next run the baselines for 14–160M, save before fitting at each size.
Every scoring invocation must run neox.preflight first. Freeze programs
before testing and commit a written forecast before any 410M inference.

## Baseline job

experiment.py now gates every invocation on an exact comparison and
checkpoints each arm. Currently running the four smaller baselines,
14M first. No fit. To resume on a new machine run
`for m in 14 70 31 160; do python experiment.py "$m" baseline || break; done`
(skip completed outputs). The first few 14M arms ran before a readout buffer
reuse optimization. The gate checks that both paths match exactly.
Next commit each results/<size>/baseline.json, then fit using only fit
and dev. Do not inspect intervention rankings for program design.

## Expectations frozen before fit

PREDICTIONS.md records prior expectations. Headline is joint fraction
of ablation loss recovered. User added a complete individual zero census,
two-group loss accounting and one exploratory dev-selected 14M MLP.
14M baseline running, no fitted scores. Next implement the supplemental
census and run it before each fit. Preserve the 12-head program samples.
PREDICTION.md is still due after smaller sizes and before 410M.

## Replacement language

rules.py, programs.py and standalone.py freeze one family before fitting.
Causal, normalization, induction and lesion tests pass via `python -m unittest
test_rules`. Strict uses scalar combinations of residual directions. Gray
adds four channel offsets. Standalone uses a rank prior and online prefix
counts, a behavioral comparator only. Supplemental census implemented.
Next finish baselines and run `python experiment.py 14 census`, then
`python experiment.py 14 fit` and push programs before test. No scores
used to select rules. Repeat the stages for each other size, with forecast
before 410M.

## 14M designated baselines complete

On 8192 targets, teacher 4.817861 nats, all 24 heads zero 7.610637,
uniform routes 6.961228. Designated baselines progressing on 70M then
31M and 160M. Next supplemental 14M census, then fit and commit.

## Reporting and uniform floor

User tightened routing before fitting. A passing routing replacement must
also beat uniform. report.py now computes both denominators, paired intervals
and per-site tables. PYTHIA.md spells out every residual access. 14M uniform
recovers 23.25% of zero gap. 70M baseline still running. Next complete the
baseline queue, then census, fit, freeze, test, and run `python report.py 14`.

## Input and readability checks

Before any fit, added two strict joint controls (self-only residual reads,
then history with content matches disabled), explicit gain-free normalization
and a parameter-access test. export.py emits specialized readable functions
and checks exact equivalence on example inputs. report.py includes numeric
constant, discrete choice and LOC counts. Five tests pass. No change to
the frozen 14M baseline. Next finish 70M, 31M and 160M designated baselines,
then census/fit/test for each. Add the complexity plot and verify reports.

## Reproduction harness

Use `./reproduce.sh 14` (or a list of sizes) for a separate replay. Full
suite still awaits the conditional forecast before 410M. Seven tests
passed, including synthetic end-to-end lesion arithmetic, cached vs full
downstream recomputation, reports and valid SVG. No real program fits yet.
70M is finishing designated baselines. 31M and 160M run next, then the
smaller-model census/fit/test stages. For a new session follow the newest
entry below. Use `python tables.py 14` after a completed report, adding
sizes as they finish. Keep each first-time fit committed before its test.

## Freeze 70M designated baselines

Teacher 4.294117, joint zero 8.645344, uniform routing 5.968667 nats.
Exact HF gate passed on 2 × 128.

Next finish the running 31M baseline.

## Freeze 31M designated baselines

Teacher 4.516012, joint zero 7.489896, uniform routing 6.107714 nats.
Exact HF gate passed on 2 × 128.

Next finish the running 160M baseline.

## Development-mean amendment

Before any real rule fit, added the requested mean baseline on dev, distinct
from the fit-set mean diagnostic. All rule-scored sites, designated joint
and all-head joint get mean lesions. All sizes report uniform against zero
and dev mean. Every rule also has both denominators. Seven tests passed.
31M designated baseline committed. 160M in progress. Next run the updated
census stage starting with 14M, freeze on main, then fit/test as above.

## Freeze 160M designated baselines

Teacher 3.953603, joint zero 4.092361, uniform routing 4.160344 nats.
Exact HF gate passed on 2 × 128.

Next run `python experiment.py 14 census`.

## Lock complete 14M zero census before fitting

All heads zero 7.610637, all MLPs zero 11.429045, both 11.857228.
Head share of combined loss increase 22.88% (two-group Shapley).

Next run `python experiment.py 14 fit`, commit programs, then test.

## Freeze 14M rules before held-out replacement scoring

24 routing fits, 24 designated heads. No test scoring of programs yet.

Next run `python experiment.py 14 test && python report.py 14`.

14M joint dev mean CE 6.169790. Uniform vs mean recovery is −58.5%
[−63.3, −54.1] despite +23.25% against zero. Chosen MLP layer 0.
14M test now running. Next build and verify its summary, then 70M census.

## Mean-primary and sampling amendment

User changed the headline denominator to development mean during 14M
test. No trend claim before reporting 31M and 70M uniform vs mean.
sampling.py verifies the same 12-stratum rule exactly recovers the locked
160M and 410M coordinates. Additional matched sample locked at smaller
sizes. Next finish the 14M test, switch reporting to mean-primary with zero
secondary and run separate matched comparisons on 16 common windows.
The original PREDICTIONS.md numeric priors remain on their zero scale.

## Updated analysis ready

Primary ratios, pass counts, input contributions, and complexity plots
now use development-mean ablation, with zero secondary. Separate plots
for all heads through 70M and 12-head matched samples use common windows.
Seven tests pass. 14M program test is running. Initial summaries from
the active queue use the designated sets, with mean primary and zero
group lesions. For each size also run `python supplement.py 14 && python
report.py 14` (replace 14 with size) for matched interventions and mean
group accounting. Rebuild tables after all supplements. No inference yet
on 410M. The second forecast must be committed before it.

## Record held-out 14M interventions and paired intervals

Joint recovery strict -114.33%, routing -51.10%, above uniform 4.69%.
Passes strict 0/24, routing 9/24. See results/14/summary.json and components.csv.

Next run `python experiment.py 70 census`, commit it then fit.

## Lock complete 70M zero census before fitting

All heads zero 8.645344, all MLPs zero 16.359063, both 18.255449.
Head share of combined loss increase 22.37% (two-group Shapley).

Next run `python experiment.py 70 fit`, commit programs, then test.

## Freeze 70M rules before held-out replacement scoring

48 routing fits, 48 designated heads. No test scoring of programs yet.

Next run `python experiment.py 70 test && python report.py 70`.

## 14M held-out details

Now in results/RESULTS.md, rules.csv and complexity.svg. Single-head
recovery (ratio after averaging CE, vs dev mean) strict −38.8%, routing
13.9%, gray −30.1%. Joint −114.3%, −51.1%, −80.7%. Only L0H2 had a
positive lower bound on individual strict gain. Dev-selected MLP 0 strict
−42.1%. Standalone 7.489 nats, 55.4% over teacher. L3H3 blocking earlier
continuations added 0.520 nats on repeats versus 0.083 blocking matches.
70M test in progress, then 31M and 160M. Next finish these, run the
supplements for matched/group results, rebuild tables and forecast 410M.

## Cumulative composition requested

After 14M joint results and during 70M scoring, froze a cumulative metric
in PYTHIA.md. Use the matched 12-head sample and common first 16 windows.
Next implement dev ordering and freeze its files before new prefix scores.
Keep the individual and joint tables. 70M test, then 31M and 160M, are
still queued. No 410M inference until committed conditional forecast.

## Cumulative implementation

composition.py order and prefix score the locked 12 matched heads, caching
singleton and full-set losses. prefix_report.py includes the fixed dev
cutoff, full prefix table, descriptive test stop and resampled stopping
intervals. 14M supplement in progress, then order, push, prefix and verify.
70M tests ongoing. Reapply this sequence at every size after supplement.

## Record 14M additional matched and group interventions

Used the frozen rules and development means. Matched data ready for paired scoring.

Next run `python composition.py 14 order` then freeze order before prefix scoring.

## Lock 14M dev prefix order and cutoffs before cumulative test

Strict dev cutoff 1/12, routing 11/12.

Next run `python composition.py 14 prefix && python report.py 14`.

## Verify 14M cumulative replacement and group results

Matched 12-head recovery strict -45.59%, routing -89.79%.
All heads uniform vs mean -58.54%. Mean group head share -11.63%.
strict uninterrupted wins 1/12, all-head contribution 0.86%.
route uninterrupted wins 11/12, all-head contribution 35.48%.

Next finish remaining smaller sizes and commit PREDICTION.md before 410M.

14M cumulative plot and per-prefix table are available. The locked dev
cutoffs agree with the test runs. Fixed-cutoff all-head contribution
strict 0.86% [0.45, 1.40], routing 35.48% [30.80, 41.56]. 70M test in
progress. Next 31M and 160M, then supplemental and cumulative comparisons
on those three, then forecast. 410M remains untouched.

## Record held-out 70M interventions and paired intervals

Joint recovery strict -364.20%, routing 11.51%, above uniform 39.54%.
Passes strict 0/48, routing 6/48. See results/70/summary.json and components.csv.

Next run `python experiment.py 31 census`, commit it then fit.

## Lock complete 31M zero census before fitting

All heads zero 7.489896, all MLPs zero 10.946497, both 11.662046.
Head share of combined loss increase 25.81% (two-group Shapley).

Next run `python experiment.py 31 fit`, commit programs, then test.

## Freeze 31M rules before held-out replacement scoring

48 routing fits, 48 designated heads. No test scoring of programs yet.

Next run `python experiment.py 31 test && python report.py 31`.

## Required uniform check before size interpretation

Joint all-head uniform against development mean for 14M, 31M and 70M
is −58.5% [−63.3, −54.1], −14.4% [−18.4, −10.3] and −46.4%
[−54.4, −37.8]. Against zero it is +23.3%, +46.5% and +61.5%.
The direction across sizes depends on the baseline. 31M rules frozen
at 36a4b57 and its tests in progress. Next 160M census, then the remaining
matched and cumulative scores through 160M. No 410M forecast yet.

## Record held-out 31M interventions and paired intervals

Joint recovery strict -126.98%, routing 30.09%, above uniform 38.87%.
Passes strict 0/48, routing 14/48. See results/31/summary.json and components.csv.

Next run `python experiment.py 160 census`, commit it then fit.

## Lock complete 160M zero census before fitting

All heads zero 7.387742, all MLPs zero 22.420801, both 28.850504.
Head share of combined loss increase 19.81% (two-group Shapley).

Next run `python experiment.py 160 fit`, commit programs, then test.

## Freeze 160M rules before held-out replacement scoring

144 routing fits, 12 designated heads. No test scoring of programs yet.

Next run `python experiment.py 160 test && python report.py 160`.

## 160M designated results and KL audit

All 144 heads zero-tested, 12 selected for rules. Joint vs dev mean strict
−37.7% [−68.3, −20.3], routing −25.5% [−63.6, −0.4]. 0/12 strict passes.
A check caught five negative KLs. Recomputed the teacher entropy term
through 160M with the same dot-product reduction as cross entropy.
Applied the batchwise difference to each stored KL. Directly recomputed
all five from log-ratios, within 0.000001 nat. See kl_audit.json. Verified
all previously committed raw records differ only in KL. From now on the
replay computes matching reductions directly. No score or rule changes.
Next supplemental/cumulative runs queued for 31M, 70M and 160M. Forecast
410M before any of its measurements.

## Record 31M additional matched and group interventions

Used the frozen rules and development means. Matched data ready for paired scoring.

Next run `python composition.py 31 order` then freeze order before prefix scoring.

## Lock 31M dev prefix order and cutoffs before cumulative test

Strict dev cutoff 3/12, routing 12/12.

Next run `python composition.py 31 prefix && python report.py 31`.

## Verify 31M cumulative replacement and group results

Matched 12-head recovery strict -101.33%, routing 32.52%.
All heads uniform vs mean -14.35%. Mean group head share 7.93%.
strict uninterrupted wins 0/12, all-head contribution 0.00%.
route uninterrupted wins 12/12, all-head contribution 10.06%.

Next finish remaining smaller sizes and commit PREDICTION.md before 410M.

## Record 70M additional matched and group interventions

Used the frozen rules and development means. Matched data ready for paired scoring.

Next run `python composition.py 70 order` then freeze order before prefix scoring.

## Lock 70M dev prefix order and cutoffs before cumulative test

Strict dev cutoff 0/12, routing 12/12.

Next run `python composition.py 70 prefix && python report.py 70`.

## Verify 70M cumulative replacement and group results

Matched 12-head recovery strict -53.08%, routing 70.58%.
All heads uniform vs mean -46.35%. Mean group head share 11.11%.
strict uninterrupted wins 0/12, all-head contribution 0.00%.
route uninterrupted wins 12/12, all-head contribution 45.82%.

Next finish remaining smaller sizes and commit PREDICTION.md before 410M.

## Record 160M additional matched and group interventions

Used the frozen rules and development means. Matched data ready for paired scoring.

Next run `python composition.py 160 order` then freeze order before prefix scoring.

## Lock 160M dev prefix order and cutoffs before cumulative test

Strict dev cutoff 5/12, routing 10/12.

Next run `python composition.py 160 prefix && python report.py 160`.

## Verify 160M cumulative replacement and group results

Matched 12-head recovery strict -37.75%, routing -25.48%.
All heads uniform vs mean -32.84%. Mean group head share 17.14%.
strict uninterrupted wins 0/12, all-head contribution 0.00%.
route uninterrupted wins 10/12, all-head contribution 0.68%.

Next finish remaining smaller sizes and commit PREDICTION.md before 410M.

## Conditional forecast frozen

14M through 160M complete. See results/RESULTS.md. Before any 410M
inference PREDICTION.md forecasts 0 and 10 cumulative wins, restoring
0.00% and 0.68% of all-head loss, and −49.3% and +3.5% joint recovery
against mean for strict and routing. Next `python neox.py 410` for resource
and exact-logit checks before committing to the final run. Then baseline,
census, fit, test, supplement, order and prefix, with Git freezes as above.

## 410M preflight passed

The forecast is commit 60f0522. Fresh 2 × 128 synthetic evaluation
3.0307 s / 2568 MiB. Exact logit difference 0 vs Hugging Face eager.
Proceed with 410M. Next `python experiment.py 410 baseline` and push,
then census with periodic partial snapshots, fit, test, supplement,
order and prefix. See README. The under-hour target is already missed.

## Freeze 410M designated baselines

Teacher 3.532720, joint zero 3.577023, uniform routing 3.642873 nats.
Exact HF gate passed on 2 × 128.

Next run `python experiment.py 410 census`.

## Forecast comparison and cumulative tables

forecast.py calculates signed errors from the original numeric priors
and the conditional prediction. Tables include bootstrap count intervals,
the MLP and standalone controls. 410M census running. Next complete it
before fitting and committing the 410M rules. Four smaller sizes verified.

## Save 410M zero census through 64 of 384 heads

All dev mean reference interventions computed. Individual zeros 64/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Save 410M zero census through 128 of 384 heads

All dev mean reference interventions computed. Individual zeros 128/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Save 410M zero census through 192 of 384 heads

All dev mean reference interventions computed. Individual zeros 192/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Save 410M zero census through 256 of 384 heads

All dev mean reference interventions computed. Individual zeros 256/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Save 410M zero census through 320 of 384 heads

All dev mean reference interventions computed. Individual zeros 320/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Save 410M zero census through 388 of 384 heads

All dev mean reference interventions computed. Individual zeros 388/384.
Resume via `python experiment.py 410 census` if interrupted, then
commit census.json and fit. Programs for 410M are not fitted yet.

## Lock complete 410M zero census before fitting

All heads zero 7.079261, all MLPs zero 13.146689, both 13.816802.
Head share of combined loss increase 20.50% (two-group Shapley).

Next run `python experiment.py 410 fit`, commit programs, then test.

## Finalize 410M census checkpoint

The final census.json supersedes the partial snapshot.
Next finish the 410M rule fit, freeze, then score replacements.

## Freeze 410M rules before held-out replacement scoring

384 routing fits, 12 designated heads. No test scoring of programs yet.

Next run `python experiment.py 410 test && python report.py 410`.

## Record held-out 410M interventions and paired intervals

Joint recovery strict -2.91%, routing 38.37%, above uniform 76.22%.
Passes strict 0/12, routing 1/12. See results/410/summary.json and components.csv.

Next verify reports and forecast errors and write final synthesis.

## Record 410M additional matched and group interventions

Used the frozen rules and development means. Matched data ready for paired scoring.

Next run `python composition.py 410 order` then freeze order before prefix scoring.

## 410M joint results and secondary transfer lock

410M joint strict −2.91%, routing +38.37% vs mean. The conditional
forecast missed by +46.39 and +34.87 points. 410M order and prefix in
progress. A previous + recent mixture appeared exactly once at every
size. New 2048-target lock and unchanged rules in transfer.py for a
separate post hoc study, excluded from main counts. Next finish 410M
prefix, then run `for m in 14 31 70 160 410; do python transfer.py "$m";
done`. Build final tables, verify checks and write the synthesis.

## Quantitative checks

claims.py now checks pass counts, controls, induction contrasts and
forecast errors after a full replay. tables.py and verify.py include
transfer results once available. Next finish 410M order/prefix and the
fresh transfer runs, then check the complete suite and write the synthesis.

## Lock 410M dev prefix order and cutoffs before cumulative test

Strict dev cutoff 12/12, routing 12/12.

Next run `python composition.py 410 prefix && python report.py 410`.

## Audit replay entry point

`./reproduce.sh --analysis` rebuilds tables in scratch space from recorded
losses. Full invocation still reruns inference. Final audit validation is
pending the last 410M prefixes, fresh transfer tests and full tables.
Both 410M development cutoffs were 12/12. Prefix run in progress, followed
by the five transfer tests.

## Verify 410M cumulative replacement and group results

Matched 12-head recovery strict -2.91%, routing 38.37%.
All heads uniform vs mean -43.80%. Mean group head share -36.05%.
strict uninterrupted wins 11/12, all-head contribution 0.05%.
route uninterrupted wins 12/12, all-head contribution 0.73%.

Next generate tables, check claims and finish the write-up.

## Check fixed previous plus recent rule on new 14M text

Exploratory site 2.2, strict -15.07%, routing 96.20% vs mean.

Next run `python transfer.py 31`.

## Check fixed previous plus recent rule on new 31M text

Exploratory site 3.0, strict -6.13%, routing 98.02% vs mean.

Next run `python transfer.py 70`.

## Check fixed previous plus recent rule on new 70M text

Exploratory site 2.1, strict -3.76%, routing 93.65% vs mean.

Next run `python transfer.py 160`.

## Check fixed previous plus recent rule on new 160M text

Exploratory site 3.2, strict -7.35%, routing 87.35% vs mean.

Next run `python transfer.py 410`.

## Check fixed previous plus recent rule on new 410M text

Exploratory site 5.2, strict -12.97%, routing 95.14% vs mean.

Next finish tables, checks and report.

## All measurement stages complete

results/RESULTS.md includes all five sizes, paired intervals, forecast
errors, readability, transfer and group controls. Fresh fixed routing
recovered 87.4–98.0% on the five exploratory sites. Full writes missed
mean on all five. transfer_rules.py is a compact, equivalence-tested copy.
`./reproduce.sh --analysis` passed all ten unit tests and regenerated all
tables/figures in 42 s with the environment and downloads cached. A new
14M inference replay is running via `./reproduce.sh 14` in
work/replay.cMNUkp41 (machine-local). Next finish the write-up, extend
claim checks and verify the 14M replay. Everything needed is tracked.

## Report and executable findings

REPORT.md and README now lead with the matched cumulative result.
claims.py checks the numerical conclusions, including both forecast
baselines, the unchanged transfer rule, raw induction contrast, cumulative
counts and the 410M uncertainty example. It passes against the recorded
data. The recorded 410M census stage took 3,809 seconds, peak 4,453 MiB.
Next check the clean 14M replay output and rerun the complete fast audit.
