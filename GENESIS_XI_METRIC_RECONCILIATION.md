# GENESIS XI Metric Reconciliation (16% vs 12%)

## Reported values
- V3 strict true-key retrospective (`crypton/reports/benchmark_v3/STRICT_TRUE_KEY_RETROSPECTIVE.json`): `cand_beam_ddt` TRUE_KEY_SUCCESS = **16/100 = 16%** (oracle 31%, FP 15%).
- Causal ablation (`crypton/reports/benchmark_v3/CAUSAL_ABLATION.json`): `beam_ddt_reference` TRUE_KEY_SUCCESS = **12/100 = 12%** (oracle 24%, FP 12%).

## Recomputed values (independent)
- Retrospective recomputed by `crypton/verify_v3_retrospective.py` from raw V3 per-instance records + deterministic `make_split_v3` reconstruction: beam_ddt TRUE_KEY 16/100, oracle 31/100, FP 15/100, ok=true, mismatches=0.
- Causal ablation recomputed by running `crypton/benchmark_causal_ablation.py` (same seeds/splits/budget): beam_ddt_reference true_key_mean 0.12.

## Why they differ (established)
**Different algorithm implementations**, not different data.

Evidence:
- Both use identical instances: `make_split_v3(seed, n_train=8,n_val=6,n_final=20,rounds=2)` (seed+1000 namespace). Verified identical keys/plaintexts for seed 10.
- V3 original `cand_beam_ddt` is implemented in `crypton/benchmark_v3.py` (and was executed as the V3 run recorded in `crypton/reports/benchmark_v3/result.json`).
- Causal ablation `beam_ddt_reference` is implemented in `crypton/benchmark_causal_ablation.py` as a simplified reference variant (different beam/scoring/refinement structure).
- Per-seed true-key rates differ: retrospective [0.20,0.20,0.20,0.05,0.15] vs ablation [0.10,0.10,0.10,0.15,0.15].

## Comparability
- **Not directly comparable as the same method.** They share name intent but are different code paths.
- Comparable in: seeds (10-14), split sizes (8/6/20), budget (2048), rounds (2), strict metric.

## Authoritative result
- For the **original V3 preregistered experiment**: use `crypton/reports/benchmark_v3/result.json` + `STRICT_TRUE_KEY_RETROSPECTIVE.*` (beam_ddt 16% true-key). Authoritative.
- For the **causal ablation experiment**: use `crypton/reports/benchmark_v3/CAUSAL_ABLATION.json` (beam_ddt_reference 12% true-key). Authoritative for that ablation run only.
- Neither should be substituted for the other.

## Historical report correction
No historical result overwritten. This document labels the comparison as non-equivalent. Prior mention of "beam_ddt 16%" refers to V3 original; "beam_ddt_reference 12%" refers to causal ablation reference implementation.

## Status
Discrepancy cause: **ESTABLISHED** (different implementation, same data). Metric reconciliation: **ESTABLISHED**. Any claim that the same method scored 16% and 12% on the same run: **FAILED/incorrect comparison**.
