# Tiny transformer decompilation

See [the research log](STATUS.md) and [prior work](PRIOR.md).

## Full original prompt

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
