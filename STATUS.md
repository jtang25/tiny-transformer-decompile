# Resume here

Work on main. The Pythia brief in README supersedes the toy project.
Read PRIOR.md. Old PROTOCOL.md and splits.json remain historical.
Verified the original data.py split hashes, 2 CPU quota and 8 GiB limit.
No fitting or model evaluations yet. Preparing Python 3.12 .venv and checking
availability of public checkpoints. work/ is disposable.

Next step is to lock Pythia token windows, ablations, sampling and metrics
before any fit. Benchmark each checkpoint before the experiment. Commit
a forecast based on smaller sizes before even benchmarking 410M.

## Split and design frozen

PYTHIA.md governs the study. Pinned the five checkpoint hashes and configs,
corpus, tokenizer, 1024 fit / 512 dev / 1536 test targets and all sample
indices. All 24 + 48 + 48 small heads, 12/144 and 12/384 large heads.
The 14M and 70M tokenizers gave identical IDs on the corpus. Installed
requirements and downloaded 14–160M. No forward passes or fitted numbers yet.

Next implement and check CPU NeoX inference against Hugging Face, benchmark
14–160M, freeze baseline outputs before fitting. To recreate the split run
`python -m pip install -r requirements.txt && python inputs.py | diff - pythia_splits.json`.
Do not run 410M before a committed forecast.
