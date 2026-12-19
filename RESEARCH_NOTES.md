# Frontier Research Notes (brief, grounded)

This note informs priorities; it does not claim these results were reproduced here.

## 1) Hybrid Transformer/SSM architectures (high relevance)
- **Mamba-3** (arXiv:2603.15569, 2026) proposes inference-first SSM improvements (more expressive recurrence, complex-valued state update, MIMO) and reports better quality/efficiency tradeoffs; also evaluates hybrid interleaving with attention.
- **Priming** (arXiv:2605.08301, 2026) shows hybrid SSM models can be initialized from pretrained Transformers and adapted with <0.5% of source pretraining tokens; compares GKA/GDN/Mamba-2 and reports scaling to 8B/32B reasoning models.
- **Jamba** (ICLR 2025) demonstrates hybrid Transformer-Mamba + MoE at scale with long-context efficiency.
- **Hybrid architecture analysis** (arXiv:2510.04800) finds hybrids outperform homogeneous baselines in controlled settings; suggests placement/ratio matters (e.g., avoid placing Transformer blocks at front; ~1:5 can balance quality/efficiency).
- **TransMamba** (AAAI 2026) explores sequence-level switching/shared-parameter hybridization.

**Implication for HEARTFORGE:** prioritize a clean transformer baseline first, then add measurable hybrid/SSM experiments when compute/framework support exists. Track throughput/memory/quality together.

## 2) Reasoning training / RLVR (medium relevance, needs careful eval)
- **Open-Reasoner-Zero** (arXiv:2503.24290 / NeurIPS 2025 paper) reports minimalist PPO+GAE+rule rewards on base models can scale reasoning behavior.
- **Light-R1** (arXiv:2503.10460) uses curriculum SFT + DPO/GRPO style stages and emphasizes data difficulty/verification.
- **K2-Think** (arXiv:2509.07604) combines SFT+RLVR+test-time planning/BoN; shows system-level gains but also highlights that strong SFT can limit later RL gains.
- **SimpleRL-Zoo** (arXiv:2503.18892) shows base-model dependence and training dynamics differences.

**Implication:** reasoning gains require verifiable tasks, careful data curation, and controls for compute/length. For this repo, start with deterministic evals and tiny reasoning probes before RLVR claims.

## 3) RSI-X invention limitations (directly actionable now)
- Current RSI-X v1 `invention_engine` uses 6 fixed grammar templates + numeric-hole sampling + sandbox probe (see `/root/RSI-X/improver/invention_engine/invent.py`).
- This is real but bounded: machine chooses template/params; human authored structure.
- **Implemented here:** AST mutation/crossover over validated programs + behavior-signature novelty + provenance (`recursive_improvement/program_invention.py`). Still bounded, but structurally beyond hole-filling.

## Prioritization (highest value per compute now)
1. Reproducible baseline training + evidence (done, small).
2. Controlled improvement loop with frozen baseline/equal budget (done, small).
3. RSI-X invention engine v2 structural mutation (done, demo).
4. Multi-seed stats + independent holdout (next).
5. PyTorch backend for scale (next, optional dep).
6. Real benchmark harness (next).
