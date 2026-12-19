# HEARTFORGE × RSI-X Architecture (initial)

## Goal
A unified, testable loop where HEARTFORGE trains/evaluates models and RSI-X-style mechanisms propose/evaluate improvements to model-development components.

## Current components

### HEARTFORGE (model development)
- `heartforge/config.py`: serializable configs + SHA256 identity.
- `foundation_models/micrograd.py`: scalar autodiff (dependency-free).
- `foundation_models/transformer.py`: tiny decoder-only Transformer LM.
- `data_engine/corpus.py`: char tokenizer + builtin corpora + train/val sequences.
- `training_engine/train.py`: training loop, SGD/Adam, grad clip, checkpoints, eval.

### RSI-X (improvement mechanisms)
- `recursive_improvement/program_invention.py`: v2 program invention (AST mutation/crossover, sandbox validation, behavior signatures, provenance). Extends v1 template-hole invention.
- `recursive_improvement/experiment_loop.py`: controlled candidate search over configs with frozen baseline and equal compute budget.

### Evidence/verification
- `tests/test_heartforge.py`: automated tests.
- `reports/`: machine-readable run artifacts.

## Recursive loop (implemented narrow slice)
RESEARCH (manual frontier notes) -> HYPOTHESIZE (candidate config/proposal) -> IMPLEMENT (config/code candidate) -> TRAIN -> EVALUATE (holdout loss) -> SELECT (beats frozen baseline?) -> RECORD (JSON/checkpoint).

## Not yet implemented (honest)
- Full neural architecture search / learned candidate generator
- Large-scale dataset pipeline + provenance ledger
- Distributed training / GPU scaling
- Multi-seed statistical promotion gate
- Independent replication harness across machines
- Model registry with signed manifests
- Automated frontier-research ingestion
- Strong open-ended invention beyond bounded AST operators
