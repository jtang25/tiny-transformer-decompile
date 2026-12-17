# Resume here

Work on main. README has the current brief. PRIOR.md was read. PYTHIA.md
replaces the historical toy protocol. Python 3.12, `python -m pip install
-r requirements.txt`. work/ is disposable. Check the split lock with
`python inputs.py | diff - pythia_splits.json`. 1024 fit, 512 dev and
1536 test targets. 24, 48, 48, 12/144 and 12/384 heads. All runs CPU only.

Preflight complete through 160M. Median seconds and process peak MiB per
256-token benchmark were 14M 0.1328/473, 31M 0.2156/549, 70M 0.4164/708,
160M 0.7687/1165. All four matched HF eager logits exactly on that batch
after matching the order of operations in attention scaling. Recreate with
`for m in 14 31 70 160; do python neox.py $m; done`. No fitting or held-out
scores yet. 410M checkpoint metadata only, no forward pass.

Next implement and run teacher and intervention baselines for 14–160M,
freeze them in Git before fitting. Keep test data out of program selection.
Commit programs before testing and a written forecast before running 410M.
