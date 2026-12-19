# HEARTFORGE Frontier Research Knowledge Base (2026-12-19)

**Status:** curated web research snapshot (not exhaustive; not peer-review).  
**Purpose:** identify high-value, reproducible mechanisms for HEARTFORGE/RSI-X model-development experiments.  
**Rule:** distinguish *published/external results* from *HEARTFORGE experimental results*.

## 1. State-Space / Mamba family (sequence modeling alternative/complement to Transformers)

### Mechanism
- Selective state-space models (SSMs) with input-dependent parameters; linear-time sequence modeling and constant-time autoregressive step (cache = state).
- Mamba-2: structured state-space duality (SSD) connecting SSMs and attention; efficient block/scan implementations.
- Mamba-3 (reported 2026): trapezoidal discretization (2nd-order), complex SSM/RoPE-like state tracking, BC normalization/bias changes, MIMO rank-R updates; Mamba-3 block in `state-spaces/mamba` repo (`mamba_ssm.modules.mamba3`).

### Evidence / sources
- Official Mamba repo (state-spaces/mamba): https://github.com/state-spaces/mamba (README shows Mamba-3 module, install from source; Linux/NVIDIA/PyTorch/CUDA requirements).
- Minimal Mamba-2 reference implementation: https://github.com/tommyip/mamba2-minimal
- Minimal Mamba-3 reference implementation: https://github.com/VikramLex/mamba3-minimal (states trapezoidal discretization, complex SSM/RoPE, QK-norm on B/C, MIMO rank-R; includes parity/MIMO/text tests).
- Mamba-3 inference-efficiency post (Together/CMU/Princeton/Cartesia context): https://www.linkedin.com/posts/pierre-de-lacaze-b11026b_mamba-3-togetherai-march-2026-mamba-activity-7440631810109255680-HD2z (secondary summary; verify with paper/code).

### Reproducibility / compute
- Reference/minimal implementations are reproducible on GPU; official kernels need CUDA build.
- Small CPU-only SSM experiments are feasible only at tiny scale; real training needs GPU.

### Integration opportunity for HEARTFORGE
- Add a tiny SSM baseline (pure-Python/NumPy later) alongside transformer baseline for equal-compute comparison on char/reasoning tasks.
- RSI-X can search over hybrid blocks (attention/SSM/MLP ratio) as architecture candidates.

### Risks/limitations
- Kernel/build complexity; claims of superiority are task/scale dependent.
- Do not extrapolate tiny CPU results to frontier long-context performance.

## 2. Mixture-of-Experts (MoE) / sparse computation

### Mechanism
- Sparse activation: route each token to a small subset of experts (top-k routing), decoupling total params from active compute.
- Modern variants: fine-grained experts, shared experts, auxiliary-loss-free/load-balancing routing, MLA/KV compression combinations (model-specific).

### Evidence / sources
- DeepSeekMoE/V3 ecosystem summaries (secondary): https://www.emergentmind.com/topics/deepseek-chat-v3 , https://kanerika.com/blogs/moe-architecture , https://q4km.ai/blog/mixture-of-experts-2026-guide.html
- DeepSeek-V3/R1 reported as open-weight sparse MoE (large-scale; see original DeepSeek technical reports/papers before using numbers as baselines).
- Mixtral 8x7B (top-2 of 8) established practical open MoE pattern.

### Reproducibility / compute
- Real MoE training is distributed/GPU-heavy. Tiny "MoE" can be simulated on CPU by routing among small MLP experts but is not representative of production MoE systems.

### Integration opportunity
- HEARTFORGE can implement a *small* routed-expert FFN variant (2-4 experts, top-1/top-2) in the tiny transformer to test routing/search mechanics and compute accounting.
- RSI-X can invent routing/load-balancing rules as executable candidates.

### Risks
- Routing instability, collapse, and overhead dominate at small scale; gains may not appear.

## 3. Automated algorithm/program discovery (AlphaEvolve/FunSearch class)

