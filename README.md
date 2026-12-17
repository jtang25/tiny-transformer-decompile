# Tiny transformer decompilation

**Full writes restored at most 0.86% of the all-head development-mean
loss gap on the cumulative curve.** Routing alone reached 45.82%. On
separate fresh text, a [fixed routing rule](transfer_rules.py) recovered
87.4–98.0% at one selected site per model. Its full-write analogue lost
to the mean at all five.

[Short report](REPORT.md) · [Result tables](results/RESULTS.md) ·
[Every tested rule](results/rules.csv) · [Protocol](PYTHIA.md) ·
[Predictions](PREDICTION.md) · [Research log](STATUS.md) · [Prior work](PRIOR.md)

![Cumulative recovery by model size](results/composition.svg)

Run `./reproduce.sh` for the entire CPU experiment or
`./reproduce.sh --analysis` for the fast audit from recorded losses.
See [working instructions](#working-instructions) for requirements,
single-size runs and resuming. A validated 14M replay took 20 min 37 s
with cached downloads. The 410M census alone took 63 min 29 s.

## Current research brief

```text
I want to measure how much of a real language model's computation can be rewritten as readable code, and how that changes with model size.\
\
Goal: write human-readable Python that replaces components of pretrained transformers (attention heads first, MLPs if time allows) while preserving the model's loss on held-out text. The score is loss recovered, compared against ablating the same component, with the held-out set and baselines frozen before any fitting. Run this across the Pythia suite (14M, 31M, 70M, 160M, 410M), inference only, at short context lengths, to produce a scaling curve: at each size, what fraction of heads and what fraction of total loss readable code can replace.\
\
Ambitions. Aim at these even though most probably won't be fully reached:\
\- Decompile the whole of Pythia 14M into one readable Python file that runs on its own, with no weights, and matches the model's loss within 10%.\
\- Every head in every model ends up with either a program or a documented reason it resists one. Nothing is left unexamined.\
\- Find head types that appear at every size and explain each with a single program that works unchanged from 14M to 410M.\
\- Predict 410M's numbers within a few points before running it.\
\- Turn every claim in the write-up into an automated check that reruns and fails if the claim stops being true.\
\- Find at least one mechanism no published paper has described, and prove it with an intervention.\
\- Make the full pipeline reproduce from scratch in under an hour on this 2-core machine.\
\
Report honestly how far you got on each. A measured miss is worth more than an inflated hit.\
\
What counts:\
\- A replacement must be code a person can read. Embedding learned weight matrices, calling the network, or memorizing lookup tables goes against the purpose. If something lands in a gray area, report it as a separately labeled result.\
\- Full replacement (what a head writes, not just where it attends) is the headline result. Routing-only replacement is reported alongside it as the comparison with prior work, and the gap between them is a key finding.\
\- Before measuring 410M, commit a written prediction of its numbers based on the smaller sizes, then report the prediction error.\
\- Partial success is a real result. A clear account of what can't be decompiled matters as much as what can.\
\
Prior work is already surveyed. Read the notes in the repo rather than searching again. The closest papers are Hayes, Li & Andreas, "Explaining Attention with Program Synthesis" (routing-only, pretrained LMs); Huang et al., "Discovering Interpretable Algorithms by Decompiling Transformers to RASP" (algorithmic tasks); and Paulo & Belrose, "Partially Rewriting a Transformer in Natural Language" (no better than zero ablation). Don't claim a first.\
\
Constraints:\
\- CPU only: 2 cores, 8 GiB RAM. Measure memory and time per evaluation before committing to a model size.\
\- My token budget is limited. Write one program per head type (previous-token, induction, duplicate-token, positional, and so on), then refit and score it at every size rather than writing new code per model. Prefer scripts that print compact summaries. Reuse whatever in the repo still works.\
\- At 160M and 410M, decompile a sample of heads chosen by a rule fixed in advance.\
\- If time runs short, a solid curve over fewer sizes (14M, 70M, 410M) beats a partial curve over all of them.\
\
Repo: https://github.com/jtang25/tiny-transformer-decompile is the source of truth. Put this prompt in README.md. I'll run out of usage partway and resume in a new session, so keep STATUS.md current after every meaningful step (what's done, the numbers so far, what was in progress, the exact next step) and push after each one.\
\
Deliverables: one-command reproduction of every number; a results table by model size; and a short write-up for someone who knows mechanistic interpretability, covering what was decompiled, what resisted, how that changes with size, and the limitations, without overclaiming.
```

## Earlier prompt (superseded)

```text
I want to turn a small trained transformer into a readable program, and use how well that program reproduces the model as the measure of how well we understand it.\
\
Goal: write human-readable Python that replaces parts of a small trained transformer (attention heads, MLP features, eventually whole layers) while preserving as much of the model's loss as possible. The code is the explanation. The score is the loss it recovers on held-out data, compared against a baseline that ablates the same component. Both the baseline and the held-out set must be fixed before any decompiling starts, so the number can't be tuned after the fact.\
\
What counts:\
\- A replacement only counts if a person can read it and understand what it computes. Embedding large weight matrices, calling the original network, or memorizing a lookup table goes against the purpose, even if it scores well. If a choice lands in a gray area, state it openly and report results with and without it.\
\- Results on held-out data only.\
\- Partial success is a real result. A clear account of what fraction of the loss can be decompiled, and what the rest looks like, is as valuable as a high score.\
\
Before building anything:\
\- Check prior work: compiled transformers, transformers trained to be interpretable by construction, automated circuit discovery, and program synthesis for interpretability. Tell me whether anyone has already decompiled an ordinary trained model into code. If someone has, tell me before going further and suggest how this project could still be new.\
\- Confirm the environment works: how many CPU cores you have, whether you can install packages and download datasets, and whether you can push to the repo. If downloads are blocked, generate your own training data instead of stopping.\
\
Constraints:\
\- CPU only (no GPU), roughly one week, with plenty of API budget. The sandbox may reset or stop long-running jobs, so save checkpoints and write results to disk as you go, so any step can resume instead of restarting.\
\- The GitHub repo at <your repo URL> is the source of truth. Commit and push after every meaningful result so the history shows how the results developed.\
\- You choose the model, the task, and the method. Start where success is likely, then climb toward something less toy-like, so the final result says something about real language models.\
\
Checkpoint at the end of day 2: report whether at least one attention head of a toy model has been turned into readable code that recovers most of that head's loss. If it hasn't, explain what's blocking it and whether the approach can still work, so I can decide whether to continue.\
\
What I want at the end:\
\- A repo that reproduces every number from scratch with one command.\
\- A results table: loss recovered for each component and for the full model, with the baselines.\
\- A short write-up for someone who knows mechanistic interpretability. It should cover what was decompiled, what resisted, the most surprising mechanism found, and the limitations, stated plainly. Don't overclaim. If the method fails, explain why it failed.

I may run out of usage mid-run and resume hours later in a fresh session, possibly on a new machine. Work so that can happen at any moment:\
\- Keep a STATUS.md in the repo, updated and pushed after every meaningful step. It should say what's done, the current numbers, what was in progress, and the exact next step.\
\- Keep training runs short and checkpointed, and push artifacts small enough for git (or note how to regenerate them).\
\- Never leave anything important only on this machine.
```

## Working instructions

The active evaluation contract is [PYTHIA.md](PYTHIA.md). See the
[pre-fit predictions](PREDICTIONS.md) and [resume log](STATUS.md).
Run `./reproduce.sh --analysis` to rebuild tables, verify program exports
and check reported claims against the saved intervention records in a
disposable directory. This mode skips inference. To rerun inference,
use `./reproduce.sh 14` for one size or `./reproduce.sh` for the suite on
Linux x86-64 with Python 3.12 and two CPU cores. The first run needs
network access and disk space for PyTorch and the pinned model files.
Replays have a separate directory under work/. Set RUN_DIR to that same
directory to resume interrupted evaluations with unchanged code. The
exact-logit test uses HF eager attention. Replays check per-window losses
against completed reference records. A fresh run does not reuse scores.

For staged research runs, use `python experiment.py 14 baseline`, then
`census`, `fit` and `test` as separate stages. Commit the lesions before
fit and programs before test. Then `python supplement.py 14` runs the
matched and group comparisons.
`python report.py 14` builds components.csv
and summary.json. To see one specialized function run
`python export.py 14 0.0 strict` (or route or gray). Layer and head IDs are
zero based.

For the cumulative comparison, after the original stages and supplement
run `python composition.py 14 order` and freeze order.json before
`python composition.py 14 prefix`. Rerun `python report.py 14` for the
prefix table. `python transfer.py 14` runs the separate transfer study.
`python verify.py 14` checks the full set of saved results without
rerunning inference. The replay script includes these stages.
