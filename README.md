# CAIN-42 HEARTFORGE × RSI-X (Omega Genesis - initial execution)

**Status (honest):** EXPERIMENTAL RESEARCH PROTOTYPE  
**AGI:** NOT ESTABLISHED  
**RSI:** EXPERIMENTAL (narrow, bounded, measured)  
**FULL RSI:** NOT ESTABLISHED

This repository is a small, runnable starting point for the HEARTFORGE × RSI-X mission: a real (tiny) neural-model training baseline plus a controlled improvement loop, and an improved RSI-X-style program invention mechanism (AST mutation/crossover) that goes beyond fixed template hole-filling.

It is **not** a frontier-scale model, not autonomous AGI, and not a claim of recursive self-improvement in the strong sense.

## What is actually implemented (this run)

- **Real tiny model (trainable, CPU-only, stdlib):** `foundation_models/micrograd.py` (scalar autodiff) + `foundation_models/transformer.py` (tiny decoder-only transformer LM).
- **Real data pipeline:** `data_engine/corpus.py` (self-contained char-level corpora, tokenizer, train/val split, batching).
- **Real training/eval:** `training_engine/train.py` (SGD/Adam, grad clip, checkpoint, holdout val loss/perplexity, sample generation).
- **Controlled improvement loop:** `recursive_improvement/experiment_loop.py` (frozen baseline + candidate config proposals under equal step/batch/seq budget; selects by validation loss; records evidence).
- **RSI-X invention advance (v2):** `recursive_improvement/program_invention.py` (AST constant/operator mutation + statement-splice crossover + sandbox validation + behavior-signature novelty filter). This extends the RSI-X v1 pattern (fixed templates + numeric hole sampling) with structural code transforms.
- **Tests:** `tests/test_heartforge.py` (config, autograd, transformer forward/backward, tokenizer/dataset, training smoke, invention validation/mutation).
- **Evidence artifacts:** `reports/` (smoke run, invention demo JSON, baseline controlled-experiment outputs when run completes).

## What was actually run

- Unit/smoke tests: `python3 tests/test_heartforge.py` (passes locally in this environment).
- Training smoke: 2-step tiny run (real loss computed, checkpoint written).
- Invention demo: `python3 run_invention_demo.py` (generated validated AST-mutated/crossed programs with provenance and behavior signatures).
- Controlled baseline experiment: `python3 run_baseline.py` (CPU scalar-autograd; small config). See `reports/baseline_run/` and `reports/latest_summary.json` if present.

## Reproduce (local, CPU, no external deps)

```bash
python3 tests/test_heartforge.py
python3 run_invention_demo.py
HEARTFORGE_STEPS=20 HEARTFORGE_CANDIDATES=2 HEARTFORGE_SEED=0 python3 run_baseline.py
```

Notes:
- Pure Python + stdlib only (no torch/numpy required). Slow by design but transparent.
- Default experiment is intentionally tiny (d_model=16, 1 layer, seq_len=8) to finish on CPU.

## Architecture (current)

- `heartforge/` config + identity/hashing
- `foundation_models/` micrograd + tiny transformer
- `data_engine/` corpora/tokenizer/batching
- `training_engine/` train/eval/checkpoint
- `recursive_improvement/` candidate search + AST program invention
- `tests/` automated tests
- `reports/` experiment evidence

## Scientific/engineering honesty

- **Small research model only.** Parameter counts are tiny (thousands), corpus is tiny, CPU scalar autograd.
- **No frontier-model claim.** No comparison to GPT/Claude/Gemini-class systems.
- **No AGI claim.**
- **RSI claim scope:** narrow experiment only (candidate config search + AST program mutation). Not open-ended self-improvement.
- **Validation limits:** single seed/small holdout in the default run; selection uses val split (not an independent final test benchmark). Promotion would require multi-seed replication, independent holdout, and ablations.
- **Invention claim scope:** structural/program-transform novelty beyond template hole-filling is demonstrated; "genuinely novel mechanism" requires task-level validated performance gains.

## Next high-value steps (evidence-driven)

1. Add multi-seed runs + confidence intervals and an untouched final test split.
2. Add a real tokenizer/BPE option and larger text corpus with provenance.
3. Port training to PyTorch (optional dependency) for larger CPU/GPU experiments while keeping stdlib path.
4. Connect RSI-X bandit evaluator to v2 invention engine and run controlled A/B vs v1 template-hole invention.
5. Add model registry + checksum manifest + offline verifier for all artifacts.
6. Scale to a genuinely trainable small model (1M-10M params) on GPU when available; record compute/accounting.
7. Only then attempt larger architecture/reasoning research.

See `LIMITATIONS.md`, `ARCHITECTURE.md`, and `reports/`.
