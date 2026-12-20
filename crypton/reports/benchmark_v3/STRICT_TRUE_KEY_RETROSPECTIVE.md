# V3 Strict True-Key Retrospective (Reconstructed)

## Method
Ground truth reconstructed deterministically from `make_split_v3(seed, n_train=8,n_val=6,n_final=20,rounds=2)` (seed+1000 namespace) matching V3 config. Per-instance `found_key` compared to actual key; oracle match verified by encryption. No ground truth was fabricated.

## Results (100 final_test instances total: 5 seeds x 20)

| Method | TRUE_KEY_SUCCESS | ORACLE_MATCH | FALSE_POSITIVE | FAILURE |
|---|---:|---:|---:|---:|
| baseline_random_budget | 1/100 (1.0%) | 5/100 (5.0%) | 4/100 (4.0%) | 95/100 (95.0%) |
| cand_ddt_guided | 4/100 (4.0%) | 7/100 (7.0%) | 3/100 (3.0%) | 93/100 (93.0%) |
| cand_beam_ddt | 16/100 (16.0%) | 31/100 (31.0%) | 15/100 (15.0%) | 69/100 (69.0%) |
| cand_diversity_beam | 7/100 (7.0%) | 16/100 (16.0%) | 9/100 (9.0%) | 84/100 (84.0%) |
| ablation_no_diversity | 6/100 (6.0%) | 19/100 (19.0%) | 13/100 (13.0%) | 81/100 (81.0%) |

## Key finding
V3 oracle-match success rates were materially inflated by false positives (oracle-equivalent wrong keys in 16-bit toy space). beam_ddt true-key recovery is **16%**, not 31%. All methods remain low on strict true-key metric. beam_ddt is still best, but the margin is smaller and FP-heavy.

## Integrity note
Recorded `false_positive` flags in original per-instance records matched reconstructed classification (0 mismatches on oracle-match cases). The aggregate "success_rate" reported as oracle-match was the misleading field; strict separation was missing.
