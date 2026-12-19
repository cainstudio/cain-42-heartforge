# GENESIS VIII Results (V3 audit + strict measurement)

## V3 publication state
- V3 executed and committed on `research/crypton-genesis-vii` @ `4b2e41f` (remote-verified).
- Artifacts: `crypton/reports/benchmark_v3/result.json`, manifest, env, analysis, preregistration.

## V3 final-test results (5 seeds, 20 instances/seed)
- baseline_random_budget: true/oracle success mean 0.05, FP 0.04
- cand_ddt_guided: 0.07, FP 0.03
- cand_beam_ddt: 0.31, FP 0.15 (CI [0.287,0.333])
- cand_diversity_beam: 0.16, FP 0.09
- ablation_no_diversity: 0.19, FP 0.13

## Strict measurement note
V3 result.json currently reports oracle-match-style success (`ok` when encrypt(plaintext, found_key)==ciphertext). In 16-bit toy space, false positives (oracle match but found_key != true key) are possible and were observed (FP rates above). The new `crypton/success_metrics.py` + tests define TRUE_KEY_SUCCESS/ORACLE_MATCH_FALSE_POSITIVE/FAILURE classification for future runs. Future benchmark runs should emit both.

## Decision
H1 (diversity_beam > beam_ddt + 0.10): **NOT SUPPORTED**. Negative result preserved.
