# POST_BENCHMARK_AUDIT — CRYPTON V2

## 1) Artifact/claim verification
- Local HEAD (at audit): 7e093cb830bf4901184f220e3608fbcbbf73d429 (matches origin/research/crypton-genesis-iv).
- Audited artifacts: result.json, ANALYSIS.md, ENVIRONMENT.json, EXECUTION_LOG.md, manifest_sha256.json, PREREGISTRATION.md, EXPERIMENT_PROTOCOL.md, ANALYSIS_PLAN.md, TEST_LOG.json.
- Manifest verification: PASS (offline verifier, 13 files).

## 2) Independent recalculation from raw records
Recalculated from `runs[*].results.final_test[*].per_instance` / per-seed success_rate in result.json:

| Method | mean | per-seed | CI95 (stored) |
|---|---:|---:|---:|
| baseline_random_budget | 0.1333 | [0.1,0.2,0.1] | [0.0579,0.2087] |
| cand_ddt_guided | 0.0333 | [0.0,0.1,0.0] | [-0.0421,0.1087] |
| cand_beam_ddt | 0.3000 | [0.4,0.3,0.2] | [0.1694,0.4306] |
| ablation_ddt_no_beam | 0.2333 | [0.3,0.3,0.1] | [0.0825,0.3841] |

Recalculation matches stored aggregate exactly.

## 3) Discrepancy flagged
A prompt/report claim stated: "Random baseline 0.300, DDT-guided 0.300, Beam DDT 0.300, No-beam DDT ablation 0.233". This **does not match** the committed result.json or committed ANALYSIS.md. The correct committed values are 0.1333/0.0333/0.3000/0.2333. Historical evidence was not modified.

## 4) Metric/validity checks
- Budget: equal (2048) per instance/method (config confirmed).
- Selection rule: validation-only (`max validation success_rate then min guesses_mean`); final_test not used. Confirmed in code/result.
- Per-instance records present (10 final_test instances per seed per method).
- False positives: observed (baseline 0.0667 mean, beam 0.1333, ablation 0.0333, ddt_guided 0.0). This indicates key-collision/equivalent-key behavior in 16-bit toy space; FP definition is "found key != true key but matched oracle" — acceptable but must be reported.
- CI method: t-approx over 3 seeds (small n). Appropriate as rough indicator but low power; not a confirmatory test.
- Aggregation: mean over 3 seeds x 10 instances; per-seed variability visible. No hidden denominator error found.
- Runtime: beam/ablation slightly slower than baseline; differences small (~0.03-0.04s mean) and not practically decisive.

## 5) Interpretation
- DDT-guided (no beam) performed **worse than random** (0.0333 vs 0.1333). No evidence of improvement.
- Beam DDT performed best (0.30) but with small n and overlapping CIs vs ablation/baseline; weak exploratory signal only.
- Ablation (weaker ranking, no beam naming but actually DDT-guided with top-1 delta) landed between beam and baseline.
- The observed beam advantage may come from local search/refinement after scoring, not from DDT ranking quality; requires ablation.

## 6) Limits
Toy 2-round 16-bit SPN only. 3 seeds, 10 final-test instances. No independent replication. No real-world cryptographic implication.
