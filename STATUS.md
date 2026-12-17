# Resume here

GitHub main is the source of truth. Initial push with the original prompt
verified at 1cf9d1d. The old preflight Drive backup is superseded.
Three vCPUs visible, two CPU equivalents by quota, 8 GiB RAM. CPU PyTorch
2.8.0 and the pinned corpus download work. PRIOR.md covers direct precedent.
PROTOCOL.md, data.py and splits.json lock test sets, ablations and scoring
before training. No scores or model inspection yet.

Next step is to implement the pre-norm decoder and atomic resumable training
for copy, xor and text per PROTOCOL.md. Run with Python 3.12 and requirements.txt.
Verify the split lock with `python data.py | diff - splits.json`.
