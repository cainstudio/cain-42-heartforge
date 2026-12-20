# CAIN-42 HEARTFORGE

## Model-Development & Recursive Research Laboratory (Experimental)

**AGI: NOT ESTABLISHED**  
**RSI: EXPERIMENTAL**  
**FULL RSI: NOT ESTABLISHED**

HEARTFORGE is the CAIN-42 model-development research workspace. It is designed to build, train, evaluate, and improve small AI models with reproducible evidence, and to integrate with RSI-X (the CAIN-42 recursive-improvement research system) through explicit, testable interfaces.

This repository/workspace is **not** a claim of AGI, frontier-model parity, or proven recursive self-improvement. It is an evidence-first engineering baseline.

## What exists (real, inspected)

- **Tiny CPU-feasible transformer baseline** (pure-Python scalar autograd) with real gradients/training loop.
- **Char-level data engine** with disjoint `train / val_select / test_final` splits.
- **Controlled experiment loop**: frozen baseline vs candidate configs, equal-compute budget, selection on val, final report on held-out test.
- **Program invention v2** (AST mutation/crossover + behavior-signature novelty) as a concrete step beyond template-hole-only invention.
- **Evidence manifests** (SHA256) and offline verifier.
- **Smoke tests** for core components.

## What does NOT exist yet

- GPU/distributed training, PyTorch/Transformers training stack, frontier-scale models.
- Large datasets/tokenizers (BPE/SentencePiece) beyond tiny builtin samples.
- Proven RSI/second-order improvement.
- Independent external replication.
- Multimodal foundation model, MoE/SSM production implementations, RLHF/DPO/GRPO pipelines.

## Quickstart (local, CPU)

```bash
python3 tests/test_smoke.py
HEARTFORGE_STEPS=30 HEARTFORGE_CANDIDATES=3 HEARTFORGE_SEED=0 python3 run_baseline.py
python3 verification/verify_evidence.py --manifest reports/baseline_run/evidence_manifest_sha256.json --root reports/baseline_run
```

## Evidence rule

A result is reportable only with: config hash, code revision, dataset/split identity, command, raw artifact, held-out test metric, and checksum manifest. Selection metrics are not final claims.

## Related

- RSI-X evidence repo: https://github.com/cainstudio/cain-42-rsi-x
- Audit: `reports/SYSTEM_AUDIT_2026-12-19.md`
- Frontier research snapshot: `frontier_research/FRONTIER_RESEARCH_2026-12-19.md`


## Research Evidence (Public Index)

**Primary experimental evidence is on branch [`research/crypton-genesis-vii`](https://github.com/cainstudio/cain-42-heartforge/tree/research/crypton-genesis-vii)** (default `main` is not synchronized with the research branch).

- [Research Evidence Index (branch)](https://github.com/cainstudio/cain-42-heartforge/blob/research/crypton-genesis-vii/RESEARCH_EVIDENCE_INDEX.md)
- [Genesis XI Final Report](https://github.com/cainstudio/cain-42-heartforge/blob/research/crypton-genesis-vii/GENESIS_XI_FINAL_REPORT.md)
- [Genesis XII Forensic Audit](https://github.com/cainstudio/cain-42-heartforge/blob/research/crypton-genesis-vii/GENESIS_XII_INDEPENDENT_FORENSIC_AUDIT.md)
- [Metric Reconciliation (16% vs 12%)](https://github.com/cainstudio/cain-42-heartforge/blob/research/crypton-genesis-vii/GENESIS_XI_METRIC_RECONCILIATION.md)
- [Publication Status](https://github.com/cainstudio/cain-42-heartforge/blob/research/crypton-genesis-vii/GITHUB_PUBLICATION_STATUS.json)

All claims are evidence-labeled. Negative/failed results are preserved.

## Status

See `status.json` and `ACCEPTANCE_MATRIX.md`.


## Research Evidence (Genesis XI)

- [RESEARCH_EVIDENCE_INDEX.md](RESEARCH_EVIDENCE_INDEX.md)
- [GENESIS_XI_FINAL_REPORT.md](GENESIS_XI_FINAL_REPORT.md)
- [GENESIS_XI_METRIC_RECONCILIATION.md](GENESIS_XI_METRIC_RECONCILIATION.md)
- [GENESIS_XI_EVIDENCE_INVENTORY.md](GENESIS_XI_EVIDENCE_INVENTORY.md)

---

## CAIN-42 Research Portfolio (verified links)

- Unified index: [CAIN42_RESEARCH_INDEX.md](./CAIN42_RESEARCH_INDEX.md)
- CRYPTON (toy cryptographic/math research, inside HEARTFORGE): [CRYPTON/README.md](./CRYPTON/README.md)
- HEARTFORGE evolution evidence (this branch): [EVOLUTION_VIII_REPORT.md](./EVOLUTION_VIII_REPORT.md)
- RSI-X (separate repo): https://github.com/cainstudio/cain-42-rsi-x
- LSD (related discovery engine): https://github.com/cainstudio/cain42-lsd-large-scale-discovery

Status: AGI: NOT ESTABLISHED | RSI: EXPERIMENTAL | Toy-crypto only; no real-world cryptographic break.
