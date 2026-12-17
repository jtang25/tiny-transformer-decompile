# Resume here

Work on main. The Pythia brief in README supersedes the toy project.
Read PRIOR.md. Old PROTOCOL.md and splits.json remain historical.
Verified the original data.py split hashes, 2 CPU quota and 8 GiB limit.
No fitting or model evaluations yet. Preparing Python 3.12 .venv and checking
availability of public checkpoints. work/ is disposable.

Next step is to lock Pythia token windows, ablations, sampling and metrics
before any fit. Benchmark each checkpoint before the experiment. Commit
a forecast based on smaller sizes before even benchmarking 410M.
