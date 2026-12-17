# Resume here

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