### Mechanism
- LLM/evolutionary loop: propose code diffs/mutations -> evaluate on objective -> select/archive -> iterate.
- FunSearch: evolve a function (small scope) with evaluator-guided LLM search.
- AlphaEvolve: evolve larger codebases/files, multi-objective evaluation, richer context; reported matrix-multiplication / scheduling / math results (verify against paper/blog).

### Evidence / sources
- AlphaEvolve paper: https://arxiv.org/html/2506.13131v1
- AlphaEvolve blog: https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/ (primary blog)
- FunSearch (Nature 2023, primary): see DeepMind/ Nature publication (to be added to bibliography with DOI).
- Secondary summaries: https://datarekha.com/blog/llm-guided-evolution-alphaevolve-funsearch-gepa , https://www.getmaxim.ai/blog/alphaevolve-ai-for-scientific-discovery

### Reproducibility / compute
- Core loop is reproducible when evaluator is cheap/deterministic. LLM-dependent proposal generation requires model access/cost; evaluator-only evolutionary search is local.

### Integration opportunity for RSI-X
- Directly relevant: RSI-X already has evaluator + candidate generation + selection. Upgrade path: AST/program mutation/crossover (already prototyped), behavior novelty archive, multi-objective scoring, and learned proposal policy.
- Add "evaluator as ground truth" discipline: no claim without measured score.

### Risks
- Reward hacking/specification gaming; overfitting evaluator; novelty collapse.

## 4. Neural architecture search / learned optimizers / training efficiency

### Mechanism
- NAS: search over architectures using evolutionary, RL, gradient-based (DARTS-like), or zero-cost proxies.
- Learned optimizers / discovered optimizers (e.g., Lion/others historically) and schedule/optimizer search can improve compute efficiency.
- Practical small-scale proxy: run many tiny candidates with equal-compute budget, use holdout test.

### Evidence / sources
- NAS survey literature broad; for this snapshot prioritize reproducible small experiments over large claims.
- Equal-compute ablations are mandatory (RSI-X already learned this).

### Integration opportunity
- HEARTFORGE experiment loop already does config search. Extend to architecture primitives (norm placement, activation, pos encoding, routing, depth/width) with equal-step budget and held-out test.
- Add multi-seed promotion gate.

### Risks
- Small-scale winners may not transfer; selection leakage.

## 5. Reasoning / data / evaluation

### Mechanism
- Reasoning gains often come from data quality, verifiable rewards, curriculum, and test-time compute - not just parameter count.
- Synthetic reasoning data must be contamination-checked and evaluated on held-out tasks.

### Integration opportunity
- Build tiny reasoning benchmark suite (arithmetic, logic, string/code transforms) with deterministic scoring and disjoint test.
- Use RSI-X to evolve prompts/curricula/training knobs against that suite.

## Selected high-value next experiments (feasible on this machine)

| Priority | Experiment | Why feasible | Success metric | Risk |
|---|---|---:|---|---|
| P0 | Hardened tiny-transformer baseline + held-out test + multi-seed | Pure Python/CPU exists | reproducible loss/perplexity improvement on held-out test | tiny/noisy |
| P0 | RSI-X AST program invention v2 on real task evaluator | already implemented locally | structurally/behaviorally novel valid programs + measured score | evaluator gaming |
| P1 | Tiny routed-expert FFN candidate (2 experts) | small code change | equal-compute val/test comparison | no gain/small scale |
| P1 | Multi-seed selection gate (promotion requires test+seed stability) | CPU cheap at tiny scale | reduced false promotion | slower cycles |
| P2 | NumPy/Torch CPU backend for 10-100x faster tiny training | installable maybe | faster experiments/token | env constraints |
| P2 | Hybrid SSM/transformer toy block | moderate code | runnable forward/backward | complexity |

## Evidence rule
No claim is "validated" until it has: frozen baseline, config hash, code revision, dataset/split identity, held-out test, command, raw artifact, and checksum. External SOTA numbers remain external unless reproduced here.
