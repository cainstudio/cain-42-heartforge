# CRYPTON GENESIS III (Experimental Research)

**Status:** EXPERIMENTAL RESEARCH. NOT a real-world cryptographic break.  
**Date (system UTC):** 2026-12-19.  
**Branch:** `research/crypton-genesis`

## Scope
Genesis III extends the existing CRYPTON toy-cipher research lab with a frozen, split, multi-seed benchmark (v2) and honest measurement of heuristic search candidates vs baseline.

## Protected baseline
- HEARTFORGE baseline process PID 194352 (`python3 run_baseline.py`) was observed active during this work (state D, long-running). It was **not** duplicated, terminated, or modified.

## What was added
- `crypton/benchmark_engine/benchmark_v2.py`: frozen benchmark with dev/validation/final_test splits, multiple fixed seeds, equal-compute budget, negative control, Wilson/normal CIs.
- `crypton/reports/benchmark_v2/`: frozen spec, results, SHA256 manifest (verified).
- This report + updated acceptance/limitations.

## Result summary (toy-only)
Budget 1024 key-evals/case, 5 seeds, 10 cases/split (SPN/Feistel 4-round 16-bit, self-defined).
- Final test pooled success: random 0.0%, constraint_guided_v1 2.0%, constraint_guided_v2_candidate 2.0%, negative_control 0.0%.
- Observations: dev v2-v1 = +0.02, val v2-random = +0.04, final_test v2-random = +0.02, final_test v2-v1 = 0.0.
- Interpretation: tiny/noisy difference on small toy benchmark; **no demonstrated break**, no transfer claim, no RSI claim.

## Not established
Real-world cryptographic break, standardized-cipher weakness, formal security proof, SAT/SMT-backed solver advantage, independent replication, full RSI.
