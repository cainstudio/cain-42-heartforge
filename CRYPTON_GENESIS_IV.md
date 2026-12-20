# CRYPTON GENESIS IV

## Scope
Scoped, CPU-light, authorized-toy experiment toward compounding-intelligence questions. **Not** AGI, not full RSI, not real-world cryptanalysis.

## What was run
- Suite: CRYPTON_GENESIS_IV_COMPOUNDING_V1
- Config: {"seeds": [0, 1, 2], "generations": 6, "budget_per_gen": 6, "n_samples": 4096, "rounds": 4, "policies": ["random", "adaptive_memory", "ablation_no_memory"]}
- Domains: ToySPN differential search (dev/primary), ToyFeistel differential search (transfer target)
- Policies: random, adaptive_memory (inherits top dx memory across generations), ablation_no_memory (same operators, no inheritance)
- Multi-seed: 3 seeds (0,1,2). Generations: 6 (G0-G5). Equal budget per generation (6 candidates). Sampled bias estimator (4096 plaintext samples per candidate).

## Predeclared primary outcome
- adaptive_memory overall_best > random overall_best on mean across seeds (SPN dev domain)
- adaptive_mean_overall_best=4149.333
- random_mean_overall_best=378.667
- PASS=True

## Secondary outcomes
- adaptive_improves_over_gen0_mean=True
- adaptive_beats_ablation_mean_overall_best=False
- transfer_adapted_beats_no_transfer_mean=True

## Key honest interpretation
- Structured search operators beat random strongly on this toy metric.
- **Memory inheritance did NOT beat the no-memory ablation** (ablation overall best mean 6378.67 > adaptive 4149.33). This is a negative result for the "compounding inheritance" claim.
- Transfer to Feistel showed improvement over random baseline, but direct/adapted were identical and the random-transfer control was high in one seed; this is consistent with operator-family generality, not proven domain-knowledge transfer.
- Sampled bias estimator is noisy (small n_samples relative to 65536 space); variance is high.
- No second-order/third-order RSI established.

## Evidence
- `reports/crypton_genesis_iv/genesis_iv_results.json`
- `reports/crypton_genesis_iv/summary.json`
- `reports/crypton_genesis_iv/manifest_sha256.json`
