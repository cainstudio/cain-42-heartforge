# CRYPTON Benchmark V2 (Toy, Authorized)

## Design
- Frozen spec seed: 20261219
- Splits: dev / validation / final_test (10 cases each; 5 toy SPN + 5 toy Feistel, 4 rounds, 16-bit keys, 2 PT/CT pairs)
- Final-test rule: not used for tuning/selection during development.
- Equal budget: 1024 key-candidate evaluations per case per method.
- Seeds: [11,22,33,44,55]
- Methods: random_search_baseline; constraint_guided_v1 (heuristic beam/local search); constraint_guided_v2_candidate (heuristic + structured restarts); negative_control_random_oracle.
- Metrics: per-seed success rate, pooled success rate, Wilson 95% CI, mean evals.

## Results (pooled)
| split | random | v1 | v2 candidate | negative control |
|---|---:|---:|---:|---:|
| dev | 0.0% | 2.0% | 4.0% | 2.0% |
| validation | 0.0% | 4.0% | 4.0% | 0.0% |
| final_test | 0.0% | 2.0% | 2.0% | 0.0% |

(See JSON for per-seed and CIs.)

## Limits
Toy-only, small sample, heuristic (no SAT/SMT), no independent replication. Not a real cryptanalytic break.
