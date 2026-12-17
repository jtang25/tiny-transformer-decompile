# Has this been done?

**Yes.** Huang, Bakalova, Bhattamishra, Merrill and Hahn, [Discovering
Interpretable Algorithms by Decompiling Transformers to RASP](https://arxiv.org/abs/2602.08857)
start with normally trained small GPT-2-style transformers. They re-express
the model in D-RASP and intervene to simplify the program. Their algorithmic
and formal-language experiments include successes on length-generalizing
models. Their 90% criterion concerns prediction agreement. A D-RASP program
can retain numerical operations and matrices. This rules out a broad first
claim for post-hoc decompilation. See especially sections 3–5 and the
[code](https://github.com/lacoco-lab/decompiling_transformers).

Other relevant distinctions

* [Tracr](https://arxiv.org/abs/2301.05062) compiles known programs into
  decoder weights. [Thurnherr & Riesen](https://arxiv.org/abs/2410.00061)
  learn to invert that compiler on paired weights and RASP.
* [Learning Transformer Programs](https://arxiv.org/abs/2306.01128)
  trains modified, discretizable networks and exports Python, including
  on NLP tasks.
* [ACDC](https://arxiv.org/abs/2304.14997) automates the search for important
  edges given a behavior and patching metric. Retained edges can still
  perform opaque neural computations.
* [MIPS](https://arxiv.org/abs/2402.05110) synthesizes Python from trained
  recurrent models via state extraction and symbolic regression.
* [Towards Verifiable Transformers](https://arxiv.org/abs/2605.24033)
  even replaces heads with synthesized programs. Its larger demonstration
  calibrates a modified sparsemax/LeakyReLU artifact for bounded verification
  on a specific behavior. Head substitution alone is also prior art.
* [Sparse autoencoders](https://arxiv.org/abs/2309.08600) and
  [transcoders](https://arxiv.org/abs/2406.11944) motivate intervention and
  reconstruction metrics. A learned dictionary would itself require explanation.

Our question is how far small inspectable Python programs can get on
**held-out predictive cross-entropy**, replacing the same sites as a
predeclared lesion, up to ordinary next-character modeling. We separate
routing, residual writes, composition and behavioral imitation. Even a
perfect loss score would not identify a unique algorithm. This targeted
literature check is not an exhaustive priority search.

Two especially close precedents found in the follow-up search, also before modeling

* Hayes, Li & Andreas, [Explaining Attention with Program Synthesis](https://arxiv.org/abs/2606.19317),
  synthesize Python approximating attention matrices in pretrained LMs and
  test perplexity, including a zero-ablation comparison. Our routing-only
  experiment is closely related. Replacing a whole head also removes the
  learned value and output transformations.
* Paulo & Belrose, [Partially Rewriting a Transformer in Natural Language](https://arxiv.org/abs/2501.18838),
  use an LLM to simulate explained features and find little gain over zeroing.
  This is close in spirit to our loss test. Here, programs must run without
  another model.
