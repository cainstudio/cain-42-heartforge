# GENESIS VIII Results (V3 audit + strict measurement)

## V3 publication state
- V3 executed and committed on `research/crypton-genesis-vii` @ `4b2e41f` (remote-verified).
- Artifacts: `crypton/reports/benchmark_v3/result.json`, manifest, env, analysis, preregistration.

## V3 final-test results (5 seeds, 20 instances/seed) — strict retrospective
Retrospective reconstruction from deterministic V3 instances (`STRICT_TRUE_KEY_RETROSPECTIVE.*`):

| Method | TRUE_KEY_SUCCESS | ORACLE_MATCH | FALSE_POSITIVE | FAILURE |
|---|---:|---:|---:|---:|
| baseline_random_budget | 1.0% | 5.0% | 4.0% | 95.0% |
| cand_ddt_guided | 4.0% | 7.0% | 3.0% | 93.0% |
| cand_beam_ddt | 16.0% | 31.0% | 15.0% | 69.0% |
| cand_diversity_beam | 7.0% | 16.0% | 9.0% | 84.0% |
| ablation_no_diversity | 6.0% | 19.0% | 13.0% | 81.0% |

## Strict measurement note
Original V3 aggregate reported oracle-match as success (31% for beam_ddt). Strict true-key recovery is 16% for beam_ddt (half were oracle-equivalent wrong keys). This was reconstructable because instances are deterministic. Future runs must emit TRUE_KEY_SUCCESS / ORACLE_MATCH / FALSE_POSITIVE / FAILURE explicitly.

## Decision
H1 (diversity_beam > beam_ddt + 0.10): **NOT SUPPORTED**. Negative result preserved.
